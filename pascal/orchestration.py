"""Persistent local task graphs. Only the interactive coordinator may assign work."""

import json
import os
import re
import threading
import time
from concurrent.futures import wait
from contextvars import copy_context
from pathlib import Path
from uuid import uuid4

import psutil

from . import agents, engine, lifecycle, permissions, projects, store
from .agents import event, seal, unseal

ACTIVE = {"queued", "running", "awaiting_approval", "cancelling"}
UNSAFE = ("unknown_outcome", "recovery_required")
FINAL = {
    "completed",
    "cancelled",
    "interrupted",
    "failed",
    "blocked",
    "review",
    "clarification",
    "recovery_required",
}
MAX_TASKS = 16


def _objective(c, oid):
    row = c.execute(
        "SELECT * FROM objectives WHERE id=? AND owner=? AND project_id=?",
        (oid, permissions.local_identity(), store.scope.get()),
    ).fetchone()
    if not row:
        raise PermissionError("Objective unavailable in this scope.")
    return dict(row)


def _tasks(c, oid):
    return [
        dict(r)
        for r in c.execute(
            "SELECT * FROM agent_tasks WHERE objective=? ORDER BY position", (oid,)
        )
    ]


def _deps(c, tid):
    return [
        r[0]
        for r in c.execute("SELECT prerequisite FROM agent_edges WHERE task=?", (tid,))
    ]


def _runs(c, tid):
    return [
        dict(r)
        for r in c.execute(
            """SELECT r.run_id,r.parent_run_id,r.caller_id,r.tool_id,r.state,r.error,r.approval_id,r.execution_id,
       a.status approval,r.created,r.finished,r.progress,r.total,r.unit,r.cpu_ms,r.recovery,l.attempt,d.agent_id,d.version
       FROM agent_runs l JOIN runs r USING(run_id) JOIN delegations d ON l.task=d.task AND l.attempt=d.attempt
       LEFT JOIN approvals a ON a.approval_id=r.approval_id WHERE l.task=? ORDER BY r.created,r.rowid""",
            (tid,),
        )
    ]


def _safe(c, t):
    if t["attempt"] >= 6:
        return False
    for r in _runs(c, t["id"]):
        if (
            t["tool"] == "studio.node"
            and r["tool_id"] in {"dev.run", "files.copy", "infra.apply", "api.send"}
            and r["approval"] == "consumed"
            and r["recovery"] != "not_applied"
        ):
            return False
        if r["state"] not in lifecycle.FINAL or (
            r["tool_id"] in {agents.WRITE, agents.MODEL}
            and not r["execution_id"]
            and r["approval"] == "consumed"
            and not r["recovery"] == "not_applied"
            and (r["tool_id"] == agents.WRITE or r["state"] != "completed")
        ):
            return False
    return True


def approval_info(c, rid):
    row = c.execute(
        """SELECT l.task,t.objective,d.agent_id,d.version,o.project_id,v.config,r.tool_id
      FROM agent_runs l JOIN agent_tasks t ON t.id=l.task JOIN objectives o ON o.id=t.objective
      JOIN delegations d ON l.task=d.task AND d.attempt=l.attempt
      JOIN agent_versions v ON v.agent_id=d.agent_id AND v.version=d.version JOIN runs r USING(run_id) WHERE l.run_id=?""",
        (rid,),
    ).fetchone()
    if not row:
        raise PermissionError("Missing agent assignment.")
    info = dict(row)
    info["name"] = json.loads(info.pop("config"))["name"]
    info["reason"] = {
        agents.WRITE: "Replace one selected file with the reviewed text.",
        agents.MODEL: "Send the displayed task and evidence to this model.",
    }.get(info["tool_id"], "Inspect the selected resource for the assigned task.")
    return info


