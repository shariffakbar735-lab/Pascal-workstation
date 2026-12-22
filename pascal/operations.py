"""Operations projections. No exception bodies, user inputs, provider payloads or paths."""

import json
import os
import re
import shutil
import sqlite3
import sys
import time
from importlib.util import find_spec
from uuid import uuid4

import psutil

from . import (
    engine,
    extensions,
    machines,
    market,
    permissions,
    providers,
    snapshots,
    store,
)
from .dev_state import scope
from .engine import field as f
from .engine import tool

GROUP = "Operations"
WHERE = "owner=? AND project=? AND machine=?"
DEFAULT = dict(interval=60, keep=240, mode="Monitor", hours=0, copies=5, trials=100)
MODES = ["Monitor", "Supervised", "Policy"]

RUNTIME = {}
TICK = {}
BAD = {"failed", "interrupted", "recovery_required", "unknown"}
REMEDIES = {
    "permission_denied": (
        "Missing grant or policy restriction",
        "Inspect the precise action and project grants. Do not bypass a denial.",
    ),
    "timeout": (
        "Deadline reached",
        "Check elapsed time and external effects before considering retry.",
    ),
    "authentication": (
        "Credential rejected",
        "Check the selected account in Provider Setup and revalidate.",
    ),
    "rate_limit": (
        "Provider quota or rate limit",
        "Check quota and wait before another request.",
    ),
    "provider_unavailable": (
        "Endpoint or model not responding",
        "Check the selected model server and run discovery.",
    ),
    "validation": (
        "Output did not meet the saved check",
        "Compare the expected result, actual response and model capabilities.",
    ),
    "process_exit": (
        "Development command exited unsuccessfully",
        "Inspect the build report and diagnostics. Correct the source or command and run it again.",
    ),
    "owner_lost": (
        "Original process no longer available",
        "Inspect external effects in Execution History before reconciliation.",
    ),
    "invalid_input": (
        "Input validation failed",
        "Review required fields, allowed values and formatting.",
    ),
}


def policy(tool, values, caller, project):
    if caller.kind not in permissions.DIRECT and not (
        caller.kind == "Agent" and tool == "ops.report"
    ):
        raise PermissionError("Use a direct workstation session.")
    if tool.startswith("experiment."):
        if not project:
            raise PermissionError("Select a project for AI Engineering.")
        from . import ai_lab

        return ai_lab.target(tool, values)
    if tool == "ops.backup":
        if project:
            raise PermissionError("Use Global for whole-profile backup and restore.")
        if values["snapshot"] and not re.fullmatch(
            r"(manual|migration|scheduled|safety)-[a-f0-9]{32}", values["snapshot"]
        ):
            raise ValueError("Choose a snapshot.")
        return values["action"] + " / managed SQLite profile / " + values["snapshot"][
            :60
        ], {"file.create"}
    if tool == "ops.control":
        if values["incident"] and not re.fullmatch("[0-9a-f]{32}", values["incident"]):
            raise ValueError("Select an incident.")
        return "Operations / " + values["action"] + " / " + values["incident"][:32], {
            "system.configure"
        }
    if tool == "ops.reconnect":
        cfg = providers.enabled().get(values["provider"])
        if not cfg:
            raise ValueError("Select an enabled provider.")
        return "Refresh configured provider catalogue / " + cfg["kind"] + " / " + cfg[
            "endpoint"
        ], {"network.access"}
    return "Scoped operational evidence", set()


def config(c):
    r = c.execute(
        "SELECT revision,data FROM op_config WHERE "
        + WHERE
        + " ORDER BY revision DESC LIMIT 1",
        scope(),
    ).fetchone()
    return (r[0], json.loads(r[1])) if r else (0, DEFAULT.copy())


def save(c, revision, settings):
    c.execute(
        "INSERT INTO op_config VALUES(?,?,?,?,?,?)",
        (*scope(), revision + 1, time.time(), json.dumps(settings)),
    )
    c.execute(
        "DELETE FROM op_config WHERE " + WHERE + " AND revision<=?",
        (*scope(), revision - 19),
    )


