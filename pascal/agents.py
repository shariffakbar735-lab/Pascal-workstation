"""Versioned operator-owned agent definitions and explicit scope grants."""

import base64
import hmac
import json
import os
import re
import time
from uuid import uuid4

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import assistant, engine, permissions, projects, store

TRANSFORMS = projects.AGENT_GRANTS - {"workflow.run"}
PROJECT = {
    "files.list",
    "files.inspect",
    "files.hash",
    "project.debug",
    "project.tests",
    "project.dependencies",
    "project.edit",
    "project.source",
    "dev.context",
}
NETWORK = {
    "dns.lookup",
    "tls.inspect",
    "lab.interfaces",
    "lab.subnet",
    "lab.dns",
    "lab.tls",
}
SECURITY = {
    "security.assess",
    "security.network",
    "security.dependencies",
    "security.report",
    "security.compare",
}
TOOLS = (
    SECURITY
    | TRANSFORMS
    | PROJECT
    | NETWORK
    | {
        "network.interfaces",
        "system.info",
        "knowledge.search",
        "remote.run",
        "infra.evidence",
        "machine.sample",
        "ops.report",
    }
)
WRITE = "project.edit"
MODEL = "agent.model"
ROLES = {
    "coding": (
        "Coding",
        "Inspect source and explain a minimal, authorized file change. Preserve unrelated behavior.",
        ["files.list", "project.debug", "project.source", "project.edit", "files.hash"],
    ),
    "research": (
        "Research",
        "Investigate selected local documents and compare alternatives. Cite evidence and disclose gaps.",
        ["files.list", "files.inspect", "project.source", "files.hash", "hash.text"],
    ),
    "testing": (
        "Testing",
        "Check syntax and run approved PASCAL assertion suites. Identify gaps and failing cases.",
        [
            "project.tests",
            "project.debug",
            "files.inspect",
            "python.syntax",
            *sorted(TRANSFORMS - {"python.syntax"}),
        ],
    ),
    "security": (
        "Security",
        "Defensive review only. Assess selected code and dependencies. Give severity, evidence and remediation.",
        [
            "project.dependencies",
            "project.source",
            "files.hash",
            "project.debug",
            *sorted(SECURITY),
        ],
    ),
    "system": (
        "System",
        "Diagnose the workstation and selected logs. Explain observed system conditions and safe remedies.",
        ["system.info", "files.inspect", "network.interfaces"],
    ),
    "network": (
        "Network",
        "Interpret local interfaces or user-selected DNS and TLS diagnostics. Explain connectivity issues.",
        ["network.interfaces", "dns.lookup", "tls.inspect", "ip.calculate"],
    ),
    "infrastructure": (
        "Infrastructure",
        "Review selected deployment documents and dependency manifests. Recommend safe configuration changes.",
        ["project.dependencies", "project.source", "files.inspect", "files.list"],
    ),
}


def seal(c, key, value):
    """Separate private task data from audit metadata. Bind each envelope to its row."""
    cipher = AESGCM(
        hmac.digest(permissions._key(c, create=True), b"agent-data-v1", "sha256")
    )
    nonce = os.urandom(12)
    return base64.b64encode(
        nonce + cipher.encrypt(nonce, permissions._canonical(value), key.encode())
    ).decode()


def unseal(c, key, value):
    if not value:
        return None
    cipher = AESGCM(hmac.digest(permissions._key(c), b"agent-data-v1", "sha256"))
    raw = base64.b64decode(value, validate=True)
    return json.loads(cipher.decrypt(raw[:12], raw[12:], key.encode()))


def event(c, kind, aid=None, oid=None, tid=None, detail="", pid=None):
    c.execute(
        """INSERT INTO agent_events(time,owner,project_id,agent_id,objective,task,kind,detail)
    VALUES(?,?,?,?,?,?,?,?)""",
        (
            time.time(),
            permissions.local_identity(),
            store.scope.get() if pid is None else pid,
            aid,
            oid,
            tid,
            kind,
            detail,
        ),
    )