def inspect(oid=None):
    projects.operator()
    with store.db() as c:
        c.execute("BEGIN")
        store.check_scope(c)
        if not oid:
            return [
                {**dict(r), "title": unseal(c, r["id"], r["title"])}
                for r in c.execute(
                    """SELECT id,title,state,mode,created,finished FROM objectives
             WHERE owner=? AND project_id=? ORDER BY finished IS NULL DESC,created DESC LIMIT 100""",
                    (permissions.local_identity(), store.scope.get()),
                )
            ]
        obj = _objective(c, oid)
        obj["title"] = unseal(c, oid, obj["title"])
        obj["result"] = unseal(c, oid + "/result", obj["result"])
        obj["tasks"] = _tasks(c, oid)
        for t in obj["tasks"]:
            tid = t["id"]
            t["payload"] = unseal(c, tid, t["payload"])
            t["dependencies"] = _deps(c, tid)
            t["name"] = json.loads(
                c.execute(
                    "SELECT config FROM agent_versions WHERE agent_id=? AND version=?",
                    (t["agent_id"], t["version"]),
                ).fetchone()[0]
            )["name"]
            t["result"] = unseal(c, tid + "/result", t["result"])
            t["runs"] = _runs(c, tid)
            t["attempts"] = [
                dict(r)
                for r in c.execute(
                    "SELECT attempt,agent_id,version,state,started,finished,error FROM delegations WHERE task=? ORDER BY attempt",
                    (tid,),
                )
            ]
            t["retryable"] = t["state"] in {
                "interrupted",
                "failed",
                "clarification",
                "recovery_required",
            } and _safe(c, t)
        obj["events"] = [
            dict(r)
            for r in c.execute(
                "SELECT * FROM agent_events WHERE objective=? ORDER BY seq DESC LIMIT 300",
                (oid,),
            )
        ]
        return obj


def suggest(data):
    """Deterministic local planner. Never send objectives to a model for routing."""
    text = projects._text(data["title"], 4000).lower()
    path = projects._text(data.get("path", ""), 500)
    pid = store.scope.get()
    options = [a for a in agents.manage("list", {})["agents"] if a["config"]["enabled"]]
    plan = []

    def add(role, tool, args, depends=None, review=False):
        candidates = [
            a
            for a in options
            if tool in a["available"]
            and (role == a["builtin"] or role in a["config"]["categories"])
        ]
        if candidates:
            a = candidates[0]
            plan.append(
                dict(
                    agent_id=a["id"],
                    tool=tool,
                    args=args,
                    depends=depends or [],
                    review=review,
                    description=a["config"]["role"] + " · " + tool,
                    expected="Observed " + tool + " evidence",
                )
            )
            return len(plan)
        return None

    def needs(pattern):
        return bool(re.search(pattern, text))

    if pid and not needs(r"\b(system|network|dns|tls)\b"):
        broad = needs("review|audit|improve|investigate|inspect|analy[sz]e")
        if needs("security|supply chain|vulnerab"):
            add("security", "security.dependencies", {"path": "."})
        if broad or needs("structure|list|research|project") or not path:
            add("research", "files.list", {"path": "."})
        if broad or needs("dependenc|infrastructure|package|deploy"):
            add("infrastructure", "project.dependencies", {"path": "."})
        if path:
            prereqs = list(range(1, len(plan) + 1))
            edit = needs(r"\b(edit|fix|change|rewrite|modify|refactor)\b")
            if edit:
                if not add("coding", agents.WRITE, {"path": path}, prereqs):
                    raise PermissionError(
                        "Choose a Coding agent with a provider and reviewed edit access."
                    )
                prereqs = [len(plan)]
            elif needs("research|document|read"):
                add("research", "files.inspect", {"path": path}, prereqs)
            if path.endswith("pascal-tests.json"):
                add("testing", "project.tests", {"path": path}, prereqs)
            elif Path(path).suffix.lower() in {".py", ".toml", ".json"}:
                add(
                    "testing" if edit or needs("test") else "coding",
                    "project.debug",
                    {"path": path},
                    prereqs,
                    edit,
                )
            if broad or edit or needs("security|hash|checksum"):
                add(
                    "security",
                    "project.source" if edit or needs("security") else "files.hash",
                    {"path": path},
                    prereqs,
                    True,
                )
    else:
        if needs(
            "system|workstation|machine|diagnos|environment|computer|cpu|os version"
        ):
            add("system", "system.info", {})
        if needs("network|interfaces|connectivity|diagnos"):
            add("network", "network.interfaces", {})
        for kind in ("dns", "tls"):
            if path and kind in text:
                add(
                    "network",
                    "dns.lookup" if kind == "dns" else "tls.inspect",
                    {"host": path},
                )
    if not plan:
        raise ValueError(
            "No matching authorized task. Grant relevant tools in Agent Manager or add tasks explicitly."
        )
    return plan


