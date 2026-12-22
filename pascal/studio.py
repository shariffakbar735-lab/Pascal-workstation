"""Studio compiles to the existing supervised coordinator or Durable v1."""

import json
import re
import time
from uuid import uuid4

from . import (
    agents,
    automation,
    dev_state,
    documents,
    engine,
    lifecycle,
    permissions,
    projects,
    store,
)
from . import (
    orchestration as graph,
)
from .agents import seal, unseal
from .dev_state import scope
from .engine import field, tool

SCOPE = "owner=? AND project=? AND machine=?"
KEY = r"[a-z][a-z0-9_]{0,31}"
BUILTINS = {
    "input": {},
    "output": {"value": "$input"},
    "condition": {"value": "$input", "contains": "yes"},
    "validate": {"value": "$input", "contains": "ok"},
    "wait": {"seconds": "1"},
    "transform": {"value": "$input", "mode": "upper", "repeat": "1", "suffix": ""},
    "approval": {"message": "Continue this workflow?"},
}
TOOLS = {
    "files.copy",
    "files.list",
    "files.hash",
    "files.inspect",
    "git.status",
    "git.inspect",
    "dev.run",
    "dev.diagnostics",
    "dev.verify",
    "infra.inspect",
    "infra.plan",
    "infra.apply",
    "api.send",
}


def choices():
    return sorted(
        (TOOLS | {k for k, v in engine.REGISTRY.items() if v.automated})
        & engine.REGISTRY.keys()
        | (
            engine.REGISTRY.extensions.delegated("node")
            if engine.REGISTRY.extensions
            else set()
        )
    )


def key(*parts):
    return json.dumps(["studio", *scope(), *parts])


def load(c, flow, version):
    store.check_scope(c)
    row = c.execute(
        "SELECT content FROM studio_versions WHERE "
        + SCOPE
        + " AND flow=? AND version=?",
        (*scope(), flow, version),
    ).fetchone()
    if not row or type(version) != int:
        raise PermissionError("Workflow version unavailable here.")
    return unseal(c, key(flow, version), row[0])


def save(doc, flow="", previous=0):
    validate(doc)
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        if flow:
            load(c, flow, previous)
            if (
                c.execute(
                    "SELECT max(version) FROM studio_versions WHERE "
                    + SCOPE
                    + " AND flow=?",
                    (*scope(), flow),
                ).fetchone()[0]
                != previous
            ):
                raise ValueError("Newer version exists. Reload or save a copy.")
        else:
            flow, previous = uuid4().hex, 0
        version = previous + 1
        c.execute(
            "INSERT INTO studio_versions VALUES(?,?,?,?,?,?,?)",
            (*scope(), flow, version, time.time(), seal(c, key(flow, version), doc)),
        )
        return dict(flow=flow, version=version)


def runner(c, aid, create=False):
    # A retired identity satisfies the existing assignment FK. It cannot be delegated to or granted tools.
    identity = "studio-" + dev_state.digest(key("runner").encode())
    if aid != identity and not create:
        raise PermissionError("Invalid studio assignment.")
    cfg = {
        **agents.template(),
        "name": "Automation Studio",
        "enabled": False,
        "policy": "Supervised",
        "tools": [],
    }
    if create:
        now = time.time()
        c.execute(
            "INSERT OR IGNORE INTO agents VALUES(?,?,?,'',1,1,?,?)",
            (identity, *scope()[:2], now, now),
        )
        c.execute(
            "INSERT OR IGNORE INTO agent_versions VALUES(?,1,?,?)",
            (identity, json.dumps(cfg), now),
        )
    if not c.execute(
        "SELECT 1 FROM agents WHERE id=? AND owner=? AND home=? AND retired=1",
        (identity, *scope()[:2]),
    ).fetchone():
        raise PermissionError("Missing Studio assignment.")
    return dict(id=identity, version=1, config=cfg)


