"""Operator enrollment, machine profiles and the scope gates shared by dispatch and transport."""

import json
import re
import secrets
import time
from uuid import uuid4

from . import agents, documents, permissions, projects, store, trust
from .trust import guard, ident

ROLES = (
    "Remote Worker",
    "Development Machine",
    "Build Machine",
    "Testing Machine",
    "Infrastructure Worker",
)
OPS = ("system.info", "machine.sample", "files.hash", "hash.text")
owner = permissions.local_identity


def audit(c, kind, mid="", run="", project=""):
    c.execute(
        "INSERT INTO rm_audit(owner,stamp,machine,project,kind,run) VALUES(?,?,?,?,?,?)",
        (owner(), time.time(), mid, project, kind, run),
    )


def safe(value):
    value = documents.clean(value, 80, True)
    guard(
        re.fullmatch(r"[\w .()-]{1,80}", value), "Choose a short machine or group name."
    )
    return value


def machine(c, mid):
    r = c.execute(
        "SELECT * FROM rm_machines WHERE id=? AND owner=? AND mode!='removed'",
        (ident(mid), owner()),
    ).fetchone()
    guard(r, "Unknown machine.")
    return dict(r)


def config(c):
    r = c.execute("SELECT * FROM rm_controller WHERE owner=?", (owner(),)).fetchone()
    guard(r, "Start the controller listener first.")
    return dict(r)


def status(m, now=None):
    now = now or time.time()
    if m["mode"] != "enabled":
        return m["mode"]
    if m["expires"] <= now:
        return "error"
    if not m["seen"]:
        return "connecting"
    return (
        "connected" if now - m["seen"] <= max(8, m["heartbeat"] * 3) else "unavailable"
    )


def expire(c):
    c.execute(
        "UPDATE rm_invites SET state='expired',token=NULL WHERE state IN ('open','pending') AND expires<=?",
        (time.time(),),
    )


def enroll(c, d):
    """This is the only credential bootstrap path and it cannot dispatch work."""
    expire(c)
    t = d["token"]
    guard(isinstance(t, str) and len(t) == 43)
    invitation = c.execute(
        "SELECT * FROM rm_invites WHERE token=? AND owner=? AND state='open' AND expires>?",
        (trust.sha(t.encode()), owner(), time.time()),
    ).fetchone()
    guard(invitation)
    key = trust.validate(d["csr"], d["install"])
    pub = trust.public(key)
    label = safe(d["name"])
    mid = invitation["rotate"]
    if mid:
        prev = machine(c, mid)
        guard(prev["install"] == d["install"] and prev["mode"] != "revoked")
    guard(
        not c.execute(
            """SELECT 1 FROM rm_machines WHERE owner=? AND ((install=? AND id!=? AND mode!='removed') OR public=?)
        UNION SELECT 1 FROM rm_invites WHERE owner=? AND state='pending' AND (install=? OR public=?)""",
            (owner(), d["install"], mid, pub, owner(), d["install"], pub),
        ).fetchone()
    )
    guard(
        not c.execute(
            "SELECT 1 FROM rm_invites WHERE state='approved' AND public=?", (pub,)
        ).fetchone()
    )
    c.execute(
        "UPDATE rm_invites SET state='pending',install=?,name=?,csr=?,public=?,token=NULL WHERE id=?",
        (d["install"], label, d["csr"], pub, invitation["id"]),
    )
    audit(c, "enrollment pending", invitation["id"])
    return {"ticket": invitation["id"], "fingerprint": pub}


def ticket(c, tid):
    expire(c)
    r = c.execute(
        "SELECT state,mid,certificate,public FROM rm_invites WHERE id=? AND owner=?",
        (ident(tid), owner()),
    ).fetchone()
    guard(r)
    if r["state"] == "approved":
        guard(machine(c, r["mid"])["public"] == r["public"])
    return dict(r)


def retire(c, m, why):
    c.execute(
        "INSERT OR IGNORE INTO rm_revoked VALUES(?,?,?,?)",
        (m["cert"], m["id"], time.time(), why),
    )
    c.execute("DELETE FROM rm_grants WHERE machine=?", (m["id"],))
    c.execute(
        "UPDATE rm_dispatch SET cancel=1 WHERE machine=? AND phase NOT IN ('completed','failed','cancelled')",
        (m["id"],),
    )