def _validate_graph(tasks):
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= MAX_TASKS:
        raise ValueError("Choose 1–16 tasks.")
    remaining = {}
    for i, t in enumerate(tasks, 1):
        if not isinstance(t, dict) or set(t) - {
            "agent_id",
            "tool",
            "args",
            "description",
            "expected",
            "depends",
            "priority",
            "review",
            "timeout",
            "worker_preferences",
            "knowledge_query",
            "parent",
        }:
            raise ValueError("Unsupported task fields.")
        deps = t.get("depends", [])
        if (
            not isinstance(deps, list)
            or any(type(d) != int or not 1 <= d <= len(tasks) for d in deps)
            or len(set(deps)) != len(deps)
        ):
            raise ValueError("Choose unique dependency numbers from this plan.")
        if t.get("parent") is not None and (
            type(t["parent"]) != int or t["parent"] not in deps
        ):
            raise ValueError("A parent must also be a prerequisite.")
        remaining[i] = set(deps)
    while remaining:
        ready = {i for i, d in remaining.items() if not d}
        if not ready:
            raise ValueError("Task dependency cycle detected.")
        remaining = {i: d - ready for i, d in remaining.items() if i not in ready}


def _assigned(c, t, payload, aid, *, check_version=True):
    if t["tool"] == "studio.node":
        from . import studio

        return studio.runner(c, aid)
    return agents.require(
        c,
        aid,
        t["tool"],
        t["version"] if check_version else None,
        limited=payload["limited"],
    )


def create(data, *, limited=False, studio_plan=None, validate_only=False):
    projects.operator()
    title = projects._text(data["title"], 4000)
    mode = data.get("mode", "Supervised")
    if not title or mode not in ("Manual", "Supervised"):
        raise ValueError("Enter an objective and choose Manual or Supervised.")
    tasks = data["tasks"] if "tasks" in data else suggest(data)
    _validate_graph(tasks)
    if limited and len(tasks) != 1:
        raise ValueError("Limited tests run one local tool.")
    oid = uuid4().hex
    ids = {n: uuid4().hex for n in range(1, len(tasks) + 1)}
    pid = store.scope.get()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        now = time.time()
        c.execute(
            """INSERT INTO objectives(id,owner,project_id,title,mode,state,created)
                  VALUES(?,?,?,?,?,'planned',?)""",
            (oid, permissions.local_identity(), pid, seal(c, oid, title), mode, now),
        )
        if studio_plan:
            from . import studio

            carrier = studio.attach(c, oid, studio_plan)
        event(c, "objective planned", oid=oid, detail=mode)
        for n, t in enumerate(tasks, 1):
            tool = t["tool"]
            internal = studio_plan and tool == "studio.node"
            if internal:
                a = carrier
            elif tool in agents.TOOLS or (
                tool.startswith("ext.") and tool in agents.supported()
            ):
                a = agents.require(c, t["agent_id"], tool, limited=limited)
            else:
                raise PermissionError("Tool unavailable to agents.")
            args = t.get("args", {})
            if tool == "remote.run":
                from . import machines

                guard_op = args.get("operation")
                if (
                    limited
                    or guard_op not in a["available"]
                    or guard_op not in machines.OPS
                    or args.get("workflow")
                ):
                    raise PermissionError(
                        "Grant remote access and the selected inspection tool."
                    )
                if args.get("machine") == "auto":
                    args = {
                        **args,
                        "machine": machines.select(
                            c, a["id"], guard_op, t.get("worker_preferences", {})
                        ),
                    }
            spec = engine.REGISTRY["agent.task" if internal else tool]
            fields = (
                {f["key"]: f for f in spec.fields}
                if tool != agents.WRITE
                else {"path": {"required": True, "default": ""}}
            )
            if (
                not isinstance(args, dict)
                or set(args) - fields.keys()
                or any(not isinstance(v, str) or len(v) > 8000 for v in args.values())
            ):
                raise ValueError("Choose valid bounded arguments for " + tool)
            for k, f in fields.items():
                v = args.get(k, f["default"])
                if (
                    f["required"]
                    and not v.strip()
                    or (f.get("choices") and v not in f["choices"])
                ):
                    raise ValueError("Invalid " + k + " for " + tool)
            if tool in agents.PROJECT:
                path = args.get("path", fields["path"]["default"])
                if not pid or Path(path).is_absolute():
                    raise PermissionError("Use a project-relative path.")
                projects.resolve(path)
            priority = t.get("priority", 5)
            timeout = t.get("timeout", 60 if limited else 600)
            if (
                type(priority) != int
                or not 1 <= priority <= 10
                or type(timeout) != int
                or not 1 <= timeout <= 3600
                or type(t.get("review", False)) != bool
            ):
                raise ValueError("Invalid priority, timeout or review flag.")
            from . import documents

            query = documents.clean(t.get("knowledge_query", ""), 512)
            if query and (
                limited
                or tool == "knowledge.search"
                or "knowledge.search" not in a["available"]
            ):
                raise PermissionError(
                    "Choose one authorized knowledge query for this assignment."
                )
            if tool == "knowledge.search":
                documents.clean(args["text"], 512, True)
            payload = dict(
                knowledge_query=query,
                args=args,
                description=projects._text(t.get("description") or tool, 1000),
                expected=projects._text(
                    t.get("expected") or "Verified registry output", 500
                ),
                review=t.get("review", False),
                timeout=min(60, timeout) if limited else timeout,
                limited=limited,
            )
            if studio_plan:
                payload["studio"] = studio_plan["nodes"][n - 1]
            tid = ids[n]
            c.execute(
                """INSERT INTO agent_tasks(id,objective,position,agent_id,version,tool,payload,priority,state,created)
                      VALUES(?,?,?,?,?,?,?,?,'waiting',?)""",
                (
                    tid,
                    oid,
                    n,
                    a["id"],
                    a["version"],
                    tool,
                    seal(c, tid, payload),
                    priority,
                    now,
                ),
            )
            event(
                c, "task assigned", a["id"], oid, tid, tool + " v" + str(a["version"])
            )
        for n, t in enumerate(tasks, 1):
            deps = t.get("depends", [])
            c.executemany(
                "INSERT INTO agent_edges VALUES(?,?)", [(ids[n], ids[d]) for d in deps]
            )
            parent = t.get("parent", deps[0] if deps else None)
            if parent:
                c.execute(
                    "UPDATE agent_tasks SET parent=? WHERE id=?", (ids[parent], ids[n])
                )
        if validate_only:
            c.rollback()
    return oid