def attach(c, oid, plan):
    if plan.get("nonce"):
        if not re.fullmatch("[a-f0-9]{32}", plan["nonce"]):
            raise ValueError("Choose a fresh request identity.")
        c.execute(
            "INSERT INTO studio_receipts VALUES(?,?,?,?,?,?,?,?,?,?)",
            (
                *scope(),
                plan["nonce"],
                plan["flow"],
                plan["version"],
                time.time(),
                "Local",
                oid,
                None,
            ),
        )
    return runner(c, None, True)


def authorize(c, claim, action):
    a = runner(c, claim.aid)
    raw = c.execute(
        "SELECT payload FROM agent_tasks WHERE id=?", (claim.task,)
    ).fetchone()[0]
    node = unseal(c, claim.task, raw)["studio"]
    if action != "agent.task" and not (
        action == node["kind"]
        and action in choices()
        or action == "studio.approve"
        and node["kind"] == "approval"
    ):
        raise PermissionError("Outside the approved node.")
    return a


def clean(value, n=8000):
    if (
        not isinstance(value, str)
        or len(value) > n
        or "\x00" in value
        or documents.SENSITIVE.search(value)
    ):
        raise ValueError(
            "Use bounded plain text without secrets. Use a project vault reference for API tokens."
        )
    return value


def compile_graph(doc, text=""):
    clean(text)
    variables = doc.get("variables", {})
    if (
        not isinstance(variables, dict)
        or len(variables) > 32
        or any(not re.fullmatch(KEY, k) for k in variables)
    ):
        raise ValueError("Use short lowercase variable names.")
    values = {"input": text, **{"var:" + k: clean(v) for k, v in variables.items()}}
    tasks = []
    nodes = []
    source = doc["nodes"]
    ids = [n["id"] for n in source]
    if len(set(ids)) != len(ids) or any(
        not re.fullmatch(KEY, i) or i == "input" for i in ids
    ):
        raise ValueError(
            "Choose unique lowercase node IDs. The word input is reserved."
        )
    for n in source:
        if set(n) - {
            "id",
            "kind",
            "args",
            "depends",
            "agent",
            "tool",
            "when",
            "timeout",
            "description",
            "x",
            "y",
        }:
            raise ValueError("Unknown node properties.")
        k = n["kind"]
        deps = n.get("depends", [])
        guard = n.get("when", "")
        if not isinstance(deps, list) or any(i not in ids for i in deps):
            raise ValueError("Connect only nodes in this workflow.")
        if guard:
            g, _, want = guard.partition(":")
            if (
                g not in deps
                or want not in {"yes", "no"}
                or source[ids.index(g)]["kind"] != "condition"
            ):
                raise ValueError("A branch needs a connected condition and yes or no.")
        is_agent = k == "agent"
        op = n["tool"] if is_agent else k
        args = n.get("args", {})
        if not isinstance(args, dict):
            raise ValueError("Use a JSON object for arguments.")
        if k in BUILTINS:
            if set(args) - BUILTINS[k].keys():
                raise ValueError("Unsupported control fields.")
            args = {**BUILTINS[k], **args}
            if k == "transform" and (
                args["mode"] not in {"upper", "lower", "strip", "append"}
                or not 1 <= int(args["repeat"]) <= 20
            ):
                raise ValueError("Choose a transformation and 1 to 20 repetitions.")
            if k == "wait" and not 0 <= int(args["seconds"]) <= 300:
                raise ValueError("Wait between 0 and 300 seconds.")
        else:
            if op.startswith("ext.") and op not in (
                agents.supported() if is_agent else choices()
            ):
                raise ValueError(
                    "Missing or incompatible plugin tool "
                    + op
                    + ". Install a compatible version and check grants."
                )
            if op not in (agents.supported() if is_agent else choices()):
                raise ValueError("Unsupported tool or assignment.")
            spec = engine.REGISTRY[op]
            fields = {f["key"]: f for f in spec.fields}
            if op != agents.WRITE:
                if set(args) - fields.keys():
                    raise ValueError("Unknown arguments for " + op)
                for name, f in fields.items():
                    value = args.get(name, f["default"])
                    if (
                        f["required"]
                        and not value.strip()
                        or f["choices"]
                        and value not in f["choices"]
                    ):
                        raise ValueError("Check " + name + " for " + op)
            if not is_agent:
                # Check authorization without executing the handler or consuming an approval.
                snapshot = {
                    name: args.get(name, f["default"]) for name, f in fields.items()
                }
                action = permissions.describe(
                    spec, snapshot, permissions.Caller.local("GUI")
                )
                permissions.check_access(set(action.capabilities))
            if not is_agent and op.startswith(("files.", "git.", "dev.")):
                if not store.scope.get():
                    raise PermissionError("Open a project first.")
                for f in ("path", "repo", "destination"):
                    if f in fields:
                        dev_state.path(args.get(f, fields[f]["default"]))
            if op == "api.send":
                token = args.get("token", "")
                if (
                    args.get("headers")
                    or token
                    and not re.fullmatch("@project:[A-Za-z0-9_-]{1,48}", token)
                ):
                    raise ValueError(
                        "Use only a project token reference and no custom headers."
                    )
                origin = projects._origin(args["url"])
                if (
                    token
                    and store.items("credentials")
                    .get("api." + token[9:], {})
                    .get("origin")
                    != origin
                ):
                    raise PermissionError(
                        "Choose a token bound to this project and origin."
                    )
        for name, v in args.items():
            if clean(v).startswith("$"):
                if name in {
                    "url",
                    "token",
                    "path",
                    "destination",
                    "repo",
                    "operation",
                    "machine",
                    "recipe",
                    "profile",
                    "action",
                    "revision",
                    "message",
                } or v[1:] not in (*values, *deps):
                    raise ValueError(
                        "Use a direct dependency, $input or $var:name for data only. Keep targets fixed."
                    )
        desc = clean(n.get("description", n["id"] + " / " + op), 1000)
        nodes.append(dict(id=n["id"], kind=k, args=args, when=guard, values=values))
        tasks.append(
            dict(
                tool=op if is_agent else "studio.node",
                agent_id=n.get("agent", ""),
                args=args if is_agent else {},
                depends=[ids.index(i) + 1 for i in deps],
                timeout=n.get("timeout", 600),
                description=desc,
            )
        )
    graph._validate_graph(tasks)
    return dict(title=doc["name"], tasks=tasks), nodes


