"""Scoped plugin services. Extension packages are data, never Python imports."""

import json
import re
import sys
import time
from dataclasses import replace
from uuid import uuid4

import pascal_sdk as sdk
from pascal_sdk import require

from . import VERSION, agents, engine, lifecycle, market, permissions, projects, store
from .dev_state import scope

WHERE = "owner=? AND project=? AND machine=?"
GROUP = "Plugin Tools"
ACTIONS = (
    "install",
    "enable",
    "disable",
    "revoke",
    "configure",
    "update",
    "rollback",
    "repair",
    "uninstall",
    "pin",
    "unpin",
    "add_source",
    "remove_source",
    "restore",
)


def guard(condition, reason):
    if not condition:
        raise PermissionError(reason)


def read(c=None):
    if c is None:
        with store.db() as conn:
            return read(conn)
    row = c.execute(
        "SELECT revision,state FROM extension_state WHERE " + WHERE, scope()
    ).fetchone()
    if not row:
        return dict(revision=0, installed={}, publishers={}, sources={}, retained={})
    return agents.unseal(c, json.dumps(["plugins", *scope(), row[0]]), row[1])


def save(c, state):
    state["revision"] += 1
    require(len(sdk.canonical(state)) <= 8000000, "Extension storage limit reached.")
    sealed = agents.seal(c, json.dumps(["plugins", *scope(), state["revision"]]), state)
    c.execute(
        "INSERT OR REPLACE INTO extension_state VALUES(?,?,?,?,?)",
        (*scope(), state["revision"], sealed),
    )


def event(c, rec, action, detail=""):
    m = rec["manifest"]
    message = m["events"].get(action, "") if "event.subscribe" in rec["grants"] else ""
    c.execute(
        "INSERT INTO extension_events(owner,project,machine,plugin,version,stamp,event,run,message) VALUES(?,?,?,?,?,?,?,?,?)",
        (
            *scope(),
            m["id"],
            m["version"],
            time.time(),
            action,
            permissions.active_run.get() or "",
            (detail or message)[:500],
        ),
    )


def active(r):
    return r["enabled"] and (not r["expires"] or r["expires"] > time.time())


def check_dependencies(items, identifier, enabled=False):
    seen = set()

    def visit(k, ancestors):
        require(k not in ancestors, "Circular dependency involving " + k)
        if k in seen:
            return
        require(k in items, "Missing dependency: " + k)
        r = items[k]
        m = r["manifest"]
        require(
            sdk.compatible(VERSION, m["pascal"]), "Incompatible PASCAL version for " + k
        )
        require(not enabled or active(r), "Disabled or expired dependency: " + k)
        for dep, bounds in m["dependencies"].items():
            visit(dep, ancestors | {k})
            require(
                sdk.compatible(items[dep]["manifest"]["version"], bounds),
                "Dependency version conflict: " + dep,
            )
        seen.add(k)

    visit(identifier, set())


def live(state):
    for k, r in state["installed"].items():
        if not active(r):
            continue
        try:
            check_dependencies(state["installed"], k, True)
        except ValueError:
            continue
        guard(
            sdk.digest(market.check(r["manifest"])) == r["digest"],
            "Package integrity failed.",
        )
        yield r


def active_tools(state):
    for r in live(state):
        for t in r["manifest"]["tools"]:
            if sdk.tool_permissions(t) <= set(r["grants"]):
                yield r, t


def binding(r, t):
    m = r["manifest"]
    op = t["handler"]
    base = engine.REGISTRY.get(op)
    if base:
        fields = base.fields
        output = base.output
    else:
        fields = [engine.field("text", "Input", "area")] if op == "pipeline" else []
        output = "text" if op == "pipeline" else "object"
    return engine.Tool(
        sdk.package_id(m, t["id"]),
        t["name"],
        GROUP,
        m["id"] + " / " + m["description"],
        fields,
        output,
        "local" if op == "pipeline" and not t.get("remember") else "review",
        "network.access" in sdk.tool_permissions(t),
        False,
        version=m["version"] + "-" + r["revision"],
    )


def specs():
    return [binding(r, t) for r, t in active_tools(read())]


def resolve(name):
    if not isinstance(name, str) or not name.startswith("ext."):
        return None
    return next((s for s in specs() if s.id == name), None)