def _terminal(c, t, state, error=None, result=None):
    tid = t["id"]
    now = time.time()
    value = seal(c, tid + "/result", result) if result is not None else None
    c.execute(
        "UPDATE agent_tasks SET state=?,error=?,result=?,finished=? WHERE id=?",
        (state, error, value, now, tid),
    )
    c.execute(
        """UPDATE delegations SET state=?,error=?,result=?,finished=? WHERE task=? AND attempt=?
              AND finished IS NULL""",
        (state, error, value, now, tid, t["attempt"]),
    )
    event(c, state, t["agent_id"], t["objective"], tid, error or "")
    t.update(state=state, error=error, result=value)


def _aggregate(c, obj, rows):
    # Propagate prerequisites even when a plan was supplied out of order.
    byid = {t["id"]: t for t in rows}
    while True:
        blocked = [
            t
            for t in rows
            if t["state"] == "waiting"
            and any(
                byid[d]["state"] in FINAL - {"completed"} for d in _deps(c, t["id"])
            )
        ]
        if not blocked:
            break
        for t in blocked:
            _terminal(c, t, "blocked", "Prerequisite did not complete.")
    states = {t["state"] for t in rows}
    if not states <= FINAL or obj["finished"] is not None:
        return
    findings = []
    verdicts = {}
    for t in rows:
        result = unseal(c, t["id"] + "/result", t["result"]) or {}
        findings.append(
            dict(
                task=t["id"],
                agent=t["agent_id"],
                tool=t["tool"],
                state=t["state"],
                evidence=result.get("evidence"),
                analysis=result.get("analysis"),
                sources=result.get("sources", []),
                error=t["error"],
            )
        )
        verdict = result.get("analysis", {}).get("verdict")
        if verdict in {"pass", "concern"}:
            path = unseal(c, t["id"], t["payload"])["args"].get("path", t["tool"])
            verdicts.setdefault(path, set()).add(verdict)
    conflicts = [p for p, v in verdicts.items() if len(v) > 1]
    state = next(
        (
            s
            for s in (
                "recovery_required",
                "interrupted",
                "cancelled",
                "failed",
                "clarification",
                "review",
                "blocked",
            )
            if s in states
        ),
        "completed",
    )
    if conflicts and state == "completed":
        state = "conflict"
    if obj["state"] == "cancelling" and state != "recovery_required":
        state = "cancelled"
    summary = dict(
        outcome=state,
        completed=sum(t["state"] == "completed" for t in rows),
        total=len(rows),
        conflicts=conflicts,
        findings=findings,
    )
    oid = obj["id"]
    c.execute(
        "UPDATE objectives SET state=?,finished=?,result=? WHERE id=?",
        (state, time.time(), seal(c, oid + "/result", summary), oid),
    )
    event(c, "consolidated", oid=oid, detail=state)


