"""Reviewed remote actions and delivery evidence attached to existing lifecycle runs."""

import re
import time
from pathlib import PurePosixPath

import psutil

from . import (
    agents,
    documents,
    engine,
    lifecycle,
    machines,
    permissions,
    projects,
    store,
    trust,
)
from .engine import field, tool
from .machines import OPS, audit, owner
from .trust import guard, ident

TERMINAL = ("completed", "failed", "cancelled", "rejected")


class Unknown(RuntimeError):
    uncertain = True


@tool(
    "machine.sample",
    "Sample CPU",
    "System Information",
    "Sample average CPU use for a bounded interval.",
    [field("seconds", "Seconds", default="5")],
)
def sample(seconds):
    guard(seconds.isdecimal() and 1 <= int(seconds) <= 30, "Choose 1 to 30 seconds.")
    n = int(seconds)
    values = []
    for i in range(n):
        lifecycle.progress(i, n, "items")
        for _ in range(5):
            lifecycle.checkpoint()
            values.append(psutil.cpu_percent(interval=0.2))
    lifecycle.progress(n, n, "items")
    return {"seconds": n, "average_cpu": round(sum(values) / len(values), 1)}


def arguments(op, resource, pid):
    guard(op in OPS and isinstance(resource, str) and len(resource) <= 240)
    if op == "system.info":
        guard(not resource, "System information needs no resource.")
        return {}
    if op == "machine.sample":
        guard(
            re.fullmatch(r"[1-9]|[12]\d|30", resource),
            "Enter a duration of 1–30 seconds.",
        )
        return {"seconds": resource}
    documents.clean(resource, 240, True)
    if op == "files.hash":
        path = PurePosixPath(resource)
        guard(
            pid
            and str(path) == resource
            and not path.is_absolute()
            and path.parts
            and all(
                re.fullmatch(r"[\w][\w .-]*", v)
                and not v.endswith((" ", "."))
                and not documents.PRIVATE.search(v)
                for v in path.parts
            ),
            "Use a non-hidden project-relative file with forward slashes.",
        )
        return {"path": resource, "algorithm": "sha256"}
    guard(
        re.fullmatch(r"[\w .-]{1,120}", resource),
        "Use a short non-sensitive test label.",
    )
    return {"text": resource, "algorithm": "sha256"}


def normalize(values):
    pid = store.scope.get()
    op = values["operation"]
    args = arguments(op, values["resource"], pid)
    if values["workflow"]:
        guard(not permissions.agent_claim.get() and op in ("system.info", "hash.text"))
        steps = store.items("workflow").get(values["workflow"])
        guard(
            isinstance(steps, list)
            and len(steps) == 1
            and steps[0].get("tool") == op
            and steps[0].get("args", {}) == args
            and not steps[0].get("contains"),
            "Select a matching single-step workflow with literal arguments.",
        )
    return args


def target(c, m, principal, op, pid):
    guard(
        machines.supports(c, m, pid, principal, op),
        "No matching online worker with both grants and a compatible tool.",
    )
    return f"{m['label']} · {m['id']} · {m['cert']} · r{m['revision']} · {op} v{engine.REGISTRY[op].version} · {principal}"


def policy(values):
    normalize(values)
    claim = permissions.agent_claim.get()
    with store.db() as c:
        if claim:
            claim.check(c, values["operation"])
        return target(
            c,
            machines.machine(c, values["machine"]),
            claim.aid if claim else "operator",
            values["operation"],
            store.scope.get(),
        )


@tool(
    "remote.run",
    "Reviewed remote operation",
    "Remote Worker Monitor",
    "Request a specific read-only operation on a trusted worker.",
    [
        field("machine", "Machine ID", required=True),
        field("operation", "Operation", "select", OPS[0], OPS, True),
        field("resource", "Relative file, seconds or test label"),
        field("workflow", "Optional single-step workflow"),
    ],
    permission="review",
    network=True,
)
def dispatch(**values):
    rid = permissions.active_run.get()
    claim = permissions.agent_claim.get()
    pid = store.scope.get()
    principal = claim.aid if claim else "operator"
    op = values["operation"]
    args = normalize(values)
    now = time.time()
    until = now + lifecycle.remaining(300)
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        r = lifecycle._get(c, rid)
        a = permissions._load(c, permissions._key(c), r["approval_id"])
        m = machines.machine(c, values["machine"])
        guard(
            a["status"] == "consumed"
            and a["execution_run_id"] == rid
            and a["target"] == target(c, m, principal, op, pid)
            and a["policy_version"] == permissions._policy(c)[0]
            and a["expires_at"] > now
        )
        if claim:
            claim.check(c, op)
        deadline = min(until, a["expires_at"])
        envelope = dict(
            protocol=1,
            run=rid,
            machine=m["id"],
            certificate=m["cert"],
            project=pid,
            principal=principal,
            task=claim.task if claim else "",
            parent=r["parent_run_id"] or "",
            operation=op,
            version=engine.REGISTRY[op].version,
            resource=values["resource"],
            args=args,
            approval=a["approval_id"],
            policy=a["policy_version"],
            revision=m["revision"],
            issued=now,
            deadline=deadline,
        )
        c.execute(
            """INSERT INTO rm_dispatch(run,machine,cert,owner,project,principal,task,operation,approval,authority,request,deadline,created,phase,updated)
          VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,'dispatching',?)""",
            (
                rid,
                m["id"],
                m["cert"],
                owner(),
                pid,
                principal,
                envelope["task"],
                op,
                a["approval_id"],
                a["policy_version"],
                agents.seal(c, rid + "/request", envelope),
                deadline,
                now,
                now,
            ),
        )
        audit(c, "dispatching", m["id"], rid, pid)
        lifecycle._event(c, rid, "remote_dispatch", m["id"])
    with store.db() as anchor:
        anchor.execute("SELECT 1 FROM rm_dispatch LIMIT 1").fetchone()
        return wait(rid)