def delegated(flag):
    return {
        sdk.package_id(r["manifest"], t["id"])
        for r, t in active_tools(read())
        if t.get(flag)
    }


def lookup(spec, state):
    for rec, t in active_tools(state):
        if binding(rec, t) == spec:
            return rec, t
    raise PermissionError("Plugin disabled, changed or missing required permissions.")


def available_providers():
    found = {}
    for r in live(read()):
        m = r["manifest"]
        if "provider" in m and {
            "provider.register",
            "credential.use",
            "api.access",
            "network.access",
        } <= set(r["grants"]):
            found["Plugin/" + m["id"] + "/" + r["digest"][:16]] = m["provider"]
    return found


def provider(kind):
    a = available_providers().get(kind)
    guard(
        a, "Provider extension disabled or changed. Review the package and reconnect."
    )
    return a


def catalog(state):
    panels = []
    triggers = []
    for r in live(state):
        m = r["manifest"]
        if "ui.contribute" in r["grants"]:
            for p in m["panels"]:
                tid = sdk.package_id(m, p["tool"])
                if any(
                    sdk.package_id(other["manifest"], t["id"]) == tid
                    for other, t in active_tools(state)
                ):
                    panels.append(dict(**p, id=tid, plugin=m["id"]))
        if "workflow.register" in r["grants"]:
            for i, t in enumerate(m["triggers"]):
                triggers.append(
                    dict(
                        **t,
                        plugin=m["id"],
                        id=m["id"] + "/" + r["revision"] + "/" + str(i),
                    )
                )
    return dict(panels=panels, triggers=triggers)


def trace(state, action, data):
    ident = data.get("id", "")
    if action in ("install", "update", "repair"):
        m = market.check(data["manifest"])
        ident = m["id"]
        return " / ".join(
            [action, ident, m["version"], market.label(m, state), sdk.digest(m)]
        )
    if action in ("pin", "unpin"):
        return action + " publisher / " + str(data.get("fingerprint", ""))
    if action == "add_source":
        return "Register / " + market.source(data["location"])
    return action + " / " + str(ident) + " / " + ", ".join(data.get("grants", []))


def authorize(spec, values, caller, project):
    pid = store.scope.get()
    state = read()

    def action(target, caps=("read",), review=True):
        if review:
            guard(
                caller.kind in permissions.DIRECT,
                "Operator review required for this plugin operation.",
            )
        return permissions.Action(
            spec.id,
            spec.version,
            caller,
            target,
            tuple(sorted(caps)),
            "review" if review else "allow",
            pid,
            project["revision"] if project else 0,
        )

    if spec.id == "plugins.change":
        data = sdk.loads(values["data"], 90000)
        require(
            type(data) is dict and str(state["revision"]) == values["revision"],
            "Plugin inventory changed. Refresh before review.",
        )
        return action(trace(state, values["action"], data))
    if spec.id == "plugins.discover":
        target = market.source(values["location"])
        return action(
            "Read plugin repository / " + target,
            {
                "read",
                "network.access" if target.startswith("https://") else "file.read",
            },
        )
    if spec.id == "plugins.list":
        return action("Scoped plugin inventory", review=False)
    rec, t = lookup(spec, state)
    m = rec["manifest"]
    op = t["handler"]
    prefix = m["id"] + " / " + m["version"] + " / " + op
    if caller.kind == "Agent":
        claim = permissions.agent_claim.get()
        guard(
            (claim.tool == "studio.node" and t.get("node"))
            or (claim.tool == spec.id and t.get("agent")),
            "Extension capability is not delegated.",
        )
    else:
        guard(
            caller.kind in permissions.DIRECT,
            "Use an approved Studio node or an interactive tool.",
        )
    if op == "pipeline":
        return action(prefix, review=bool(t.get("remember")))
    guard(caller.kind in permissions.DIRECT, "Host bindings require a direct session.")
    if "project.access" in sdk.tool_permissions(t):
        guard(project, "Select the authorized project first.")
    if op == "api.get":
        if t.get("credential"):
            guard(project, "This credential belongs to a project.")
        return action(
            prefix + " / " + t["url"] + " / " + t.get("credential", "public"),
            {"read", "network.access"},
        )
    if op in ("project.context", "machine.context"):
        return action(prefix)
    base = engine.REGISTRY[op]
    host = permissions.describe(base, values, caller)
    return replace(
        host,
        tool_id=spec.id,
        version=spec.version,
        target=prefix + " / " + host.target,
        level="review",
    )