def evidence(**fields):
    rid = permissions.active_run.get()
    if not rid:
        return
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        c.execute(
            "INSERT OR REPLACE INTO op_links VALUES(?,?,?,?,?,?)",
            (rid, *scope(), time.time(), json.dumps(fields, allow_nan=False)),
        )
        prune(c, "op_links", config(c)[1]["keep"] * 3)


def prune(c, table, n):
    c.execute(
        f"DELETE FROM {table} WHERE rowid IN (SELECT rowid FROM {table} WHERE "
        + WHERE
        + " ORDER BY stamp DESC LIMIT -1 OFFSET ?)",
        (*scope(), n),
    )


def healthcheck(c):
    try:
        before = time.perf_counter()
        ok = c.execute("PRAGMA quick_check(1)").fetchone()[0] == "ok"
        return ("Healthy" if ok else "Degraded"), round(
            (time.perf_counter() - before) * 1000, 2
        )
    except sqlite3.Error:
        return "Unavailable", None


def sample(c, cfg, force=False):
    now = time.time()
    last = c.execute(
        "SELECT stamp,data FROM op_samples WHERE "
        + WHERE
        + " ORDER BY stamp DESC LIMIT 1",
        scope(),
    ).fetchone()
    if not force and last and now - last[0] < cfg["interval"]:
        return json.loads(last[1])
    proc = psutil.Process()
    cpu = proc.cpu_times()
    start = time.perf_counter()
    queue = c.execute(
        "SELECT count(*) FROM runs WHERE account=? AND project_id=? AND state IN ('queued','waiting_approval')",
        scope()[:2],
    ).fetchone()[0]
    item = dict(
        stamp=now,
        queryMs=round(1000 * (time.perf_counter() - start), 3),
        queue=queue,
        rssMiB=round(proc.memory_info().rss / 1048576, 2),
        processSeconds=round(cpu.user + cpu.system, 3),
        systemCPU=psutil.cpu_percent(0.05),
        freeGiB=round(psutil.virtual_memory().available / 2**30, 2),
        diskGiB=round(shutil.disk_usage(store.data_dir()).free / 2**30, 2),
    )
    c.execute(
        "INSERT OR IGNORE INTO op_samples VALUES(?,?,?,?,?)",
        (*scope(), now, json.dumps(item)),
    )
    prune(c, "op_samples", cfg["keep"])
    return item


def tick():
    now = time.time()
    if now - TICK.get("sample", 0) < 10:
        return
    TICK["sample"] = now
    try:
        with store.db() as c:
            rev, cfg = config(c)
            sample(c, cfg)
            allowed = store.profile(c).get("modifications", True)
        if rev and cfg["hours"] and allowed and not store.scope.get():
            due = max(
                [
                    r["stamp"]
                    for r in snapshots.inventory()
                    if r["id"].startswith("scheduled-")
                ]
                + [0]
            )
            if now - due >= cfg["hours"] * 3600 and now - TICK.get("backup", 0) > 300:
                TICK["backup"] = now
                permissions.check_access({"system.modify", "file.create"})
                snapshots.make("scheduled", cfg["copies"])
        RUNTIME["monitor"] = "Healthy"
    except Exception:
        RUNTIME["monitor"] = "Degraded"