def record(c, d, phase):
    if d["phase"] == phase:
        return
    c.execute(
        "UPDATE rm_dispatch SET phase=?,updated=? WHERE run=?",
        (phase, time.time(), d["run"]),
    )
    audit(c, phase, d["machine"], d["run"], d["project"])
    lifecycle._event(c, d["run"], "remote_" + phase, d["machine"])


def wait(rid):
    cancelling = None
    while True:
        with store.db() as c:
            d = c.execute("SELECT * FROM rm_dispatch WHERE run=?", (rid,)).fetchone()
            r = lifecycle._get(c, rid)
            phase = d["phase"]
            if phase == "completed":
                return dict(
                    machine=d["machine"],
                    execution=rid,
                    worker_run=d["worker_run"],
                    operation=d["operation"],
                    evidence=agents.unseal(c, rid + "/evidence", d["result"]),
                )
            if phase == "cancelled":
                raise lifecycle.Cancelled("Worker confirmed cancellation.")
            if phase in {"failed", "rejected"}:
                raise ValueError(
                    "Remote operation " + phase + ". Inspect Remote Worker Monitor."
                )
            if phase == "unknown":
                raise Unknown("Worker outcome requires reconciliation.")
            m = c.execute(
                "SELECT * FROM rm_machines WHERE id=?", (d["machine"],)
            ).fetchone()
            loss = machines.status(m) != "connected" or m["cert"] != d["cert"]
            timeout = time.time() >= d["deadline"]
            cancel = r["state"] == "cancelling" or d["cancel"] or timeout
        if loss or cancel:
            with store.db() as c:
                c.execute("BEGIN IMMEDIATE")
                d = c.execute(
                    "SELECT * FROM rm_dispatch WHERE run=?", (rid,)
                ).fetchone()
                if d["phase"] in TERMINAL:
                    continue
                if not d["issued"]:
                    record(c, d, "cancelled" if cancel else "failed")
                    continue
                if cancel and not cancelling:
                    cancelling = time.monotonic()
                    c.execute("UPDATE rm_dispatch SET cancel=1 WHERE run=?", (rid,))
                    audit(c, "cancellation requested", d["machine"], rid, d["project"])
                if (
                    loss
                    or timeout
                    or (cancelling and time.monotonic() - cancelling > 6)
                ):
                    if loss:
                        audit(c, "worker disconnected", d["machine"], rid, d["project"])
                    record(c, d, "unknown")
                    continue
        time.sleep(0.16)


def authorized(c, m, d):
    pid = d["project"]
    e = agents.unseal(c, d["run"] + "/request", d["request"])
    a = permissions._load(c, permissions._key(c), d["approval"])
    guard(
        a["execution_run_id"] == d["run"]
        and a["status"] == "consumed"
        and a["target"] == target(c, m, d["principal"], d["operation"], pid)
    )
    guard(
        e["policy"] == permissions._policy(c, pid)[0]
        and e["revision"] == m["revision"]
        and e["deadline"] > time.time()
    )
    if pid:
        projects.root(projects.get(pid, c=c))
    if d["task"]:
        task = c.execute(
            "SELECT * FROM agent_tasks WHERE id=?", (d["task"],)
        ).fetchone()
        guard(
            task
            and task["agent_id"] == d["principal"]
            and task["state"] in {"running", "queued"}
        )
        token = store.scope.set(pid)
        try:
            a = agents.require(c, d["principal"], "remote.run", task["version"])
            guard(d["operation"] in a["available"])
        finally:
            store.scope.reset(token)
    return e