def assert_execution(tool):
    run = lifecycle.current.get()
    guard(
        run
        and run.id == permissions.active_run.get()
        and permissions.active_caller.get(),
        "Use the shared execution engine.",
    )
    with store.db() as c:
        row = c.execute("SELECT tool_id FROM runs WHERE run_id=?", (run.id,)).fetchone()
    guard(row and row[0] == tool, "The execution does not match this plugin operation.")


def handler(spec):
    def invoke(**values):
        assert_execution(spec.id)
        r, t = lookup(spec, read())
        op = t["handler"]
        status = "error"
        try:
            lifecycle.checkpoint()
            if op == "pipeline":
                result = sdk.transform(t, values["text"], r["config"])
            elif op == "api.get":
                result = market.fetch(t["url"], t.get("credential", ""))
            elif op == "project.context":
                p = projects.get(store.scope.get())
                result = {k: p[k] for k in ("id", "name", "revision")}
            elif op == "machine.context":
                result = {"controller": scope()[2], "project": store.scope.get()}
            else:
                # The dispatcher already described and authorized this exact host binding.
                result = engine.HANDLERS[op](**values)
            status = "execute"
            return result
        finally:
            with store.db() as c:
                c.execute("BEGIN IMMEDIATE")
                if t.get("remember") and status == "execute":
                    state = read(c)
                    current, _ = lookup(spec, state)
                    current["data"]["executions"] = (
                        current["data"].get("executions", 0) + 1
                    )
                    save(c, state)
                event(
                    c,
                    r,
                    status,
                    t["id"] if not r["manifest"]["events"].get(status) else "",
                )

    return invoke


def retire(c, r):
    for aid in r["agents"]:
        agents.invalidate(c, aid)
        c.execute("UPDATE agents SET retired=1 WHERE id=?", (aid,))
        agents.event(c, "retired", aid, detail="Extension withdrawn")
    r["agents"] = []
    for uid in r["timers"]:
        c.execute(
            "DELETE FROM studio_triggers WHERE id=? AND " + WHERE, (uid, *scope())
        )
    r["timers"] = []


def provision(c, r):
    if "agent.register" not in r["grants"]:
        return
    m = r["manifest"]
    for a in m["agents"]:
        tools = [sdk.package_id(m, k) for k in a["tools"]]
        if not all(
            sdk.tool_permissions(next(t for t in m["tools"] if t["id"] == name))
            <= set(r["grants"])
            for name in a["tools"]
        ):
            continue
        cfg = {
            **agents.template(),
            "name": a["name"],
            "description": "Extension " + m["id"],
            "instructions": a["instructions"],
            "tools": tools,
            "provider": a.get("provider", "Tools only"),
            "model": a.get("model", ""),
        }
        aid = agents._save(c, agents.validate(cfg, contributed=set(tools)))
        r["agents"].append(aid)
        c.execute(
            "INSERT INTO extension_agents VALUES(?,?,?,?,?)", (aid, *scope(), m["id"])
        )


def check_agent(c, aid):
    row = c.execute("SELECT * FROM extension_agents WHERE agent=?", (aid,)).fetchone()
    if not row:
        return True
    if tuple(row[k] for k in ("owner", "project", "machine")) != scope():
        return False
    return any(
        aid in r["agents"] and "agent.register" in r["grants"] for r in live(read(c))
    )


def record(m):
    return dict(
        manifest=m,
        digest=sdk.digest(m),
        revision=uuid4().hex,
        grants=[],
        enabled=False,
        expires=0,
        config=m["config"].copy(),
        data={},
        agents=[],
        timers=[],
        history=[],
    )


def configure(r, settings):
    sdk.settings(settings)
    require(
        settings.keys() <= r["manifest"]["config"].keys(), "Unknown plugin setting."
    )
    r["config"].update(settings)


def migrate_config(old, new):
    prior = old["manifest"]["config_version"]
    dest = new["manifest"]["config_version"]
    require(prior <= dest <= prior + 1, "Upgrade one configuration schema at a time.")
    rename = new["manifest"].get("migrate", {}) if dest != prior else {}
    for k, v in old["config"].items():
        target = rename.get(k, k)
        if target in new["config"]:
            new["config"][target] = v
    new["data"] = old["data"]