def validate(doc):
    if (
        not isinstance(doc, dict)
        or set(doc) - {"name", "nodes", "mode", "variables"}
        or len(json.dumps(doc, allow_nan=False)) > 100000
    ):
        raise ValueError("Use a Studio workflow under 100 KB.")
    if (
        not clean(doc["name"], 120).strip()
        or not isinstance(doc["nodes"], list)
        or not 1 <= len(doc["nodes"]) <= 16
    ):
        raise ValueError("Enter a name and add 1 to 16 nodes.")
    for n in doc["nodes"]:
        if not isinstance(n, dict) or any(
            type(n.get(i, 0)) != int or not 0 <= n.get(i, 0) <= 5000 for i in ("x", "y")
        ):
            raise ValueError("Invalid node layout.")
    if doc.get("mode", "Local") == "Durable":
        from . import durable

        return durable.definition(doc)
    if doc.get("mode", "Local") != "Local":
        raise ValueError("Unknown execution mode.")
    data, nodes = compile_graph(doc)
    graph.create(data, studio_plan=dict(nodes=nodes), validate_only=True)
    return data


def start(coordinator, flow, version, nonce, text="", debug=False):
    if not nonce:
        raise ValueError("A unique submission identity is required.")
    with store.db() as c:
        doc = load(c, flow, version)
        existing = c.execute(
            "SELECT * FROM studio_receipts WHERE " + SCOPE + " AND nonce=?",
            (*scope(), nonce),
        ).fetchone()
        if existing:
            raise ValueError("Already submitted. Check Workflow Monitor.")
    if doc.get("mode") == "Durable":
        raise PermissionError("Publish and start with the Durable manager.")
    data, nodes = compile_graph(doc, text)
    data["mode"] = "Manual" if debug else "Supervised"
    oid = graph.create(
        data, studio_plan=dict(nodes=nodes, flow=flow, version=version, nonce=nonce)
    )
    coordinator.control("start", oid, None, {})
    return oid