def evidence(op, result):
    if op in {"hash.text", "files.hash"}:
        guard(isinstance(result, str) and re.fullmatch("[a-f0-9]{64}", result))
    elif op == "machine.sample":
        guard(
            set(result) == {"seconds", "average_cpu"}
            and type(result["seconds"]) is int
            and 1 <= result["seconds"] <= 30
            and type(result["average_cpu"]) in (int, float)
            and 0 <= result["average_cpu"] <= 100
        )
    else:
        guard(
            set(result) == {"os", "architecture", "threads", "version"}
            and type(result["threads"]) is int
            and 0 < result["threads"] < 100000
        )
        for k in ("os", "architecture", "version"):
            machines.safe(result[k])
    return result


def report(c, m, update):
    rid = ident(update["run"])
    d = c.execute(
        "SELECT * FROM rm_dispatch WHERE run=? AND machine=? AND cert=?",
        (rid, m["id"], m["cert"]),
    ).fetchone()
    guard(d and d["issued"])
    phase = update["phase"]
    if phase == "lost":
        if d["phase"] not in TERMINAL:
            record(c, d, "unknown")
        return True
    guard(phase in {"accepted", "queued", "running", *TERMINAL})
    local = update["worker_run"]
    if local:
        ident(local)
    guard(not d["worker_run"] or d["worker_run"] == local)
    if d["phase"] in TERMINAL:
        guard(phase == d["phase"])
        return True
    if local:
        c.execute("UPDATE rm_dispatch SET worker_run=? WHERE run=?", (local, rid))
    r = lifecycle._get(c, rid)
    if phase in TERMINAL:
        if phase == "completed":
            guard(local and d["phase"] in {"queued", "running", "unknown"})
            output = evidence(d["operation"], update["value"])
            c.execute(
                "UPDATE rm_dispatch SET result=? WHERE run=?",
                (agents.seal(c, rid + "/evidence", output), rid),
            )
        record(c, d, phase)
        if r["state"] == "recovery_required":
            settle(c, rid, phase)
        return True
    if d["phase"] != "unknown":
        guard(
            ["issued", "accepted", "queued", "running"].index(d["phase"])
            <= ["issued", "accepted", "queued", "running"].index(phase)
        )
        record(c, d, phase)
    if phase == "running" and r["state"] == "running":
        done, total, unit = update["progress"]
        guard(
            type(done) is int
            and type(total) is int
            and 0 <= done <= total <= 2**50
            and unit in ("bytes", "items")
        )
        if done > (r["progress"] or -1) and (
            done != r["progress"] or total != r["total"]
        ):
            c.execute(
                "UPDATE runs SET progress=?,total=?,unit=? WHERE run_id=?",
                (done, total, unit, rid),
            )
            lifecycle._event(c, rid, "progress")
    return False


def settle(c, rid, phase):
    state = "completed" if phase == "completed" else "failed"
    lifecycle.move(
        c,
        rid,
        state,
        "remote_reconciled",
        phase,
        recovery="worker confirmed " + phase,
        resolved_by="authenticated worker",
    )
    d = c.execute("SELECT * FROM rm_dispatch WHERE run=?", (rid,)).fetchone()
    audit(c, "reconciled", d["machine"], rid, d["project"])


def recover(c):
    for r in c.execute(
        """SELECT d.*,r.state FROM rm_dispatch d JOIN runs r ON d.run=r.run_id
       WHERE d.owner=? AND r.state='recovery_required'""",
        (owner(),),
    ).fetchall():
        if r["phase"] in TERMINAL:
            settle(c, r["run"], r["phase"])
        elif not r["issued"]:
            record(c, r, "cancelled")
            settle(c, r["run"], "cancelled")
        elif r["phase"] != "unknown":
            record(c, r, "unknown")


def deliver(c, m, update, key):
    ack = report(c, m, update) if update else False
    if update and not ack:
        r = c.execute(
            "SELECT * FROM rm_dispatch WHERE run=?", (update["run"],)
        ).fetchone()
        stop = r["cancel"] or lifecycle._get(c, r["run"])["state"] == "cancelling"
        try:
            authorized(c, m, r)
        except (PermissionError, ValueError, KeyError):
            stop = True
        return dict(command="cancel" if stop else "continue", run=r["run"])
    if ack:
        return dict(command="ack", run=update["run"])
    d = c.execute(
        "SELECT * FROM rm_dispatch WHERE machine=? AND cert=? AND phase='dispatching' ORDER BY created LIMIT 1",
        (m["id"], m["cert"]),
    ).fetchone()
    if d:
        try:
            r = lifecycle._get(c, d["run"])
            guard(not d["cancel"] and r["state"] == "running")
            payload = authorized(c, m, d)
        except (PermissionError, ValueError, KeyError):
            record(c, d, "rejected")
            return {"command": "idle"}
        record(c, d, "issued")
        c.execute(
            "UPDATE rm_dispatch SET issued=? WHERE run=?", (time.time(), d["run"])
        )
        return dict(command="task", task=payload, signature=trust.sign(key, payload))
    return {"command": "idle"}