def approve(c, d):
    r = c.execute(
        "SELECT * FROM rm_invites WHERE owner=? AND id=? AND state='pending' AND expires>?",
        (owner(), ident(d["id"]), time.time()),
    ).fetchone()
    guard(
        r and r["public"] == d["fingerprint"], "Check the pending worker fingerprint."
    )
    cfg = config(c)
    mid = r["rotate"] or uuid4().hex
    if r["rotate"]:
        prior = machine(c, mid)
        guard(prior["install"] == r["install"] and prior["mode"] != "revoked")
        retire(c, prior, "rotation")
    cert = trust.issue(
        trust.secret(cfg["identity"]),
        trust.load(cfg["ca"]).subject,
        mid,
        trust.validate(r["csr"], r["install"]),
        "worker",
        90,
    )
    c.execute(
        """INSERT INTO rm_machines(id,owner,install,name,label,role,cert,public,expires,enrolled,mode,revision,seq,heartbeat,caps)
      VALUES(?,?,?,?,?,?,?,?,?,?,'enabled',1,0,3,'{}')
      ON CONFLICT(id) DO UPDATE SET cert=excluded.cert,public=excluded.public,expires=excluded.expires,mode='enabled',revision=revision+1,
      seen=NULL,seq=0,caps='{}',refresh=1""",
        (
            mid,
            owner(),
            r["install"],
            r["name"],
            r["name"],
            ROLES[0],
            trust.fingerprint(cert),
            r["public"],
            cert.not_valid_after_utc.timestamp(),
            time.time(),
        ),
    )
    c.execute(
        "UPDATE rm_invites SET state='approved',mid=?,certificate=? WHERE id=?",
        (mid, trust.pem(cert), r["id"]),
    )
    audit(c, "credentials rotated" if r["rotate"] else "enrolled", mid)
    return mid


def group(c, gid):
    if not gid:
        return None
    row = c.execute(
        "SELECT * FROM rm_groups WHERE owner=? AND id=?", (owner(), ident(gid))
    ).fetchone()
    guard(row, "Unknown worker group.")
    return {**dict(row), "ceiling": json.loads(row["ceiling"])}


def permits(c, m, pid, principal, operation):
    g = group(c, m["group_id"])
    return (not g or operation in g["ceiling"]) and bool(
        c.execute(
            "SELECT 1 FROM rm_grants WHERE machine=? AND project=? AND principal=? AND operation=?",
            (m["id"], pid, principal, operation),
        ).fetchone()
    )


def supports(c, m, pid, principal, op):
    from .engine import REGISTRY

    caps = json.loads(m["caps"])
    return (
        status(m) == "connected"
        and op in OPS
        and op in REGISTRY
        and caps.get("tools", {}).get(op) == REGISTRY[op].version
        and (not pid or pid in caps.get("projects", []))
        and (pid or op != "files.hash")
        and [pid, principal, op] in caps.get("allows", [])
        and permits(c, m, pid, principal, op)
    )


def select(c, aid, op, preferences):
    pid = store.scope.get()
    guard(
        isinstance(preferences, dict)
        and set(preferences) <= {"os", "architecture", "group", "memory_mb"}
    )
    matches = []
    for r in c.execute(
        "SELECT * FROM rm_machines WHERE owner=? AND mode='enabled'", (owner(),)
    ):
        caps = json.loads(r["caps"])
        if not supports(c, r, pid, aid, op):
            continue
        if any(
            preferences.get(k) and preferences[k] != caps[k]
            for k in ("os", "architecture")
        ):
            continue
        if preferences.get("group") and preferences["group"] != r["group_id"]:
            continue
        if caps["free_mb"] < int(preferences.get("memory_mb", 0)):
            continue
        matches.append((caps["free_mb"], r["id"]))
    guard(matches, "No authorized online worker matches this assignment.")
    return max(matches)[1]


def operations(c, pid, mid=""):
    return [
        dict(r)
        for r in c.execute(
            """SELECT d.run,d.machine,d.project,d.principal,d.task,d.operation,d.approval,d.phase,d.created,d.updated,
       d.worker_run,d.cancel,r.state,r.progress,r.total,r.unit,r.parent_run_id FROM rm_dispatch d LEFT JOIN runs r ON r.run_id=d.run
       WHERE owner=? AND d.project=? AND (?='' OR machine=?) ORDER BY d.created DESC LIMIT 150""",
            (owner(), pid, mid, mid),
        )
    ]


def info(c, m, pid):
    m = dict(m)
    m["status"] = status(m)
    m["caps"] = json.loads(m["caps"])
    m["grants"] = [
        dict(x)
        for x in c.execute(
            "SELECT project,principal,operation FROM rm_grants WHERE machine=? AND (?='' OR project=?)",
            (m["id"], pid, pid),
        )
    ]
    m["usable"] = [
        op
        for op in OPS
        if supports(c, {**m, "caps": json.dumps(m["caps"])}, pid, "operator", op)
    ]
    if pid:
        m["caps"] = {
            k: v for k, v in m["caps"].items() if k not in {"projects", "allows"}
        }
        m.pop("peer", None)
    return m