def template(role=""):
    name, desc, tools = ROLES.get(
        role,
        (
            "Custom",
            "Analyze the assigned evidence and explain your findings.",
            ["hash.text"],
        ),
    )
    return dict(
        name=name + " Agent",
        description=desc,
        role=name,
        specialization=role or "analysis",
        instructions=desc,
        provider="Tools only",
        model="",
        fallback="",
        tools=[
            *tools,
            "infra.evidence",
            "knowledge.search",
            *(
                ["dev.context"]
                if role in {"coding", "testing", "research", "security"}
                else []
            ),
        ]
        if role
        else tools,
        categories=[role or "analysis"],
        enabled=True,
        policy="Supervised",
        profile="Reviewed edits" if role == "coding" else "Read only",
        output="Concise",
    )


def provider():
    return store.items("ai").get("provider", {})


def supported():
    ext = engine.REGISTRY.extensions
    return (TOOLS & engine.REGISTRY.keys()) | (ext.delegated("agent") if ext else set())


def validate(config, *, saving=True, contributed=None):
    if not isinstance(config, dict) or set(config) != set(template()):
        raise ValueError(
            "Provide all agent configuration fields and no additional fields."
        )
    cfg = dict(config)
    for k in (
        "name",
        "role",
        "specialization",
        "description",
        "instructions",
        "provider",
        "model",
        "fallback",
    ):
        cfg[k] = projects._text(
            cfg[k], 4000 if k == "instructions" else 500 if k == "description" else 100
        )
        if not cfg[k] and k not in {"description", "model", "fallback"}:
            raise ValueError("Enter " + k + ".")
    if type(cfg["enabled"]) is not bool or cfg["output"] not in (
        "Concise",
        "Detailed",
        "Checklist",
    ):
        raise ValueError("Choose a valid status and output format.")
    if cfg["policy"] not in ("Manual", "Supervised") or cfg["profile"] not in (
        "Read only",
        "Reviewed edits",
    ):
        raise ValueError("Only manual and supervised policies are available.")
    for k in ("tools", "categories"):
        items = cfg[k]
        if (
            not isinstance(items, list)
            or not 1 <= len(items) <= 32
            or not all(isinstance(i, str) and 0 < len(i.strip()) <= 64 for i in items)
            or len(set(items)) != len(items)
        ):
            raise ValueError("Choose distinct " + k + ".")
    tools = set(cfg["tools"])
    if not tools <= supported() | (contributed or set()):
        raise ValueError("Invalid or unsupported agent tool.")
    if WRITE in tools and (
        cfg["profile"] != "Reviewed edits" or "project.source" not in tools
    ):
        raise ValueError("Edits require the reviewed edit profile and project.source.")
    if cfg["provider"] == "Tools only":
        if cfg["model"] or cfg["fallback"]:
            raise ValueError("Select a provider to use a model.")
    else:
        if (
            cfg["provider"] not in assistant.providers.catalog()
            or not cfg["model"]
            or cfg["fallback"] == cfg["model"]
        ):
            raise ValueError(
                "Choose a provider, model and a distinct optional fallback model."
            )
        if any(
            v and not re.fullmatch(r"[\w.:-]+(?:/[\w.:-]+)*", v)
            for v in (cfg["model"], cfg["fallback"])
        ):
            raise ValueError("Invalid model identifier.")
        if saving and cfg["provider"] not in assistant.providers.enabled():
            raise ValueError(
                "Configure this provider in AI Providers for this scope first."
            )
    return cfg


def seed(c):
    owner = permissions.local_identity()
    for role in ROLES:
        if not c.execute(
            "SELECT 1 FROM agents WHERE owner=? AND builtin=?", (owner, role)
        ).fetchone():
            _save(c, template(role), role=role)


def _save(c, cfg, prior=None, role=""):
    now = time.time()
    if prior:
        aid, v = prior["id"], prior["version"] + 1
        c.execute("UPDATE agents SET version=?,updated=? WHERE id=?", (v, now, aid))
    else:
        aid, v = uuid4().hex, 1
        c.execute(
            "INSERT INTO agents VALUES(?,?,?,?,1,0,?,?)",
            (
                aid,
                permissions.local_identity(),
                "" if role else store.scope.get(),
                role,
                now,
                now,
            ),
        )
    c.execute(
        "INSERT INTO agent_versions VALUES(?,?,?,?)", (aid, v, json.dumps(cfg), now)
    )
    event(
        c,
        "configured" if prior else "registered",
        aid,
        detail=str(v),
        pid="" if role else None,
    )
    if prior and prior["config"]["enabled"] != cfg["enabled"]:
        event(c, "enabled" if cfg["enabled"] else "disabled", aid, detail=str(v))
    return aid