def environment():
    rows = []

    def add(name, state, current, expected, repair, required=False):
        rows.append(
            dict(
                component=name,
                state=state,
                current=current,
                expected=expected,
                mandatory=required,
                action=repair,
            )
        )

    add(
        "Python",
        "Healthy",
        sys.version.split()[0],
        "Bundled runtime",
        "Repair the application installation.",
        True,
    )
    for module in (
        "cryptography",
        "psutil",
        "keyring",
        "webview",
        "reportlab",
        "pypdf",
    ):
        try:
            installed = bool(find_spec(module))
        except (ValueError, ImportError):
            installed = False
        add(
            module,
            "Healthy" if installed else "Unavailable",
            "Found" if installed else "Missing",
            "Importable",
            "Repair the portable installation.",
            module != "webview" or bool(RUNTIME.get("native")),
        )
    for name in (
        "git",
        "node",
        "docker",
        "kubectl",
        "ollama",
        "nvidia-smi",
        "aws",
        "az",
        "gcloud",
    ):
        found = bool(shutil.which(name))
        add(
            name,
            "Healthy" if found else "Not configured",
            "On PATH" if found else "Missing",
            "Executable only",
            "Install if needed and refresh PATH. Connectivity requires a separate check.",
        )
    add(
        "Desktop bridge",
        "Healthy" if RUNTIME.get("native") else "Unknown",
        "Native session" if RUNTIME.get("native") else "Browser or CLI",
        "WebView2 on Windows",
        "Check Desktop Diagnostics for runtime installation.",
    )
    add(
        "Profile access",
        "Healthy" if os.access(store.data_dir(), os.R_OK | os.W_OK) else "Unavailable",
        "Read/write access check",
        "Readable and writable",
        "Check the profile folder permissions.",
        True,
    )
    add(
        "Network interface",
        "Healthy"
        if any(
            r.isup and "loopback" not in i.lower()
            for i, r in psutil.net_if_stats().items()
        )
        else "Unknown",
        "Local link check only",
        "Active interface",
        "Check adapter and endpoint separately.",
    )
    return rows


def logs(c, n):
    rows = c.execute(
        """SELECT r.run_id id,r.created,r.started,r.finished,r.root_id root,r.parent_run_id parent,r.project_id project,
    r.tool_id tool,r.caller_type caller,r.error,r.state,r.attempt,r.cpu_ms cpu,r.retry_of retry,r.reason,
    a.status approval,t.agent_id agent,t.objective objective,d.machine machine,l.data fields,
    (SELECT flow FROM studio_receipts WHERE reference=t.objective AND owner=r.account AND project=r.project_id AND machine=? LIMIT 1) workflow,
    (SELECT plugin FROM extension_events WHERE run=r.run_id AND owner=r.account AND project=r.project_id AND machine=? LIMIT 1) plugin
    FROM runs r LEFT JOIN approvals a ON a.approval_id=r.approval_id
    LEFT JOIN agent_runs ar ON ar.run_id=r.run_id LEFT JOIN agent_tasks t ON t.id=ar.task
    LEFT JOIN rm_dispatch d ON d.run=r.run_id LEFT JOIN op_links l ON l.run=r.run_id AND l.project=r.project_id AND l.owner=r.account AND l.machine=?
    WHERE r.account=? AND r.project_id=? AND r.tool_id NOT IN ('ops.inspect','ops.report') ORDER BY r.created DESC LIMIT ?""",
        (scope()[2],) * 3 + scope()[:2] + (n,),
    )
    now = time.time()
    out = []
    for row in rows:
        r = dict(row)
        if not dict.__contains__(engine.REGISTRY, r["tool"]) and not re.fullmatch(
            r"ext\.[a-z0-9.-]{1,128}", r["tool"]
        ):
            r["tool"] = "unregistered"
        if r["workflow"] and not re.fullmatch("[a-f0-9]{32}", r["workflow"]):
            r["workflow"] = "studio"
        r.update(json.loads(r.pop("fields") or "{}"))
        if r["error"] == "handler_error" and r["tool"] == "dev.run":
            rep = c.execute(
                "SELECT 1 FROM dev_reports WHERE run=? AND " + WHERE,
                (r["id"], *scope()),
            ).fetchone()
            if rep:
                r["error"] = "process_exit"
        r["trace"] = r["objective"] or r["root"]
        r["component"] = r["tool"].split(".")[0]
        r["ms"] = round(
            1000 * max(0, (r["finished"] or now) - (r["started"] or r["created"]))
        )
        r["severity"] = (
            "Error"
            if r["state"] in BAD or r.get("error") or r["reason"] == "timeout"
            else "Warning"
            if r["state"] == "cancelled"
            else "Info"
        )
        r["decision"] = r["approval"] or (
            "Denied"
            if r["error"] == "permission_denied"
            else "Dispatched"
            if r["started"]
            else "Pending or not dispatched"
        )
        out.append(r)
    return out