def manage(action, d):
    projects.operator()
    pid = store.scope.get()
    if action == "grant" and d.get("project"):
        guard(not pid, "Choose permissions in the selected project.")
        with projects.use(ident(d["project"])):
            return manage(action, {**d, "project": ""})
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        expire(c)
        mid = d.get("id", "")
        if action in {"run", "runs", "cancel"}:
            if action == "runs":
                return operations(c, pid, d.get("machine", ""))
            r = c.execute(
                "SELECT * FROM rm_dispatch WHERE owner=? AND project=? AND run=?",
                (owner(), pid, mid),
            ).fetchone()
            guard(r, "Execution unavailable.")
            if action == "run":
                return {
                    **{
                        k: v
                        for k, v in dict(r).items()
                        if k not in {"request", "result"}
                    },
                    "evidence": agents.unseal(c, mid + "/evidence", r["result"]),
                    "events": [
                        dict(x)
                        for x in c.execute(
                            "SELECT * FROM rm_audit WHERE run=? ORDER BY num", (mid,)
                        )
                    ],
                }
            from . import lifecycle

            if r["phase"] not in {"completed", "failed", "cancelled", "rejected"}:
                c.execute("UPDATE rm_dispatch SET cancel=1 WHERE run=?", (mid,))
                lifecycle._cancel(c, mid, "user")
                audit(c, "cancellation requested", r["machine"], mid, pid)
            return True
        if action in {"list", "home", "show", "capabilities", "logs"}:
            rows = [
                info(c, m, pid)
                for m in c.execute(
                    """SELECT * FROM rm_machines WHERE owner=? AND mode!='removed'
             AND (?='' OR id IN (SELECT machine FROM rm_grants WHERE project=?)) ORDER BY label""",
                    (owner(), pid, pid),
                )
            ]
            if action == "list":
                return rows
            if action != "home":
                m = next((x for x in rows if x["id"] == mid), None)
                guard(m, "Machine unavailable in this scope.")
                if action == "logs":
                    return [
                        dict(r)
                        for r in c.execute(
                            "SELECT * FROM rm_audit WHERE owner=? AND machine=? AND project=? ORDER BY num DESC LIMIT 150",
                            (owner(), mid, pid),
                        )
                    ]
                return m if action == "show" else m["caps"]
            ctl = c.execute(
                "SELECT host,port,identity,expires FROM rm_controller WHERE owner=?",
                (owner(),),
            ).fetchone()
            return dict(
                machines=rows,
                runs=operations(c, pid),
                roles=ROLES,
                operations=OPS,
                controller=dict(ctl) if ctl and not pid else None,
                groups=[]
                if pid
                else [
                    group(c, r[0])
                    for r in c.execute(
                        "SELECT id FROM rm_groups WHERE owner=?", (owner(),)
                    )
                ],
                pending=[] if pid else requests(c),
            )
        if action == "grant":
            m = machine(c, mid)
            principal = d.get("principal", "operator")
            tools = d["operations"]
            guard(
                m["mode"] != "revoked"
                and isinstance(tools, list)
                and len(tools) <= len(OPS)
                and set(tools) <= set(OPS)
                and (pid or "files.hash" not in tools)
            )
            if principal != "operator":
                agents.get(c, ident(principal))
            c.execute(
                "DELETE FROM rm_grants WHERE machine=? AND project=? AND principal=?",
                (mid, pid, principal),
            )
            c.executemany(
                "INSERT INTO rm_grants VALUES(?,?,?,?)",
                [(mid, pid, principal, t) for t in set(tools)],
            )
            c.execute("UPDATE rm_machines SET revision=revision+1 WHERE id=?", (mid,))
            audit(
                c,
                "permissions updated " + principal + " " + ",".join(sorted(set(tools))),
                mid,
                project=pid,
            )
            return True
        guard(not pid, "Manage trust in Global mode.")
        if action == "pending":
            return requests(c)
        if action == "invite":
            ctl = config(c)
            rotate = d.get("rotate", "")
            if rotate:
                guard(machine(c, rotate)["mode"] != "revoked")
            tid = uuid4().hex
            token = secrets.token_urlsafe(32)
            now = time.time()
            c.execute(
                "INSERT INTO rm_invites(id,owner,token,expires,state,rotate,created) VALUES(?,?,?,?,'open',?,?)",
                (tid, owner(), trust.sha(token.encode()), now + 300, rotate, now),
            )
            audit(c, "rotation invitation" if rotate else "invitation created", tid)
            return dict(
                id=tid,
                host=ctl["host"],
                port=ctl["port"],
                ca=ctl["ca"],
                token=token,
                expires=now + 300,
            )
        if action == "approve":
            return approve(c, d)
        if action in {"reject", "withdraw"}:
            state = "rejected" if action == "reject" else "revoked"
            guard(
                c.execute(
                    "UPDATE rm_invites SET state=?,token=NULL WHERE id=? AND owner=? AND state IN ('pending','open')",
                    (state, mid, owner()),
                ).rowcount
            )
            audit(c, "invitation " + state, mid)
            return True
        if action == "group":
            title = safe(d["name"])
            tools = d.get("operations", [])
            guard(isinstance(tools, list) and set(tools) <= set(OPS))
            if mid:
                group(c, mid)
                c.execute(
                    "UPDATE rm_groups SET name=?,ceiling=?,revision=revision+1 WHERE id=?",
                    (title, json.dumps(tools), mid),
                )
                c.execute(
                    "UPDATE rm_machines SET revision=revision+1 WHERE group_id=?",
                    (mid,),
                )
            else:
                mid = uuid4().hex
                c.execute(
                    "INSERT INTO rm_groups VALUES(?,?,?,?,1)",
                    (mid, owner(), title, json.dumps(tools)),
                )
            audit(c, "group policy updated", mid)
            return mid
        m = machine(c, mid)
        guard(
            m["mode"] != "revoked" or action == "remove",
            "Revoked. Enroll a new identity.",
        )
        if action == "configure":
            gid = d.get("group") or None
            group(c, gid)
            label = safe(d.get("name", m["label"]))
            role = d.get("role", m["role"])
            heartbeat = int(d.get("heartbeat", m["heartbeat"]))
            guard(role in ROLES and 1 <= heartbeat <= 60)
            c.execute(
                "UPDATE rm_machines SET label=?,role=?,heartbeat=?,group_id=?,revision=revision+1 WHERE id=?",
                (label, role, heartbeat, gid, mid),
            )
        elif action == "refresh":
            c.execute("UPDATE rm_machines SET refresh=1 WHERE id=?", (mid,))
        else:
            mode = {
                "enable": "enabled",
                "connect": "enabled",
                "disconnect": "disconnected",
                "disable": "disabled",
                "revoke": "revoked",
                "remove": "removed",
            }.get(action)
            guard(mode)
            if action == "remove":
                guard(
                    m["mode"] == "revoked",
                    "Revoke trust before removing this registration.",
                )
                c.execute(
                    "UPDATE rm_machines SET install=id,name='Removed',label='Removed',caps='{}',peer=NULL WHERE id=?",
                    (mid,),
                )
            if mode == "revoked":
                retire(c, m, "revoked")
            c.execute(
                "UPDATE rm_machines SET mode=?,seen=NULL,revision=revision+1 WHERE id=?",
                (mode, mid),
            )
        audit(c, action, mid)
        return True