def transition(c, state, action, d):
    items = state["installed"]
    if action in ("add_source", "remove_source", "pin", "unpin"):
        if action == "add_source":
            sdk.fields(d, "id location", "credential")
            sdk.key(d["id"])
            url = market.source(d["location"])
            if d.get("credential"):
                sdk.key(d["credential"])
                require(
                    store.scope.get() and url.startswith("https://"),
                    "Use a project-scoped HTTPS credential reference.",
                )
            state["sources"][d["id"]] = dict(
                location=url, credential=d.get("credential", "")
            )
        elif action == "remove_source":
            state["sources"].pop(d["id"])
        else:
            fingerprint = d["fingerprint"]
            require(
                re.fullmatch("[0-9a-f]{64}", fingerprint),
                "Use a full publisher fingerprint.",
            )
            if action == "pin":
                state["publishers"][fingerprint] = sdk.plain(d["publisher"], 100)
            else:
                state["publishers"].pop(fingerprint)
            for r in items.values():
                if sdk.verify(r["manifest"]) == fingerprint and r["enabled"]:
                    retire(c, r)
                    r.update(enabled=False, grants=[], revision=uuid4().hex)
        event(
            c,
            {
                "manifest": {"id": "registry", "version": "1", "events": {}},
                "grants": [],
            },
            action,
        )
        return
    if action in ("install", "update", "repair"):
        sdk.fields(d, "manifest")
        m = market.check(d["manifest"])
        k = m["id"]
    else:
        k = sdk.key(d["id"], sdk.ID)
    current = items.get(k)
    callback = (
        current["manifest"]["events"].get(action, "")
        if current and "event.subscribe" in current["grants"] and active(current)
        else ""
    )
    if action == "install":
        require(
            not current and len(items) < 100, "Already installed or inventory full."
        )
        r = items[k] = record(m)
    else:
        require(current, "Plugin is not installed.")
        r = current
        if action in ("update", "repair", "rollback"):
            old = r["manifest"]
            if action == "rollback":
                require(r["history"], "No rollback snapshot.")
                snap = r["history"][-1]
                m = market.check(snap["manifest"])
                new = record(m)
                configure(new, snap["config"])
                new["data"] = r["data"]
                new["history"] = r["history"][:-1]
            elif action == "repair":
                require(
                    sdk.digest(m) == r["digest"],
                    "Use the exact original package for repair.",
                )
                new = {
                    **record(m),
                    "config": r["config"],
                    "data": r["data"],
                    "history": r["history"],
                }
            else:
                require(
                    sdk.version(m["version"]) > sdk.version(old["version"]),
                    "Select a newer version.",
                )
                guard(
                    m["publisher"] == old["publisher"]
                    and sdk.verify(m) == sdk.verify(old),
                    "Publisher changed. Review as a new install.",
                )
                guard(
                    market.label(old, state) != "Official"
                    or market.label(m, state) == "Official",
                    "Official updates must be bundled.",
                )
                new = record(m)
                migrate_config(r, new)
                new["history"] = (
                    r["history"] + [dict(manifest=old, config=r["config"])]
                )[-5:]
            retire(c, r)
            r = items[k] = new
        elif action == "configure":
            sdk.fields(d, "id config")
            configure(r, d["config"])
        elif action == "restore":
            sdk.fields(d, "id config digest data")
            require(
                d["digest"] == r["digest"] and not r["enabled"],
                "Restore into the exact disabled version.",
            )
            configure(r, d["config"])
            sdk.fields(d["data"], "", "executions")
            require(
                type(d["data"].get("executions", 0)) is int
                and d["data"].get("executions", 0) >= 0,
                "Invalid data.",
            )
            r["data"] = d["data"]
        elif action in ("enable", "revoke", "disable", "uninstall"):
            if action == "enable":
                sdk.fields(d, "id grants", "minutes acknowledge")
                grants = sdk.array(d["grants"])
                require(
                    set(grants) <= set(r["manifest"]["permissions"])
                    and "admin.request" not in grants,
                    "Undeclared or unavailable permission.",
                )
                guard(
                    d.get("acknowledge") is True,
                    "Acknowledge this publisher and the selected grants.",
                )
                minutes = d.get("minutes", 0)
                require(
                    type(minutes) is int and 0 <= minutes <= 1440,
                    "Choose up to 1440 minutes or zero for persistent.",
                )
                retire(c, r)
                r.update(
                    grants=sorted(set(grants)),
                    enabled=True,
                    expires=time.time() + 60 * minutes if minutes else 0,
                )
                provision(c, r)
            else:
                retire(c, r)
                r.update(grants=[], enabled=False, expires=0)
                if action == "uninstall":
                    users = [
                        name
                        for name, item in items.items()
                        if k in item["manifest"]["dependencies"]
                    ]
                    require(not users, "Required by: " + ", ".join(users))
                    state["retained"][k] = backup(r)
                    del items[k]
        else:
            raise ValueError("Unsupported lifecycle operation.")
    r["revision"] = uuid4().hex
    for name in items:
        check_dependencies(items, name)
    if action == "enable":
        check_dependencies(items, k, True)
    event(c, r, action, callback)