def diagnoses(rows, health):
    result = []
    for r in rows:
        if r["severity"] != "Error":
            continue
        code = r["error"] or r["reason"] or r["state"]
        hypothesis, action = REMEDIES.get(
            code,
            (
                "Handler, input or dependency failure",
                "Inspect this trace and the component report before retrying.",
            ),
        )
        result.append(
            dict(
                component=r["tool"],
                code=code,
                severity="Error",
                time=r["finished"] or r["created"],
                evidence=r["id"],
                binding=r.get("binding"),
                trace=r["trace"],
                hypothesis=hypothesis,
                confidence="Observed outcome, cause unconfirmed",
                action=action,
            )
        )
    for h in health:
        if h["state"] in ("Unavailable", "Degraded"):
            result.append(
                dict(
                    component=h["component"],
                    code=h["state"],
                    time=time.time(),
                    severity="Critical" if h["mandatory"] else "Warning",
                    evidence=h["current"],
                    trace=None,
                    hypothesis="Dependency or configuration issue",
                    confidence="Observed status, cause unconfirmed",
                    action=h["action"],
                )
            )
    return result


def incidents(c, diagnostics, cfg):
    previous = [
        json.loads(r[0])
        for r in c.execute(
            "SELECT data FROM op_incidents WHERE " + WHERE + " ORDER BY stamp DESC",
            scope(),
        )
    ]
    by = {}
    for i in previous:
        by.setdefault(i["signature"], i)
    for d in reversed(diagnostics):
        sig = (
            d["component"]
            + "/"
            + d["code"]
            + ("/" + d["binding"] if d.get("binding") else "")
        )
        old = by.get(sig)
        if old and d["trace"] and d["time"] <= old["last"]:
            continue
        if old and old["status"] != "Resolved" and not d["trace"]:
            continue
        if not old or old["status"] == "Resolved":
            old = by[sig] = dict(
                **d,
                id=uuid4().hex,
                signature=sig,
                status="Open",
                detected=time.time(),
                history=[],
                related=[],
                count=0,
                confirmed=None,
            )
        old["last"] = d["time"]
        old["count"] += 1
        old["related"] = (old["related"] + [d["evidence"]])[-20:]
        if old["status"] == "Verified":
            old["status"] = "Monitoring"
        save_incident(c, old)
    prune(c, "op_incidents", cfg["keep"])
    return [
        json.loads(r[0])
        for r in c.execute(
            "SELECT data FROM op_incidents WHERE " + WHERE + " ORDER BY stamp DESC",
            scope(),
        )
    ]


def save_incident(c, i):
    c.execute(
        "INSERT OR REPLACE INTO op_incidents VALUES(?,?,?,?,?,?,?,?)",
        (i["id"], *scope(), i["signature"], i["status"], i["last"], json.dumps(i)),
    )


