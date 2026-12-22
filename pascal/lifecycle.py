"""Durable attempts, ordered events and cooperative execution context.

All state writes use the caller's immediate transaction. No write lock spans a
tool call or a wait. A run represents one attempt, including a review request.
"""

import hashlib
import json
import math
import os
import time
from contextvars import ContextVar
from uuid import uuid4

import psutil

from . import permissions, store

current = ContextVar("execution_context", default=None)
step_number = ContextVar("execution_step", default=None)
owner_session = ContextVar("execution_owner", default="")
owner_stop = ContextVar("execution_shutdown", default=None)
LIMITS = {
    "workers": (4, 1, 16),
    "queue": (32, 0, 256),
    "timeout": (1800, 1, 86400),
    "retries": (0, 0, 5),
    "backoff_ms": (250, 10, 10000),
    "retention": (2000, 10, 50000),
}
SAFE = frozenset(
    {
        "hash.text",
        "files.hash",
        "files.inspect",
        "files.list",
        "json.format",
        "text.transform",
        "encoding.convert",
        "ip.calculate",
        "python.syntax",
        "system.info",
        "network.interfaces",
    }
)
FINAL = {"cancelled", "completed", "failed", "interrupted"}
OPEN = {"awaiting_approval", "approved"}
TRANSITIONS = {
    "created": {"queued", "failed", "interrupted"},
    "queued": {"validating", "cancelling", "failed", "interrupted"},
    "validating": {
        "running",
        "awaiting_approval",
        "approved",
        "cancelling",
        "failed",
        "interrupted",
    },
    "awaiting_approval": {"approved", "cancelled", "failed"},
    "approved": {
        "running",
        "completed",
        "failed",
        "cancelled",
        "cancelling",
        "interrupted",
    },
    "running": {"cancelling", "completed", "failed", "interrupted", "unknown_outcome"},
    "cancelling": {
        "cancelled",
        "completed",
        "failed",
        "interrupted",
        "unknown_outcome",
    },
    "interrupted": {"unknown_outcome"},
    "unknown_outcome": {"recovery_required"},
    "recovery_required": {"completed", "failed"},
}
BUSY = "(state IN ('queued','validating','running','cancelling') OR (state='approved' AND effect IS NOT NULL))"


class Cancelled(Exception):
    """A cooperative stop, distinct from a tool failure."""


class DeadlineExceeded(TimeoutError):
    pass


class DuplicateRun(ValueError):
    def __init__(self, run_id):
        self.run_id = run_id
        super().__init__("Request already reserved by run " + run_id)


def limits(c=None):
    data = (store.profile(c) if c is not None else store.prefs()).get("execution", {})
    return validate_limits(data)


def validate_limits(data):
    if not isinstance(data, dict) or set(data) - LIMITS.keys():
        raise ValueError("Invalid execution settings.")
    result = {}
    for name, (default, low, high) in LIMITS.items():
        n = data.get(name, default)
        if type(n) is not int or not low <= n <= high:
            raise ValueError(f"Choose {name} between {low} and {high}.")
        result[name] = n
    return result


def _get(c, rid):
    row = c.execute("SELECT * FROM runs WHERE run_id=?", (rid,)).fetchone()
    if not row:
        raise ValueError("Unknown execution.")
    return row


def _event(c, rid, kind, detail=None):
    c.execute("UPDATE runs SET seq=seq+1 WHERE run_id=?", (rid,))
    c.execute(
        """INSERT INTO run_events(run_id,seq,time,kind,state,progress,total,unit,detail)
        SELECT run_id,seq,?,?,state,progress,total,unit,? FROM runs WHERE run_id=?""",
        (time.time(), kind, detail, rid),
    )


def move(c, rid, state, kind=None, detail=None, **updates):
    old = _get(c, rid)["state"]
    if state not in TRANSITIONS.get(old, ()):
        raise ValueError(f"Invalid execution transition {old} to {state}.")
    if state in FINAL or state == "unknown_outcome":
        updates.setdefault("finished", time.time())
    updates["state"] = state
    sets = ",".join(k + "=?" for k in updates)
    if (
        c.execute(
            f"UPDATE runs SET {sets} WHERE run_id=? AND state=?",
            (*updates.values(), rid, old),
        ).rowcount
        != 1
    ):
        raise RuntimeError("Execution state changed.")
    _event(c, rid, kind or state, detail)


def _uncertain(c, rid, reason):
    move(
        c,
        rid,
        "unknown_outcome",
        detail=reason,
        recovery="Inspect the target before retrying.",
    )
    move(c, rid, "recovery_required", detail=reason)