def backup(r):
    return dict(
        id=r["manifest"]["id"], config=r["config"], digest=r["digest"], data=r["data"]
    )


@engine.tool(
    "plugins.change",
    "Manage a plugin",
    "Plugin Manager",
    "Review one scoped plugin change.",
    [
        engine.field("action", "Operation", "select", choices=ACTIONS, required=True),
        engine.field("data", "Request JSON", "area", required=True),
        engine.field("revision", "Inventory revision", required=True),
    ],
    permission="review",
)
def change(action, data, revision):
    assert_execution("plugins.change")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        state = read(c)
        require(
            str(state["revision"]) == revision, "Plugin inventory changed. Refresh."
        )
        transition(c, state, action, sdk.loads(data, 90000))
        save(c, state)
        return dict(revision=state["revision"], operation=action)


@engine.tool(
    "plugins.discover",
    "Inspect repository",
    "Plugin Marketplace",
    "Read a JSON package or repository.",
    [
        engine.field("location", "Path, GitHub reference or HTTPS URL", required=True),
        engine.field("credential", "Project token alias"),
    ],
    permission="review",
)
def discover(location, credential):
    assert_execution("plugins.discover")
    target = market.source(location)
    if target.startswith("https://"):
        data = market.fetch(target, credential)
    else:
        require(not credential, "No credentials for local repositories.")
        data = market.local(target)
    return dict(packages=market.unpack(data, read()))


@engine.tool(
    "plugins.list",
    "List plugins",
    "Plugin Manager",
    "List scoped packages and inventory revision.",
)
def inventory():
    state = read()
    return dict(
        revision=state["revision"],
        installed=[
            dict(
                id=k,
                version=r["manifest"]["version"],
                enabled=active(r),
                grants=r["grants"],
            )
            for k, r in state["installed"].items()
        ],
    )


def inspect(d):
    projects.operator()
    state = read()
    action = d["action"]
    if action == "validate":
        return market.unpack(sdk.loads(d["text"]), state)
    if action in ("test", "debug"):
        m = market.check(sdk.loads(d["text"], 64000))
        steps = []
        result = sdk.test(m, d["tool"], d["input"], d.get("config", {}), steps)
        return steps if action == "debug" else result
    require(action == "list", "Select a plugin manager command.")
    with store.db() as c:
        logs = [
            dict(r)
            for r in c.execute(
                "SELECT seq,stamp,plugin,version,event,run,message FROM extension_events WHERE "
                + WHERE
                + " ORDER BY seq DESC LIMIT 300",
                scope(),
            )
        ]
    available = {r["manifest"]["id"] for r in live(state)}
    for k, r in state["installed"].items():
        r.update(
            market.details(r["manifest"], state),
            active=k in available,
            backup=backup(r),
            required_by=[
                name
                for name, item in state["installed"].items()
                if k in item["manifest"]["dependencies"]
            ],
        )
    return dict(
        **state,
        **catalog(state),
        templates=market.OFFICIAL,
        packages=[market.details(m, state) for m in market.OFFICIAL.values()],
        logs=logs,
        categories=sdk.CATEGORIES,
        bindings={k: sorted(v) for k, v in sdk.BINDINGS.items()},
    )


engine.REGISTRY.extensions = sys.modules[__name__]