def platform(c, rows, metric):
    state, latency = healthcheck(c)
    result = []

    def add(component, state, current, action, required=False, depends="SQLite"):
        matches = [
            r
            for r in rows
            if r["component"] == component.lower()
            and r["state"] == "completed"
            and not r["error"]
        ]
        result.append(
            dict(
                component=component,
                state=state,
                current=current,
                mandatory=required,
                depends=depends,
                lastSuccess=matches[0]["finished"] if matches else None,
                action=action,
            )
        )

    add(
        "Backend",
        "Healthy",
        "Local handler running",
        "Restart PASCAL if the bridge stops responding.",
        True,
        "Python",
    )
    add(
        "SQLite",
        state,
        dict(quickCheckMs=latency),
        "Inspect the database and use a verified snapshot.",
        True,
        "Profile storage",
    )
    add(
        "Background",
        RUNTIME.get("monitor", "Unknown"),
        dict(
            initializationMs=RUNTIME.get("startup"),
            requestMs=RUNTIME.get("duration"),
            scheduler=bool(RUNTIME.get("thread") and RUNTIME["thread"].is_alive()),
        ),
        "Check scheduled actions and backup folder.",
        True,
    )
    add(
        "Resources",
        "Degraded" if min(metric["diskGiB"], metric["freeGiB"]) < 0.5 else "Healthy",
        metric,
        "Review storage and memory pressure.",
        True,
        "Host",
    )
    if not store.scope.get():
        startup = c.execute(
            "SELECT time,tool FROM activity WHERE project_id='' AND tool IN ('session.open','session.startup') ORDER BY id DESC LIMIT 2"
        ).fetchall()
        if any(r[1] == "session.startup" for r in startup):
            add(
                "Previous desktop startup",
                "Degraded",
                next(r[0] for r in startup if r[1] == "session.startup"),
                "Check the WebView2 runtime and profile permissions. Restart and inspect the next session.",
                True,
                "Desktop bridge",
            )
    people = c.execute(
        "SELECT count(*) FROM agents WHERE owner=? AND home IN ('',?) AND retired=0",
        scope()[:2],
    ).fetchone()[0]
    counts = {
        r[0]: r[1]
        for r in c.execute(
            "SELECT t.state,count(*) FROM agent_tasks t JOIN objectives o ON o.id=t.objective WHERE o.owner=? AND o.project_id=? GROUP BY t.state",
            scope()[:2],
        )
    }
    add(
        "Agent",
        "Not configured" if not people else "Healthy",
        dict(registered=people, tasks=counts, tools=len(engine.REGISTRY)),
        "Check explicit grants and agent versions.",
        False,
        "Dispatcher, permission service",
    )

    def recent(name, matches, detail, action, dependency):
        latest = next((r for r in matches if r["finished"]), None)
        status = "Unknown"
        if latest:
            detail.update(
                lastExecution=latest["id"],
                lastStatus=latest["state"],
                ms=latest["ms"],
                lastSuccessfulRequest=next(
                    (
                        r["finished"]
                        for r in matches
                        if r["state"] == "completed" and not r["error"]
                    ),
                    None,
                ),
                failures=sum(r["severity"] == "Error" for r in matches),
            )
            if time.time() - latest["finished"] < 300:
                if latest["severity"] == "Error":
                    status = "Degraded"
                elif latest["state"] == "completed":
                    status = "Healthy"
        add(name, status, detail, action, False, dependency)
        result[-1]["lastSuccess"] = detail.get("lastSuccessfulRequest")

    accounts = providers.accounts()
    if not accounts:
        add(
            "Providers",
            "Not configured",
            0,
            "Connect a provider in AI Provider Setup Center.",
        )
    for kind, cfg in accounts.items():
        matches = [r for r in rows if r.get("provider") == kind]
        detail = dict(
            enabled=cfg.get("enabled"),
            models=len(cfg.get("models", [])),
            lastDiscovery=cfg.get("checked"),
            auth="Unknown" if kind not in providers.LOCAL else "Local",
            rateLimits=sum(r.get("error") == "rate_limit" for r in matches),
        )
        if matches and matches[0].get("error") == "authentication":
            detail["auth"] = "Rejected"
        recent(
            "Provider " + kind,
            matches if cfg.get("enabled") else [],
            detail,
            "Revalidate the configured provider and check model features.",
            "Provider adapter, endpoint",
        )
    remote = []
    for r in c.execute(
        """SELECT * FROM rm_machines WHERE owner=? AND mode!='removed' AND (?='' OR EXISTS(SELECT 1 FROM rm_grants WHERE machine=rm_machines.id AND project=?))""",
        (*scope()[:2], store.scope.get()),
    ):
        caps = json.loads(r["caps"])
        remote.append(
            dict(
                machine=r["id"],
                heartbeat=r["seen"],
                status=machines.status(r),
                reported={
                    k: caps[k]
                    for k in ("os", "platform", "free_mb", "cpu", "arch")
                    if k in caps
                },
            )
        )
    online = sum(m["status"] == "connected" for m in remote)
    add(
        "Remote",
        "Not configured"
        if not remote
        else "Healthy"
        if online == len(remote)
        else "Degraded"
        if online
        else "Unavailable",
        remote,
        "Review enrollment, heartbeat and project grants.",
        False,
        "Transport, remote worker",
    )
    plugins = []
    try:
        state = extensions.read(c)
        for key, item in state["installed"].items():
            p = dict(plugin=key, enabled=extensions.active(item))
            try:
                extensions.check_dependencies(state["installed"], key, p["enabled"])
                p["publisher"] = market.label(item["manifest"], state)
                p["valid"] = extensions.sdk.digest(item["manifest"]) == item["digest"]
            except (PermissionError, ValueError):
                p["valid"] = False
            plugins.append(p)
        status = (
            "Not configured"
            if not plugins
            else "Healthy"
            if all(p["valid"] for p in plugins)
            else "Degraded"
        )
    except Exception:
        status = "Unavailable"
    add(
        "Plugins",
        status,
        plugins,
        "Review validation, compatibility and grants in Plugin Manager.",
        False,
        "SDK, installed dependencies",
    )
    recent(
        "Durable",
        [r for r in rows if r["tool"] == "studio.health"],
        next(
            (
                r["service"]
                for r in rows
                if r.get("service") and r["tool"] == "studio.health"
            ),
            {"worker": "Unknown until a worker reports"},
        ),
        "Run the Durable health check in Automation Studio.",
        "API, PostgreSQL, worker",
    )
    for name, word in [
        ("Docker", "docker"),
        ("Kubernetes", "kube"),
        ("Cloud", "cloud"),
    ]:
        recent(
            name,
            [r for r in rows if r["tool"].startswith(("infra." + word, word + "."))],
            {},
            "Review the latest scoped Infrastructure report.",
            "Configured endpoint",
        )
    return result