def resolve(c, claim, node):
    values = node["values"].copy()
    for dep in graph._deps(c, claim.task):
        row = c.execute("SELECT * FROM agent_tasks WHERE id=?", (dep,)).fetchone()
        if row["state"] != "completed":
            raise PermissionError("Incomplete prerequisite.")
        label = unseal(c, dep, row["payload"])["studio"]["id"]
        evidence = unseal(c, dep + "/result", row["result"])["evidence"]
        if evidence["tool"] == "skipped":
            return None
        values[label] = evidence.get("observation")
    if node["when"]:
        name, _, want = node["when"].partition(":")
        if values[name] != want:
            return None
    node["args"] = {
        k: clean(automation.as_text(values[v[1:]])) if v.startswith("$") else v
        for k, v in node["args"].items()
    }
    return node


@tool(
    "studio.approve",
    "Approval checkpoint",
    "Automation Studio",
    "Approve this step to allow its dependent tasks to proceed.",
    [field("message", "Reason", required=True)],
    permission="review",
)
def approval(message):
    return {"approved": True}


def result(op, value, rid=None):
    return dict(
        state="completed",
        evidence=dict(
            tool=op, execution=rid or permissions.active_run.get(), observation=value
        ),
    )


def perform(claim, node):
    from .agent_runtime import TaskError, _evidence, invoke

    op = node["kind"]
    args = node["args"]
    value = args.get("value", node["values"]["input"])
    if op.startswith("ext.") and op not in choices():
        raise TaskError("Plugin no longer available. Check version and permissions.")
    if op == "wait":
        for i in range(int(args["seconds"]) * 10):
            lifecycle.checkpoint()
            time.sleep(0.1)
            if i % 10 == 9:
                lifecycle.progress(i // 10 + 1, int(args["seconds"]), "steps")
    elif op == "condition":
        value = "yes" if args["contains"] in value else "no"
    elif op == "validate" and args["contains"] not in value:
        raise TaskError("Expected text missing.")
    elif op == "transform":
        for i in range(int(args["repeat"])):
            lifecycle.checkpoint()
            value = clean(
                value + args["suffix"]
                if args["mode"] == "append"
                else getattr(value, args["mode"])()
            )
    elif op == "approval" or op in choices():
        run = invoke(claim, "studio.approve" if op == "approval" else op, args)
        if op == "api.send":
            # Never propagate response headers or a reflected bearer token.
            return result(op, {"status": run.value["status"]}, run.run_id)
        evidence = _evidence(op, run)
        if documents.SENSITIVE.search(json.dumps(evidence)):
            return result(op, "[sensitive result withheld]", run.run_id)
        return dict(state="completed", evidence=evidence)
    return result(op, value)


def cursor(path):
    p = dev_state.path(path)
    if not p.is_file():
        raise ValueError("Choose an existing project file.")
    info = p.stat()
    return f"{info.st_mtime_ns}/{info.st_size}"


def schedule(d):
    flow, version = d["flow"], d["version"]
    seconds = d.get("seconds", 0)
    watch = clean(d.get("watch", ""), 500)
    if type(seconds) != int or not (
        60 <= seconds <= 31536000 and not watch or watch and seconds == 0
    ):
        raise ValueError("Choose 60 seconds to a year or one project file.")
    with store.db() as c:
        doc = load(c, flow, version)
    if doc.get("mode") == "Durable":
        raise ValueError("Use an interactive Durable submission.")
    validate(doc)
    uid = uuid4().hex
    mark = cursor(watch) if watch else ""
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        load(c, flow, version)
        if d.get("extension"):
            from . import extensions

            state = extensions.read(c)
            preset = next(
                (
                    t
                    for t in extensions.catalog(state)["triggers"]
                    if t["id"] == d["extension"]
                ),
                None,
            )
            if not preset or seconds != preset["seconds"] or watch:
                raise ValueError("Extension timer unavailable or changed.")
            state["installed"][preset["plugin"]]["timers"].append(uid)
            extensions.save(c, state)
        c.execute(
            "INSERT INTO studio_triggers VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (
                *scope(),
                uid,
                flow,
                version,
                seconds,
                time.time() + (seconds or 3),
                seal(c, key(uid), watch),
                mark,
                "Ready",
            ),
        )
    return uid