def get(c, aid, retired=False):
    pid = store.scope.get()
    row = c.execute(
        """SELECT a.*,v.config FROM agents a JOIN agent_versions v ON a.id=v.agent_id AND a.version=v.version
        WHERE a.id=? AND owner=? AND home IN ('',?)""",
        (aid, permissions.local_identity(), pid),
    ).fetchone()
    if not row or row["retired"] and not retired:
        raise PermissionError("Agent unavailable in this scope.")
    cfg = json.loads(row["config"])
    ext = engine.REGISTRY.extensions
    if ext and not ext.check_agent(c, aid):
        cfg["enabled"] = False
    grants = {
        r[0]
        for r in c.execute(
            "SELECT tool FROM agent_grants WHERE agent_id=? AND project_id=?",
            (aid, pid),
        )
    }
    if pid:
        grants &= set(projects.get(pid, c=c)["profile"]["agents"].get(aid, []))
    permitted = grants & set(cfg["tools"])
    if any(k.startswith("ext.") for k in permitted):
        permitted &= supported()
    if not pid:
        permitted -= PROJECT
    if cfg["provider"] != "Tools only" and MODEL in grants:
        permitted.add(MODEL)
    else:
        permitted.discard(WRITE)
    return {
        **dict(row),
        "config": cfg,
        "grants": sorted(grants),
        "available": sorted(permitted),
        "editable": row["home"] == pid,
        "default": template(row["builtin"]) if row["builtin"] else None,
    }


def require(c, aid, tool, version=None, *, limited=False):
    a = get(c, aid)
    cfg = a["config"]
    if version is not None and version != a["version"] or not cfg["enabled"]:
        raise PermissionError("Agent disabled or configuration changed.")
    if (
        tool not in a["available"]
        or tool == WRITE
        and "project.source" not in a["available"]
    ):
        raise PermissionError("Agent lacks an explicit tool grant in this scope.")
    if limited and (
        tool in SECURITY
        or tool in {"dev.context", "infra.evidence"}
        or tool in NETWORK
        or tool in {WRITE, MODEL, "remote.run"}
    ):
        raise PermissionError("Limited tests allow only local inspections.")
    if not limited and cfg["provider"] != "Tools only" and MODEL not in a["available"]:
        raise PermissionError("Grant reviewed model access here or select Tools only.")
    return a


def _grant(c, a, items):
    pid = store.scope.get()
    allowed = set(a["config"]["tools"])
    if not pid:
        allowed -= PROJECT
    if a["config"]["provider"] != "Tools only":
        allowed.add(MODEL)
    if not isinstance(items, list) or not set(items) <= allowed:
        raise ValueError("Grant only configured tools supported here.")
    grants = sorted(set(items))
    aid = a["id"]
    if WRITE in grants and not {MODEL, "project.source"} <= set(grants):
        raise ValueError("Grant source access and reviewed model access for edits.")
    if pid:
        p = projects.get(pid, c=c)
        mapping = p["profile"]["agents"].copy()
        if grants:
            mapping[aid] = grants
        else:
            mapping.pop(aid, None)
        cfg = projects._profile(p, {"agents": mapping})
        c.execute(
            "UPDATE projects SET profile=?,revision=revision+1,updated=? WHERE id=?",
            (json.dumps(cfg), time.time(), pid),
        )
        projects._invalidate(c, pid)
        projects._log(c, pid, "agent grants " + aid)
    c.execute("DELETE FROM agent_grants WHERE agent_id=? AND project_id=?", (aid, pid))
    c.executemany(
        "INSERT INTO agent_grants VALUES(?,?,?)", [(aid, pid, t) for t in grants]
    )
    event(c, "scope grants", aid, detail=json.dumps(grants))