def recover_locked(c):
    for obj in c.execute(
        """SELECT * FROM objectives WHERE owner=? AND state IN ('running','paused','cancelling')""",
        (permissions.local_identity(),),
    ).fetchall():
        if lifecycle._alive(obj["pid"], obj["birth"]):
            continue
        token = store.scope.set(obj["project_id"])
        try:
            rows = _tasks(c, obj["id"])
            for t in rows:
                if t["state"] in ACTIVE:
                    uncertain = any(r["state"] in UNSAFE for r in _runs(c, t["id"]))
                    _terminal(
                        c,
                        t,
                        "recovery_required" if uncertain else "interrupted",
                        "Coordinator stopped. Inspect execution evidence.",
                    )
            c.execute(
                "UPDATE objectives SET state='interrupted' WHERE id=?", (obj["id"],)
            )
            event(c, "coordinator interrupted", oid=obj["id"])
            _aggregate(c, obj, rows)
        finally:
            store.scope.reset(token)


class Coordinator:
    """One desktop controls its own live graphs. SQLite serializes claims across windows."""

    def __init__(self, jobs, stop):
        self.jobs = jobs
        self.session = jobs.session
        self.stop = stop
        self.lock = threading.RLock()
        self.futures = set()

    def handle(self, d):
        projects.operator()
        action = d["action"]
        if action == "suggest":
            return suggest(d)
        if action == "plan":
            return create(d)
        if action == "test":
            oid = create(d, limited=True)
            self.control("start", oid, None, {})
            return oid
        if action == "inspect":
            return inspect(d.get("id"))
        return self.control(action, d["id"], d.get("task"), d)

    def _bind(self, c, oid):
        c.execute(
            """UPDATE objectives SET state='running',session=?,pid=?,birth=?,finished=NULL,result=NULL WHERE id=?""",
            (self.session, os.getpid(), psutil.Process().create_time(), oid),
        )

    def control(self, action, oid, tid, d):
        projects.operator()
        with self.lock:
            with store.db() as c:
                c.execute("BEGIN IMMEDIATE")
                store.check_scope(c)
                obj = _objective(c, oid)
                rows = _tasks(c, oid)
                lookup = {t["id"]: t for t in rows}
                t = lookup.get(tid)
                if tid and not t:
                    raise PermissionError("Task is outside this objective.")
                state = obj["state"]
                if (
                    state in {"running", "paused", "cancelling"}
                    and obj["session"] != self.session
                ):
                    raise PermissionError(
                        "Control this live objective from its originating desktop."
                    )
                if action == "start" and state == "planned":
                    self._bind(c, oid)
                elif action == "pause" and state == "running":
                    c.execute("UPDATE objectives SET state='paused' WHERE id=?", (oid,))
                elif (
                    action == "resume"
                    and state in {"paused", "interrupted"}
                    and not obj["finished"]
                ):
                    self._bind(c, oid)
                elif (
                    action == "initiate"
                    and state == "running"
                    and t
                    and t["state"] == "waiting"
                ):
                    if any(lookup[i]["state"] != "completed" for i in _deps(c, tid)):
                        raise ValueError("Wait for the prerequisite tasks.")
                    c.execute("UPDATE agent_tasks SET initiated=1 WHERE id=?", (tid,))
                elif action == "cancel" and not obj["finished"]:
                    if not t:
                        c.execute(
                            "UPDATE objectives SET state='cancelling' WHERE id=?",
                            (oid,),
                        )
                        obj["state"] = "cancelling"
                    for item in [t] if t else rows:
                        if item["state"] == "waiting":
                            _terminal(c, item, "cancelled", "Cancelled by operator.")
                        elif item["state"] in ACTIVE:
                            c.execute(
                                "UPDATE agent_tasks SET state='cancelling' WHERE id=?",
                                (item["id"],),
                            )
                            for r in _runs(c, item["id"]):
                                if (
                                    not r["parent_run_id"]
                                    and r["attempt"] == item["attempt"]
                                ):
                                    lifecycle._cancel(c, r["run_id"], "user")
                        elif t:
                            raise ValueError("Task is already terminal.")
                    _aggregate(c, obj, rows)
                elif (
                    action in {"retry", "reassign"}
                    and t
                    and t["state"]
                    in {
                        "failed",
                        "interrupted",
                        "recovery_required",
                        "clarification",
                        "waiting",
                    }
                ):
                    if (
                        state == "cancelling"
                        or not _safe(c, t)
                        or (t["state"] == "waiting" and action == "retry")
                    ):
                        raise PermissionError(
                            "No safe retry. Inspect the task and reconcile any external outcome."
                        )
                    payload = unseal(c, tid, t["payload"])
                    aid = d["agent_id"] if action == "reassign" else t["agent_id"]
                    if "studio" in payload and action == "reassign":
                        raise PermissionError(
                            "Save a new workflow version to change the assignment."
                        )
                    a = _assigned(c, t, payload, aid, check_version=False)
                    if t["state"] == "clarification":
                        payload["answer"] = projects._text(d.get("answer", ""), 1000)
                        if not payload["answer"]:
                            raise ValueError("Provide clarification before retrying.")
                    c.execute(
                        """UPDATE agent_tasks SET agent_id=?,version=?,state='waiting',initiated=0,payload=?,error=NULL,result=NULL,finished=NULL WHERE id=?""",
                        (aid, a["version"], seal(c, tid, payload), tid),
                    )
                    if t["state"] != "waiting":
                        c.execute(
                            "UPDATE agent_tasks SET state='waiting',error=NULL,finished=NULL,initiated=0 WHERE objective=? AND state='blocked'",
                            (oid,),
                        )
                        self._bind(c, oid)
                    event(
                        c,
                        "assignment changed",
                        aid,
                        oid,
                        tid,
                        t["tool"] + " v" + str(a["version"]),
                    )
                elif action == "resolve" and state in {"conflict", "review"}:
                    note = projects._text(d.get("answer", ""), 1000)
                    if not note:
                        raise ValueError(
                            "Record a decision on the conflicting findings."
                        )
                    summary = unseal(c, oid + "/result", obj["result"])
                    summary.update(
                        resolution=note,
                        resolved_by=permissions.local_identity(),
                        outcome="reviewed",
                    )
                    c.execute(
                        "UPDATE objectives SET result=?,state='reviewed' WHERE id=?",
                        (seal(c, oid + "/result", summary), oid),
                    )
                else:
                    raise ValueError(
                        "Action is unavailable for the current objective or task state."
                    )
                event(c, action, t["agent_id"] if t else None, oid, tid)
            self.pump(oid)
        return oid

    def pump(self, oid):
        with self.lock:
            if self.stop.is_set():
                return
            ready = []
            with store.db() as c:
                c.execute("BEGIN IMMEDIATE")
                obj = _objective(c, oid)
                if obj["session"] != self.session or obj["finished"]:
                    return
                rows = _tasks(c, oid)
                _aggregate(c, obj, rows)
                if obj["state"] != "running":
                    return
                completed = {t["id"] for t in rows if t["state"] == "completed"}
                active = [t for t in rows if t["state"] in ACTIVE]
                if any(t["tool"] == agents.WRITE for t in active):
                    return
                for t in sorted(rows, key=lambda row: -row["priority"]):
                    if (
                        t["state"] != "waiting"
                        or not set(_deps(c, t["id"])) <= completed
                    ):
                        continue
                    if t["tool"] == agents.WRITE and (ready or active):
                        break
                    payload = unseal(c, t["id"], t["payload"])
                    try:
                        a = _assigned(c, t, payload, t["agent_id"])
                    except PermissionError:
                        _terminal(
                            c, t, "failed", "Agent disabled, changed or missing access."
                        )
                        continue
                    if (
                        "Manual" in (obj["mode"], a["config"]["policy"])
                        and not t["initiated"]
                    ):
                        continue
                    if len(self.futures) + len(ready) >= 64:
                        _terminal(c, t, "failed", "Desktop task queue full.")
                        continue
                    t["attempt"] += 1
                    t["state"] = "queued"
                    c.execute(
                        "UPDATE agent_tasks SET state='queued',attempt=? WHERE id=?",
                        (t["attempt"], t["id"]),
                    )
                    c.execute(
                        "INSERT INTO delegations(task,attempt,agent_id,version,state,started) VALUES(?,?,?,?,'queued',?)",
                        (t["id"], t["attempt"], a["id"], a["version"], time.time()),
                    )
                    event(c, "delegated", a["id"], oid, t["id"], str(t["attempt"]))
                    ready.append((t, payload))
                    if t["tool"] == agents.WRITE:
                        break
                _aggregate(c, _objective(c, oid), rows)
            for t, payload in ready:
                future = self.jobs.pool.submit(
                    copy_context().run, self._worker, t, payload
                )
                self.futures.add(future)
                future.add_done_callback(self._done)

    def _done(self, f):
        with self.lock:
            self.futures.discard(f)
        if not f.cancelled():
            f.result()

    def _worker(self, t, payload):
        # Pin the WAL for this worker without holding a transaction across calls.
        # Opening and closing the last connection on every checkpoint otherwise
        # tears down and recreates the journal while the desktop is polling.
        with store.db() as anchor:
            anchor.execute("SELECT 1 FROM agent_tasks LIMIT 1").fetchone()
            self._execute(t, payload)

    def _execute(self, t, payload):
        from .agent_runtime import run_task

        result = None
        error = None
        try:
            result = run_task(t, payload, self.session)
            state = result["state"]
            error = result.get("error")
        except lifecycle.Cancelled:
            state, error = "cancelled", "Execution cancelled."
        except Exception as exc:
            from .agent_runtime import TaskError

            state = "failed"
            error = (
                str(exc)
                if isinstance(exc, TaskError)
                else (
                    "Time limit reached."
                    if isinstance(exc, TimeoutError)
                    else "Authorization denied or revoked."
                    if isinstance(exc, PermissionError)
                    else "Execution failed · " + type(exc).__name__
                )
            )
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            if any(r["state"] in UNSAFE for r in _runs(c, t["id"])):
                state, error = (
                    "recovery_required",
                    "Verify the external outcome in Execution History.",
                )
            if result:
                idea = result.pop("suggestion", None)
                if idea and state == "completed":
                    from . import memory

                    result["suggestion_id"] = memory.suggest(c, t, result, idea)
            _terminal(c, t, state, error, result)
            _aggregate(c, _objective(c, t["objective"]), _tasks(c, t["objective"]))
        self.pump(t["objective"])

    @staticmethod
    def drain(pending):
        wait([f for f in pending if not f.done()], timeout=5)

    def shutdown(self):
        with self.lock, store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            for obj in c.execute(
                "SELECT * FROM objectives WHERE session=? AND finished IS NULL",
                (self.session,),
            ).fetchall():
                token = store.scope.set(obj["project_id"])
                try:
                    c.execute(
                        "UPDATE objectives SET state='cancelling' WHERE id=?",
                        (obj["id"],),
                    )
                    rows = _tasks(c, obj["id"])
                    for t in rows:
                        if t["state"] == "waiting" or (
                            t["state"] == "queued"
                            and not any(
                                r["attempt"] == t["attempt"] for r in _runs(c, t["id"])
                            )
                        ):
                            _terminal(c, t, "cancelled", "Desktop closed.")
                    event(c, "desktop shutdown", oid=obj["id"])
                    _aggregate(c, {**dict(obj), "state": "cancelling"}, rows)
                finally:
                    store.scope.reset(token)
            return list(self.futures)