def tick(coordinator):
    import logging

    try:
        with store.db() as c:
            pending = c.execute(
                "SELECT * FROM studio_triggers WHERE owner=? AND machine=? AND due<=? ORDER BY due LIMIT 32",
                (scope()[0], scope()[2], time.time()),
            ).fetchall()
        for row in pending:
            if coordinator.stop.is_set():
                return
            uid = row["id"]
            now = time.time()
            with store.db() as c:
                if not c.execute(
                    "UPDATE studio_triggers SET due=? WHERE id=? AND due=?",
                    (now + (row["seconds"] or 5), uid, row["due"]),
                ).rowcount:
                    continue
            try:
                with projects.use(row["project"]):
                    with store.db() as c:
                        from . import extensions

                        state = extensions.read(c)
                        for r in state["installed"].values():
                            if uid in r["timers"] and r not in extensions.live(state):
                                raise PermissionError("Extension timer suspended.")
                        watch = unseal(c, key(uid), row["watch"])
                    mark = cursor(watch) if watch else ""
                    if watch and mark == row["cursor"]:
                        continue
                    with store.db() as c:
                        c.execute("BEGIN IMMEDIATE")
                        if not c.execute(
                            "UPDATE studio_triggers SET cursor=?,status='Claimed' WHERE id=?",
                            (mark, uid),
                        ).rowcount:
                            continue
                        if c.execute(
                            """SELECT 1 FROM studio_receipts r JOIN objectives o ON r.reference=o.id WHERE r.owner=? AND r.project=? AND r.machine=? AND r.flow=? AND o.finished IS NULL""",
                            (*scope(), row["flow"]),
                        ).fetchone():
                            raise ValueError("Already running.")
                    status = start(
                        coordinator, row["flow"], row["version"], uuid4().hex
                    )
            except Exception as exc:
                status = "Skipped / " + type(exc).__name__
            with store.db() as c:
                c.execute(
                    "UPDATE studio_triggers SET status=? WHERE id=?", (status, uid)
                )
    except Exception:
        logging.getLogger(__name__).warning("Studio trigger poll unavailable.")


def manage(coordinator, d):
    projects.operator()
    action = d["action"]
    if action == "validate":
        return validate(d["doc"])
    if action == "save":
        return save(d["doc"], d.get("flow", ""), d.get("version", 0))
    if action == "start":
        return start(
            coordinator,
            d["flow"],
            d["version"],
            d["nonce"],
            d.get("text", ""),
            d.get("debug", False),
        )
    if action == "schedule":
        return schedule(d)
    if action == "expand":
        if d["kind"] == "script":
            steps = automation.script_steps(store.items("script")[d["name"]])
        else:
            p = automation.validate_plugin(store.items("plugin")[d["name"]])
            if not p.get("enabled"):
                raise ValueError("Enable this extension first.")
            steps = p["steps"]
        if any(s.get("contains") or s.get("on_error", "stop") != "stop" for s in steps):
            raise ValueError("Use a linear transform script without error overrides.")
        doc = dict(
            name=d["name"],
            nodes=[
                dict(
                    id=f"n{i}",
                    kind=s["tool"],
                    args={
                        k: (f"$n{i - 1}" if i > 1 else "$input")
                        if v == "$previous"
                        else v
                        for k, v in s.get("args", {}).items()
                    },
                    depends=[f"n{i - 1}"] if i > 1 else [],
                )
                for i, s in enumerate(steps, 1)
            ],
        )
        validate(doc)
        return doc
    if action == "list":
        people = agents.manage("list", {})["agents"]
    with store.db() as c:
        store.check_scope(c)
        if action == "load":
            return load(c, d["flow"], d["version"])
        if action == "remove":
            return c.execute(
                "DELETE FROM studio_triggers WHERE " + SCOPE + " AND id=?",
                (*scope(), d["id"]),
            ).rowcount
        if action != "list":
            raise ValueError("Unknown Studio operation.")

        def rows(table, order):
            return c.execute(
                "SELECT * FROM " + table + " WHERE " + SCOPE + " ORDER BY " + order,
                scope(),
            )

        versions = [
            dict(
                flow=r["flow"],
                version=r["version"],
                stamp=r["stamp"],
                name=doc["name"],
                mode=doc.get("mode", "Local"),
            )
            for r in rows("studio_versions", "stamp DESC")
            for doc in [unseal(c, key(r["flow"], r["version"]), r["content"])]
        ]
        history = [
            {
                k: r[k]
                for k in ("nonce", "flow", "version", "stamp", "reference", "mode")
            }
            for r in rows("studio_receipts", "stamp DESC LIMIT 300")
        ]
        triggers = [
            {**dict(r), "watch": unseal(c, key(r["id"]), r["watch"])}
            for r in rows("studio_triggers", "due")
        ]
    from . import durable, providers

    return dict(
        versions=versions,
        history=history,
        triggers=triggers,
        controls=BUILTINS,
        tools=choices(),
        pluginTimers=engine.REGISTRY.extensions.catalog(
            engine.REGISTRY.extensions.read()
        )["triggers"]
        if engine.REGISTRY.extensions
        else [],
        native=durable.TASKS,
        agents=people,
        secrets=[k[4:] for k in store.items("credentials") if k.startswith("api.")],
        provider=providers.selected("workflow"),
    )