def performance(rows, samples):
    done = [r for r in rows if r["finished"]]
    flows = [r for r in done if r["tool"] == "agent.task" and r["workflow"]]
    return dict(
        executions=len(rows),
        failures=sum(r["severity"] == "Error" for r in done),
        denials=sum(r["error"] == "permission_denied" for r in rows),
        retryCount=sum(bool(r["retry"]) or r["attempt"] > 1 for r in rows),
        completedLastMinute=sum(
            r["state"] == "completed" and time.time() - r["finished"] <= 60
            for r in done
        ),
        workflowSteps=len(flows),
        workflowCompleted=sum(r["state"] == "completed" for r in flows),
        memoryGrowthMiB=round(samples[0]["rssMiB"] - samples[-1]["rssMiB"], 2)
        if len(samples) > 1
        else None,
        longest=[
            dict(tool=r["tool"], execution=r["id"], ms=r["ms"], threadCpuMs=r["cpu"])
            for r in sorted(rows, key=lambda r: -r["ms"])[:5]
        ],
    )


def policy_check(c, cfg, history, rows):
    """Only refresh local measurements. Never replay a tool or resolve an incident."""
    if config(c)[1] != cfg:
        return
    try:
        permissions._check_policy(
            permissions._policy(c), {"system.modify", "system.configure"}
        )
    except PermissionError:
        return
    for i in history:
        if i.get("policyChecked") or i["status"] != "Open":
            continue
        if not i["trace"] and i["component"] not in {"SQLite", "Resources", "Plugins"}:
            continue
        if i["trace"] and not any(
            r["tool"] == i["component"] and r["finished"] and r["finished"] > i["last"]
            for r in rows
        ):
            continue
        fresh = sample(c, cfg, True)
        result = verify(c, i, cfg)
        i.update(policyChecked=True, status="Verified" if result else "Monitoring")
        i["history"].append(
            dict(
                action="Policy recheck",
                stamp=fresh["stamp"],
                execution=permissions.active_run.get(),
                result=result,
                status=i["status"],
            )
        )
        save_incident(c, i)
        break


def snapshot():
    with store.db() as c:
        store.check_scope(c)
        rev, cfg = config(c)
        metric = sample(c, cfg)
        samples = [
            json.loads(r[0])
            for r in c.execute(
                "SELECT data FROM op_samples WHERE "
                + WHERE
                + " ORDER BY stamp DESC LIMIT ?",
                (*scope(), cfg["keep"]),
            )
        ]
        rows = logs(c, cfg["keep"])
        health = platform(c, rows, metric)
    env = environment()
    diag = diagnoses(rows, health + env)
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        history = incidents(c, diag, cfg)
        if (
            cfg["mode"] == "Policy"
            and permissions.active_caller.get()
            and permissions.active_caller.get().kind in permissions.DIRECT
        ):
            policy_check(c, cfg, history, rows)
    return dict(
        stamp=time.time(),
        health=health,
        environment=env,
        logs=rows,
        diagnostics=diag,
        incidents=history,
        samples=samples,
        revision=rev,
        config=cfg,
        performance=performance(rows, samples),
        backups=[] if store.scope.get() else snapshots.inventory(),
    )