def _check_user(c, rid):
    row = _get(c, rid)
    if (
        permissions.active_run.get()
        or row["account"] != permissions.local_identity()
        or row["project_id"] != store.scope.get()
    ):
        raise PermissionError("Execution controls require the owning local account.")
    return row


def _prune(c, count):
    # Keep complete trees, including interrupted work requiring attention.
    if c.execute("SELECT count(*) FROM runs").fetchone()[0] <= count:
        return
    c.execute(
        """CREATE TEMP TABLE prune AS SELECT root_id FROM runs WHERE project_id=? AND root_id NOT IN (SELECT run_id FROM agent_runs) AND root_id NOT IN (SELECT run FROM rm_dispatch) AND root_id NOT IN (SELECT local_run FROM rm_receipts WHERE local_run IS NOT NULL)
        GROUP BY root_id HAVING min(state IN ('failed','completed','cancelled','interrupted'))=1
        ORDER BY max(created) DESC LIMIT -1 OFFSET ?""",
        (store.scope.get(), count),
    )
    c.execute(
        "DELETE FROM run_events WHERE run_id IN (SELECT run_id FROM runs WHERE root_id IN prune)"
    )
    c.execute("DELETE FROM runs WHERE root_id IN prune")
    c.execute("DROP TABLE temp.prune")


def _stop(row):
    if row["state"] in {"cancelling", "cancelled"}:
        if row["reason"] == "timeout":
            raise DeadlineExceeded("Execution time limit reached.")
        raise Cancelled("Execution cancelled.")