def manage(action, data):
    projects.operator()
    pid = store.scope.get()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        seed(c)
        if action == "list":
            agents = [
                get(c, r[0])
                for r in c.execute(
                    """SELECT id FROM agents WHERE owner=? AND home IN ('',?) AND retired=0
                    AND NOT EXISTS (SELECT 1 FROM extension_agents x WHERE x.agent=agents.id AND x.project!=?) ORDER BY created""",
                    (permissions.local_identity(), pid, pid),
                )
            ]
            return dict(
                agents=agents,
                tools=sorted(supported()),
                project_tools=sorted(PROJECT),
                provider=provider().get("kind"),
                provider_models={
                    k: v["model"] for k, v in assistant.providers.enabled().items()
                },
                default=template(),
            )
        if action == "preview":
            return validate(data["config"])
        if action in ("create", "import"):
            cfg = data["config"]
            if action == "import":
                if cfg.get("format") != "pascal-agent-1":
                    raise ValueError("Select an exported PASCAL configuration.")
                cfg = {**cfg["configuration"], "enabled": False}
            return get(c, _save(c, validate(cfg)))
        aid = data["id"]
        a = get(c, aid, retired=action == "history")
        if action == "history":
            history = [
                dict(r)
                for r in c.execute(
                    """SELECT * FROM agent_events WHERE agent_id=? AND project_id=? ORDER BY seq DESC LIMIT 250""",
                    (aid, pid),
                )
            ]
            runs = [
                dict(r)
                for r in c.execute(
                    """SELECT r.run_id,r.tool_id,r.state,r.created,r.approval_id,d.version,d.task,t.objective
              FROM delegations d JOIN agent_runs l USING(task,attempt) JOIN runs r USING(run_id)
              JOIN agent_tasks t ON t.id=d.task WHERE d.agent_id=? AND r.project_id=? ORDER BY r.created DESC LIMIT 250""",
                    (aid, pid),
                )
            ]
            return dict(
                events=history,
                executions=runs,
                versions=[
                    r[0]
                    for r in c.execute(
                        "SELECT version FROM agent_versions WHERE agent_id=?", (aid,)
                    )
                ],
            )
        if action == "export":
            return {"format": "pascal-agent-1", "configuration": a["config"]}
        if action == "duplicate":
            cfg = {
                **a["config"],
                "name": a["config"]["name"][:93] + " copy",
                "enabled": False,
            }
            return get(c, _save(c, validate(cfg, saving=False)))
        if data.get("version") != a["version"]:
            raise ValueError("Configuration changed. Refresh before editing.")
        if (
            action != "grant"
            and c.execute(
                "SELECT 1 FROM extension_agents WHERE agent=?", (aid,)
            ).fetchone()
        ):
            raise PermissionError("Manage contributed identities in Plugin Manager.")
        if action == "grant":
            _grant(c, a, data["tools"])
            invalidate(c, aid, pid)
            return get(c, aid)
        if not a["editable"]:
            raise PermissionError(
                "Edit this shared definition in Global mode. Grants here are independent."
            )
        if action == "delete":
            if a["builtin"] or data.get("confirm") != aid:
                raise PermissionError(
                    "Disable built-ins or confirm the custom agent ID."
                )
            c.execute(
                "UPDATE agents SET retired=1,updated=? WHERE id=?", (time.time(), aid)
            )
            c.execute("DELETE FROM agent_grants WHERE agent_id=?", (aid,))
            event(c, "retired", aid)
            invalidate(c, aid)
            return {"id": aid}
        if action == "save":
            cfg = validate(data["config"])
            if a["builtin"] and cfg["role"] != template(a["builtin"])["role"]:
                raise ValueError(
                    "Built-in roles are permanent. Duplicate to customize the role."
                )
        elif action == "enable" and type(data["enabled"]) is bool:
            cfg = {**a["config"], "enabled": data["enabled"]}
        else:
            raise ValueError("Unknown agent action.")
        _save(c, cfg, prior=a)
        # A newly assigned provider, different instructions or new tools must never inherit access.
        if action == "save":
            c.execute("DELETE FROM agent_grants WHERE agent_id=?", (aid,))
        invalidate(c, aid)
        return get(c, aid)


def invalidate(c, aid, pid=None):
    from . import lifecycle

    for r in c.execute(
        """SELECT r.run_id,r.project_id FROM agent_runs l JOIN runs r USING(run_id)
        JOIN delegations d ON d.task=l.task AND d.attempt=l.attempt WHERE d.agent_id=? AND r.parent_run_id IS NULL
        AND r.state IN ('queued','running','validating')""",
        (aid,),
    ).fetchall():
        if pid is None or pid == r["project_id"]:
            lifecycle._cancel(c, r["run_id"], "agent policy changed")