@tool(
    "ops.inspect",
    "Operational evidence",
    GROUP,
    "Inspect scoped health, traces and deduplicated incidents.",
)
def inspect():
    return snapshot()


@tool(
    "ops.report",
    "Operational intelligence report",
    GROUP,
    "Summarise current observations without model inference or credentials.",
)
def report():
    s = snapshot()
    return dict(
        measurements=s["performance"],
        sample=s["samples"][0],
        attention=[
            h["component"]
            for h in s["health"]
            if h["state"] in ("Unavailable", "Degraded")
        ],
        incidents=[
            dict(
                id=i["id"],
                component=i["component"],
                status=i["status"],
                occurrences=i["count"],
                observed=i["code"],
                trace=i["trace"],
                evidence=i["related"][-2:],
                hypothesis=i["hypothesis"],
                recommendation=i["action"],
            )
            for i in s["incidents"][:5]
        ],
        recentAI=[
            dict(
                trace=r["trace"],
                execution=r["id"],
                status=r["state"],
                ms=r["ms"],
                error=r["error"],
            )
            for r in s["logs"]
            if r.get("provider") or r.get("agent")
        ][:5],
    )


@tool(
    "ops.control",
    "Manage recovery",
    GROUP,
    "Review an exact settings change, verification or incident transition.",
    [
        f(
            "action",
            "Action",
            choices=[
                "Configure",
                "Rollback",
                "Monitor",
                "Verify",
                "Resolve",
                "Refresh measurements",
                "Reload plugins",
            ],
            required=True,
        ),
        f("revision", "Settings revision", default="0"),
        f("incident", "Incident"),
        f("settings", "Configuration", default="{}"),
    ],
    permission="modify",
)
def control(action, revision, incident, settings):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        rev, cfg = config(c)
        if int(revision) != rev:
            raise ValueError("Configuration changed. Refresh Operations.")
        if action == "Configure":
            new = {**DEFAULT, **json.loads(settings)}
            if new.keys() != DEFAULT.keys() or new["mode"] not in MODES:
                raise ValueError("Invalid configuration.")
            for key, lo, hi in [
                ("interval", 10, 3600),
                ("keep", 30, 1000),
                ("trials", 5, 500),
                ("hours", 0, 720),
                ("copies", 1, 30),
            ]:
                if type(new[key]) != int or not lo <= new[key] <= hi:
                    raise ValueError(f"Choose {key} between {lo} and {hi}.")
            if store.scope.get() and new["hours"]:
                raise PermissionError("Schedule whole-profile backups in Global.")
            save(c, rev, new)
            return new
        if cfg["mode"] == "Monitor":
            raise PermissionError("Select Supervised or Policy before recovery.")
        if action == "Rollback":
            row = c.execute(
                "SELECT data FROM op_config WHERE " + WHERE + " AND revision=?",
                (*scope(), rev - 1),
            ).fetchone()
            old = json.loads(row[0]) if row else DEFAULT.copy()
            save(c, rev, old)
            return old
        if action == "Refresh measurements":
            return sample(c, cfg, True)
        if action == "Reload plugins":
            return dict(revalidated=len(list(extensions.live(extensions.read(c)))))
        row = c.execute(
            "SELECT data FROM op_incidents WHERE " + WHERE + " AND id=?",
            (*scope(), incident),
        ).fetchone()
        if not row:
            raise PermissionError("Select a scoped incident.")
        i = json.loads(row[0])
        if i["status"] == "Resolved":
            raise ValueError("Already resolved.")
        result = None
        if action == "Verify":
            if i.get("attempts", 0) >= 3:
                raise ValueError("Verification limit reached. Investigate manually.")
            i["attempts"] = i.get("attempts", 0) + 1
            result = verify(c, i, cfg)
            i["status"] = "Verified" if result else "Monitoring"
        elif action == "Resolve":
            if i["status"] != "Verified" or not verify(c, i, cfg):
                raise ValueError("Verify current evidence first.")
            i["status"] = "Resolved"
        else:
            i["status"] = "Monitoring"
        i["history"] = (
            i["history"]
            + [
                dict(
                    action=action,
                    time=time.time(),
                    execution=permissions.active_run.get(),
                    result=result,
                    status=i["status"],
                )
            ]
        )[-32:]
        save_incident(c, i)
        return i