class Run:
    def __init__(self, request, spec, *, delay=0):
        self.id = uuid4().hex
        self.project_id = store.scope.get()
        self.parent = current.get()
        if self.parent and self.parent.project_id != self.project_id:
            raise PermissionError("A child cannot change project scope.")
        self.root = self.parent.root if self.parent else self.id
        self.caller = permissions.Caller.local(request.source, request.session)
        self.effect = False
        self.started = False
        self.last_progress = -1
        self.enqueued = time.monotonic()
        self.cpu_start = None
        self.delay = delay
        self.stopped = False
        pid = os.getpid()
        birth = psutil.Process(pid).create_time()
        account = permissions.local_identity()
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            if owner_stop.get() and owner_stop.get().is_set():
                raise Cancelled("Workstation is closing.")
            cfg = limits(c)
            store.check_scope(c)
            self.config = cfg
            budget = request.timeout if request.timeout is not None else cfg["timeout"]
            if (
                type(budget) not in (int, float)
                or not math.isfinite(budget)
                or budget <= 0
            ):
                raise ValueError("Timeout must be positive.")
            budget = min(budget, cfg["timeout"])
            self.deadline = min(
                self.enqueued + budget,
                self.parent.deadline if self.parent else math.inf,
            )
            if self.parent:
                _stop(_get(c, self.parent.id))
            key = request.idempotency_key
            if key is not None:
                if not isinstance(key, str) or not 1 <= len(key) <= 200:
                    raise ValueError("Expected an idempotency key of 1–200 characters.")
                intent = [account, key] + ([self.project_id] if self.project_id else [])
                digest = hashlib.sha256(json.dumps(intent).encode()).hexdigest()
                existing = c.execute(
                    "SELECT run_id FROM run_keys WHERE digest=?", (digest,)
                ).fetchone()
                if existing:
                    # The original key may accompany the exact signed handoff.
                    if (
                        not request.approval_id
                        or not c.execute(
                            """SELECT 1 FROM approvals
                            WHERE run_id=? AND approval_id=? AND status='approved'""",
                            (existing[0], request.approval_id),
                        ).fetchone()
                    ):
                        raise DuplicateRun(existing[0])
                else:
                    c.execute("INSERT INTO run_keys VALUES(?,?)", (digest, self.id))
            retry_digest = None
            if spec and spec.id in SAFE and not self.parent and not request.approval_id:
                try:
                    binding = dict(request.inputs or {})
                    if spec.id.startswith("files.") and "path" in binding:
                        if not self.project_id:
                            binding["path"] = os.path.realpath(
                                os.path.expanduser(binding["path"])
                            )
                    retry_digest = permissions._mac(
                        permissions._key(c, create=True),
                        b"retry",
                        [request.tool_id, spec.version, binding],
                    )
                except (OSError, TypeError, ValueError):
                    pass  # Read-only operations still work without a retry fingerprint.
            attempt = 1
            if request.retry_of:
                prior = _get(c, request.retry_of)
                if (
                    not retry_digest
                    or prior["retry_digest"] != retry_digest
                    or prior["project_id"] != self.project_id
                    or prior["caller_id"] != self.caller.identity
                    or prior["caller_type"] != request.source
                    or prior["state"] not in {"failed", "interrupted", "cancelled"}
                    or prior["attempt"] >= 6
                    or prior["approval_id"]
                    or prior["effect"]
                    or c.execute(
                        "SELECT 1 FROM runs WHERE retry_of=?", (request.retry_of,)
                    ).fetchone()
                ):
                    raise PermissionError(
                        "This attempt cannot be retried with that request."
                    )
                attempt = prior["attempt"] + 1
                self.root = prior["root_id"]
            parent = self.parent.id if self.parent else None
            previous = (
                c.execute(
                    "SELECT run_id FROM runs WHERE parent_run_id=? ORDER BY rowid DESC LIMIT 1",
                    (parent,),
                ).fetchone()
                if parent
                else None
            )
            inputs = request.inputs
            fields = (
                [
                    f["key"]
                    for f in spec.fields
                    if isinstance(inputs, dict) and f["key"] in inputs
                ]
                if spec
                else []
            )
            c.execute(
                """INSERT INTO runs(run_id,parent_run_id,root_id,step,depends_on,account,caller_id,
                caller_type,tool_id,tool_version,arguments,created,state,owner_pid,owner_birth,owner_session,
                timeout,attempt,retry_of,retry_digest,retry_limit,project_id)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?, 'created',?,?,?,?,?,?,?,?,?)""",
                (
                    self.id,
                    parent,
                    self.root,
                    step_number.get() if parent else None,
                    previous[0] if previous else None,
                    account,
                    self.caller.identity,
                    request.source,
                    request.tool_id,
                    spec.version if spec else "unknown",
                    json.dumps({k: "[redacted]" for k in fields}),
                    time.time(),
                    pid,
                    birth,
                    owner_session.get(),
                    budget,
                    attempt,
                    request.retry_of,
                    retry_digest,
                    cfg["retries"],
                    self.project_id,
                ),
            )
            claim = permissions.agent_claim.get()
            if claim:
                claim.attach(c, self, request)
            _event(c, self.id, "created")
            self.full = (
                not parent
                and c.execute(f"""SELECT count(*) FROM runs WHERE
                parent_run_id IS NULL AND {BUSY}""").fetchone()[0]
                >= cfg["workers"] + cfg["queue"]
            )
            if self.full:
                move(c, self.id, "failed", error="queue_full")
            else:
                move(c, self.id, "queued", "retry_queued" if request.retry_of else None)
            if self.full:
                _prune(c, cfg["retention"])
        if self.full:
            raise RuntimeError("Execution queue is full.")

    def enter(self):
        if store.scope.get() != self.project_id:
            raise PermissionError("Project changed before dispatch.")
        self.cpu_start = time.thread_time()
        next_recovery = time.monotonic() + 2
        while True:
            self.check()
            if time.monotonic() >= next_recovery:
                recover()
                next_recovery = time.monotonic() + 2
            with store.db() as c:
                c.execute("BEGIN IMMEDIATE")
                _stop(_get(c, self.id))
                if not self.parent:
                    busy = c.execute(f"""SELECT count(*) FROM runs WHERE parent_run_id IS NULL
                        AND {BUSY} AND state!='queued'""").fetchone()[0]
                    if busy >= limits(c)["workers"]:
                        ready = False
                    else:
                        ready = time.monotonic() >= self.enqueued + self.delay
                else:
                    ready = True
                if ready:
                    move(c, self.id, "validating")
                    return
            time.sleep(0.05)

    def check(self):
        with store.db() as c:
            row = _get(c, self.id)
        _stop(row)
        if owner_stop.get() and owner_stop.get().is_set():
            cancel(self.id, reason="shutdown", internal=True)
            raise Cancelled("Workstation is closing.")
        if time.monotonic() >= self.deadline:
            cancel(self.id, reason="timeout", internal=True)
            raise DeadlineExceeded("Execution time limit reached.")

    def start(self, action):
        self.check()
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            _stop(_get(c, self.id))
            if self.project_id:
                from . import projects

                p = projects.get(self.project_id, c=c)
                projects.root(p)
                if (
                    action.project_revision != p["revision"]
                    or action.project_id != p["id"]
                ):
                    raise PermissionError("Project policy changed before dispatch.")
            if permissions.agent_claim.get():
                permissions.agent_claim.get().check(c, action.tool_id)
            permissions._check_policy(permissions._policy(c), action.capabilities)
            move(c, self.id, "running", "started", started=time.time())
        self.started = True

    def finish(self, state, error=None, result=None, uncertain=False):
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            row = _get(c, self.id)
            if row["state"] in FINAL or row["state"] == "recovery_required":
                return
            cpu = (
                (time.thread_time() - self.cpu_start) * 1000
                if self.cpu_start is not None
                else None
            )
            if uncertain and row["state"] in {"running", "cancelling"}:
                c.execute(
                    "UPDATE runs SET error=?,cpu_ms=? WHERE run_id=?",
                    (error, cpu, self.id),
                )
                _uncertain(c, self.id, error)
            else:
                if state == "cancelled" and row["state"] != "cancelling":
                    move(c, self.id, "cancelling", "cancellation_requested")
                move(
                    c,
                    self.id,
                    state,
                    detail=error,
                    error=error,
                    result=result,
                    cpu_ms=cpu,
                )
            if not self.parent:
                _prune(c, self.config["retention"])