@tool(
    "studio.generate",
    "Generate a workflow draft",
    "Automation Studio",
    "Send only the displayed prompt and registry identifiers for a draft. Review before saving.",
    [field(k, k, required=True) for k in ("kind", "endpoint", "model", "prompt")],
    network=True,
    permission="review",
)
def generate(kind, endpoint, model, prompt):
    from . import assistant, providers

    cfg = providers.selected("workflow")
    if not cfg or (kind, endpoint, model) != (
        cfg["kind"],
        cfg["endpoint"],
        cfg["model"],
    ):
        raise PermissionError("Workflow model selection changed.")
    clean(prompt, 4000)
    with store.db() as c:
        people = [
            agents.get(c, r[0])
            for r in c.execute(
                "SELECT id FROM agents WHERE owner=? AND home IN ('',?) AND retired=0",
                scope()[:2],
            )
        ]
    mapping = {
        p["builtin"] or "custom" + str(i): p
        for i, p in enumerate(people)
        if p["config"]["enabled"] and set(p["available"]) & agents.TOOLS
    }
    specs = {
        k: [f["key"] for f in engine.REGISTRY[k].fields]
        for k in set(choices()).union(*(p["available"] for p in mapping.values()))
        if k in engine.REGISTRY
    }
    instructions = (
        'Return only JSON {"name":"Title","nodes":[{"id":"n1","kind":"hash.text","args":{"text":"$input"},"depends":[]}]}. 1-16 nodes. Use lowercase IDs. Arguments are strings. Reference direct predecessors as $n1. For assigned tools use kind agent, agent role key and tool ID. Otherwise kind is a direct tool ID or control. No secrets, no shell. Include a final output node. Controls '
        + json.dumps(BUILTINS)
        + " Direct "
        + json.dumps(choices())
        + " Roles "
        + json.dumps(
            {k: sorted(set(v["available"]) & agents.TOOLS) for k, v in mapping.items()}
        )
        + " Fields "
        + json.dumps(specs)
    )
    reply = assistant.complete(
        kind, model, endpoint, providers.secret(cfg), instructions, prompt
    )
    try:
        draft = json.loads(
            reply.strip().removeprefix("```json").removesuffix("```").strip()
        )
        for node in draft["nodes"]:
            if node["kind"] == "agent":
                node["agent"] = mapping[node["agent"]]["id"]
        if (
            not isinstance(draft, dict)
            or set(draft) - {"name", "variables", "nodes", "mode"}
            or draft.get("mode", "Local") != "Local"
            or not 1 <= len(draft["nodes"]) <= 16
        ):
            raise ValueError("Invalid draft.")
        clean(draft["name"], 120)
        compile_graph(draft)
    except Exception:
        raise ValueError(
            "The draft used invalid fields or unavailable assignments. Specify exact tools and paths or try a template."
        ) from None
    return draft