def verify(c, i, cfg):
    rows = logs(c, cfg["keep"])
    if i["trace"]:
        latest = next(
            (
                r
                for r in rows
                if r["tool"] == i["component"]
                and (not i.get("binding") or r.get("binding") == i["binding"])
                and r["finished"]
                and r["finished"] > i["last"]
            ),
            None,
        )
        return (
            latest["id"]
            if latest and latest["state"] == "completed" and not latest["error"]
            else None
        )
    checks = platform(c, rows, sample(c, cfg)) + environment()
    return next(
        (
            h["component"]
            for h in checks
            if h["component"] == i["component"] and h["state"] == "Healthy"
        ),
        None,
    )


@tool(
    "ops.reconnect",
    "Revalidate provider",
    GROUP,
    "Request the configured catalogue without sending any prompts.",
    [f("provider", "Provider", required=True)],
    permission="review",
    network=True,
)
def reconnect(provider):
    cfg = providers.enabled()[provider]
    try:
        info = providers.discover(provider, cfg["endpoint"], "")
    except ValueError as exc:
        evidence(provider=provider, error=category(exc))
        raise
    evidence(provider=provider)
    return dict(models=info["models"], checked=info["checked"])


def category(exc):
    msg = str(exc)
    if "HTTP 401" in msg or "HTTP 403" in msg:
        return "authentication"
    if "HTTP 429" in msg:
        return "rate_limit"
    if "HTTP 400" in msg:
        return "unsupported_request"
    return "provider_unavailable"


@tool(
    "ops.backup",
    "Profile snapshots",
    GROUP,
    "Create or inspect an encrypted local backup, restore preferences or stage a full profile.",
    [
        f(
            "action",
            "Action",
            choices=["Create", "Preview", "Preferences", "Full"],
            required=True,
        ),
        f("snapshot", "Snapshot"),
        f("token", "Preview binding"),
    ],
    permission="modify",
)
def backup(action, snapshot, token):
    if store.scope.get():
        raise PermissionError("Use Global for snapshots.")
    if action == "Create":
        with store.db() as c:
            keep = config(c)[1]["copies"]
        return snapshots.make("manual", keep)
    if action == "Preview":
        return snapshots.preview(snapshot)
    return snapshots.restore(snapshot, token, action)


def observe(tool, values, result, error):
    """Called only inside an authorized dispatch. Allowlist telemetry by tool."""
    if tool == "studio.health" and isinstance(result, dict):
        info = result.get("service", {})
        service = {
            k: info[k]
            for k in ("api", "postgres", "workers", "redis")
            if info.get(k) in ("healthy", "unavailable")
        }
        service["queue"] = {
            k: v
            for k, v in info.get("queue", {}).items()
            if k
            in {
                "PENDING",
                "QUEUED",
                "RUNNING",
                "FAILED",
                "COMPLETED",
                "CANCELLED",
                "PAUSED",
                "RETRYING",
            }
            and type(v) == int
        }
        fields = dict(service=service)
        if not result.get("compatible") or service.get("workers") != "healthy":
            fields.update(error="durable_unavailable")
        evidence(**fields)
    elif tool == "studio.durable" and re.fullmatch(
        "[0-9a-f]{32}", values.get("nonce", "")
    ):
        evidence(workflow=values["nonce"], operation=values["action"])
    elif tool in {"agent.model", "studio.generate"}:
        kind = values["kind"]
        if kind in providers.enabled():
            fields = dict(provider=kind, model=providers.model_id(values["model"]))
            if error:
                fields["error"] = category(error)
            evidence(**fields)
    elif tool in {"dev.run", "dev.verify", "dev.package", "remote.run"}:
        import hmac

        with store.db() as c:
            key = permissions._key(c)
        evidence(
            binding=hmac.digest(
                key, b"operation:" + permissions._canonical(values), "sha256"
            ).hex()[:20]
        )


engine.observer = observe