def checkpoint():
    run = current.get()
    if run:
        run.check()


def progress(done, total, unit="items"):
    run = current.get()
    if not run:
        return
    if (
        unit not in {"bytes", "steps", "items"}
        or type(done) is not int
        or type(total) is not int
        or not 0 <= done <= total
    ):
        raise ValueError("Invalid progress.")
    now = time.monotonic()
    if done != total and now - run.last_progress < 0.1:
        return
    run.check()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        row = _get(c, run.id)
        _stop(row)
        if row["state"] != "running" or (row["progress"] or 0) > done:
            raise ValueError("Invalid progress transition.")
        c.execute(
            "UPDATE runs SET progress=?,total=?,unit=? WHERE run_id=?",
            (done, total, unit, run.id),
        )
        _event(c, run.id, "progress")
    run.last_progress = now


def remaining(maximum):
    run = current.get()
    if not run:
        return maximum
    run.check()
    return max(0.001, min(maximum, run.deadline - time.monotonic()))


def approval_changed(c, row):
    """Called inside the signed ledger write. Old schema-2 reviews have no run."""
    rid, status = row["run_id"], row["status"]
    old = c.execute("SELECT state FROM runs WHERE run_id=?", (rid,)).fetchone()
    if not old:
        return
    if status == "pending":
        _stop(_get(c, rid))
        move(
            c,
            rid,
            "awaiting_approval",
            "approval_requested",
            approval_id=row["approval_id"],
        )
    elif status == "approved":
        move(c, rid, "approved", "approval_granted")
    elif status in {"cancelled", "rejected", "expired"}:
        move(
            c,
            rid,
            "cancelled" if status == "cancelled" else "failed",
            "approval_" + status,
            error="approval_" + status,
            reason=row["outcome"],
        )
    elif status == "consumed" and old[0] == "approved":
        move(
            c,
            rid,
            "completed",
            "approval_transferred",
            execution_id=row["execution_run_id"],
            result="Authorization transferred to execution attempt",
        )


def consume(c, rid, aid, effect):
    row = _get(c, rid)
    _stop(row)
    if (
        effect
        and c.execute(
            """SELECT 1 FROM runs WHERE effect=? AND state IN
            ('approved','running','cancelling','recovery_required','unknown_outcome')""",
            (effect,),
        ).fetchone()
    ):
        raise PermissionError(
            "An equivalent operation is active or requires reconciliation."
        )
    move(c, rid, "approved", "approval_consumed", approval_id=aid, effect=effect)


def _cancel(c, rid, reason):
    rows = c.execute(
        """WITH RECURSIVE tree(id) AS (
        SELECT ? UNION SELECT run_id FROM runs JOIN tree ON parent_run_id=tree.id OR retry_of=tree.id)
        SELECT * FROM runs WHERE run_id IN tree""",
        (rid,),
    ).fetchall()
    for row in rows:
        state = row["state"]
        if state in OPEN and not row["effect"] and row["execution_id"] is None:
            # An approved execution attempt already has a receipt.
            if permissions.close_review(c, row["approval_id"]):
                continue
        if state in {"queued", "validating", "running", "approved"}:
            move(
                c,
                row["run_id"],
                "cancelling",
                "cancellation_requested",
                reason,
                reason=reason,
            )
            if state == "queued":
                move(
                    c,
                    row["run_id"],
                    "failed" if reason == "timeout" else "cancelled",
                    error=reason,
                )