def requests(c):
    return [
        dict(r)
        for r in c.execute(
            """SELECT id,name,public,state,expires,rotate FROM rm_invites
       WHERE owner=? AND state IN ('open','pending') ORDER BY created DESC""",
            (owner(),),
        )
    ]


def invoke(args):
    projects.operator()
    action = args[0] if args else "list"
    if action == "serve":
        import threading

        from .transport import Controller

        server = Controller()
        try:
            print(
                json.dumps(
                    server.start(
                        args[1], int(args[2]), args[3] if len(args) > 3 else None
                    )
                ),
                flush=True,
            )
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
        finally:
            server.close()
        return "Listener stopped."
    if action == "invite":
        return json.dumps(
            manage(action, {"rotate": args[1] if len(args) > 1 else ""}),
            separators=(",", ":"),
        )
    if action in {"grant", "configure", "group"}:
        return manage(action, json.loads(args[1]))
    if action in {
        "list",
        "home",
        "pending",
        "runs",
        "show",
        "capabilities",
        "logs",
        "revoke",
        "connect",
        "disconnect",
        "remove",
        "enable",
        "disable",
        "refresh",
        "approve",
        "reject",
        "withdraw",
        "cancel",
        "run",
        "status",
    }:
        return manage(
            "show" if action == "status" else action,
            {
                "id": args[1] if len(args) > 1 else "",
                "fingerprint": args[2] if len(args) > 2 else "",
            },
        )
    raise ValueError("Unknown machine command.")