def cancel(rid, reason="user", *, internal=False):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if not internal:
            _check_user(c, rid)
        _cancel(c, rid, reason)
        return _get(c, rid)["state"]


def shutdown(session):
    if not session:
        return
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        for row in c.execute(
            """SELECT run_id FROM runs WHERE owner_session=? AND parent_run_id IS NULL
            AND state IN ('queued','validating','running','awaiting_approval','approved')""",
            (session,),
        ).fetchall():
            _cancel(c, row[0], "shutdown")


def _alive(pid, birth):
    try:
        proc = psutil.Process(pid)
        return (
            abs(proc.create_time() - birth) < 0.001
            and proc.is_running()
            and proc.status() != psutil.STATUS_ZOMBIE
        )
    except psutil.NoSuchProcess:
        return False
    except psutil.AccessDenied:
        return True


def recover():
    """Only classify attempts whose exact local owner has disappeared."""
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        owners = {}
        for r in c.execute(
            """SELECT r.*, a.status AS approval_status FROM runs r
                LEFT JOIN approvals a ON a.approval_id=r.approval_id
                WHERE state IN ('created','queued','validating','approved','awaiting_approval','running','cancelling')
                AND account=?""",
            (permissions.local_identity(),),
        ).fetchall():
            key = (r["owner_pid"], r["owner_birth"])
            if key not in owners:
                owners[key] = _alive(*key)
            if r["state"] in OPEN and not r["effect"]:
                try:
                    permissions.close_review(
                        c,
                        r["approval_id"],
                        refresh_only=owners[key] or r["caller_type"] == "CLI",
                    )
                except (PermissionError, ValueError, TypeError):
                    # An untrusted row can never authorize dispatch.
                    continue
                continue
            if owners[key]:
                continue
            move(c, r["run_id"], "interrupted", error="owner_lost")
            if r["started"] and r["effect"]:
                _uncertain(c, r["run_id"], "owner_lost")
        from .orchestration import recover_locked

        recover_locked(c)
        from . import knowledge

        knowledge.recover(c)
        from . import remote

        remote.recover(c)


def reconcile(rid, outcome):
    if outcome not in {"applied", "not_applied"}:
        raise ValueError("Confirm applied or not_applied after inspecting the target.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        row = _check_user(c, rid)
        if row["state"] != "recovery_required":
            raise ValueError("This execution does not require reconciliation.")
        move(
            c,
            rid,
            "completed" if outcome == "applied" else "failed",
            "reconciled",
            outcome,
            recovery=outcome,
            resolved_by=permissions.local_identity(),
            finished=row["finished"],
        )
        return outcome


def _public(row):
    d = dict(row)
    for k in (
        "owner_pid",
        "owner_birth",
        "owner_session",
        "retry_digest",
        "effect",
        "account",
    ):
        d.pop(k, None)
    d["arguments"] = json.loads(d["arguments"])
    d["duration_ms"] = int(
        1000 * max(0, (d["finished"] or time.time()) - (d["started"] or d["created"]))
    )
    return d


def runs(rid=None):
    account = permissions.local_identity()
    with store.db() as c:
        query = """SELECT r.*,a.status AS approval_status FROM runs r
               LEFT JOIN approvals a ON r.approval_id=a.approval_id WHERE account=? AND r.project_id=?"""
        if rid:
            _check_user(c, rid)
            return _public(
                c.execute(
                    query + " AND r.run_id=?", (account, store.scope.get(), rid)
                ).fetchone()
            )
        return [
            _public(r)
            for r in c.execute(
                query
                + """ ORDER BY
            state IN ('queued','validating','running','cancelling','approved','awaiting_approval','recovery_required') DESC,
            created DESC,r.rowid DESC LIMIT 300""",
                (account, store.scope.get()),
            )
        ]


def events(rid, after=0):
    with store.db() as c:
        _check_user(c, rid)
        return [
            dict(r)
            for r in c.execute(
                """WITH RECURSIVE tree(id) AS (
                  SELECT ? UNION SELECT run_id FROM runs JOIN tree ON parent_run_id=tree.id OR retry_of=tree.id)
              SELECT e.*,r.tool_id,r.parent_run_id,r.step FROM run_events e JOIN runs r USING(run_id)
              WHERE e.run_id IN tree AND e.cursor>? AND r.account=? AND r.project_id=? ORDER BY e.cursor LIMIT 300""",
                (rid, int(after), permissions.local_identity(), store.scope.get()),
            )
        ]
