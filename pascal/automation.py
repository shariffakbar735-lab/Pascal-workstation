import json
import re
import time
from contextvars import ContextVar

from . import lifecycle, permissions, projects, store
from .engine import REGISTRY, execute, tool
from .engine import field as f


def validate_steps(steps, allow_saved_workflow=False):
    if not isinstance(steps, list) or not 1 <= len(steps) <= 32:
        raise ValueError("A sequence needs 1–32 steps.")
    for index, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            raise ValueError(f"Step {index} must be an object.")
        spec = REGISTRY.get(step.get("tool", ""))
        if not spec:
            raise ValueError(f"Step {index} must use an automation-enabled local tool.")
        try:
            permissions.check_delegation(
                spec, "AI" if allow_saved_workflow else "Workflow"
            )
        except PermissionError as exc:
            raise ValueError(
                f"Step {index} must use an automation-enabled local tool."
            ) from exc
        args = step.get("args", {})
        if (
            not isinstance(args, dict)
            or set(args) - {v["key"] for v in spec.fields}
            or not all(isinstance(v, str) for v in args.values())
        ):
            raise ValueError(f"Invalid arguments at step {index}.")
        if step.get("on_error", "stop") not in ("continue", "stop") or not isinstance(
            step.get("contains", ""), str
        ):
            raise ValueError(f"Check the condition and failure policy at step {index}.")
    return steps


def as_text(value):
    return (
        value
        if isinstance(value, str)
        else json.dumps(value, ensure_ascii=False, indent=2)
    )


def sequence(steps, text="", source="Workflow", *, identity=""):
    validate_steps(steps, allow_saved_workflow=source == "AI")
    previous, rows = text, []
    lifecycle.progress(0, len(steps), "steps")
    for index, step in enumerate(steps, 1):
        lifecycle.checkpoint()
        if step.get("contains", "") not in as_text(previous):
            rows.append({"tool": step["tool"], "status": "Skipped"})
            lifecycle.progress(index, len(steps), "steps")
            continue
        args = {
            k: as_text(previous) if v == "$previous" else text if v == "$input" else v
            for k, v in step.get("args", {}).items()
        }
        token = lifecycle.step_number.set(index)
        try:
            previous = execute(step["tool"], args, source, session=identity)
            rows.append(
                {"tool": step["tool"], "status": "Completed", "result": previous}
            )
        except (
            permissions.PendingApproval,
            lifecycle.Cancelled,
            lifecycle.DeadlineExceeded,
        ):
            # Approval is a control boundary. A step's continue policy cannot skip it.
            raise
        except Exception as exc:
            if step.get("on_error", "stop") == "stop":
                raise ValueError(
                    f"Step {len(rows) + 1} ({step['tool']}): {exc}"
                ) from exc
            rows.append({"tool": step["tool"], "status": "Failed", "error": str(exc)})
        finally:
            lifecycle.step_number.reset(token)
        lifecycle.progress(index, len(steps), "steps")
    return {"steps": rows, "output": previous}


_reviewed_recipes = ContextVar("reviewed_recipes", default=None)


def snapshot_plan(steps):
    """Bind a reviewed model plan to the exact named workflow definitions."""
    recipes = {}
    for step in steps:
        if step["tool"] == "workflow.run":
            name = step.get("args", {}).get("name")
            if not name or name in {"$input", "$previous"}:
                raise ValueError("Choose an explicit workflow name for review.")
            recipes[name] = validate_steps(store.items("workflow").get(name))
    return {"steps": steps, "workflows": recipes}


def run_snapshot(plan, identity):
    snapshot = json.loads(plan)
    token = _reviewed_recipes.set(snapshot["workflows"])
    agent = permissions.project_agent.set("operator")
    try:
        return sequence(snapshot["steps"], source="AI", identity=identity)
    finally:
        _reviewed_recipes.reset(token)
        permissions.project_agent.reset(agent)


@tool(
    "workflow.run",
    "Run workflow",
    "Workflow Builder",
    "Execute a saved sequence through the local tool engine.",
    [f("name", "Workflow name", required=True), f("text", "Workflow input", "area")],
)
def workflow(name, text):
    recipes = _reviewed_recipes.get()
    if recipes is None:
        recipes = store.items("workflow")
    if name not in recipes:
        raise ValueError("Choose a saved workflow.")
    caller = permissions.active_caller.get()
    if caller and caller.kind == "Schedule":
        return sequence(
            recipes[name], text, "Schedule", identity=caller.identity.partition("/")[2]
        )
    return sequence(recipes[name], text, identity=name)


def script_steps(body):
    steps = []
    for line in body.splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            cmd, _, params = line.strip().partition(" ")
            steps.append({"tool": cmd, "args": json.loads(params or "{}")})
    return validate_steps(steps)


@tool(
    "script.run",
    "Run PASCAL script",
    "Scripts",
    "Execute a saved PASCAL tool script, one registered command per line.",
    [f("name", "Script name", required=True), f("text", "Script input", "area")],
)
def script(name, text):
    body = store.items("script").get(name)
    if body is None:
        raise ValueError("Choose a saved script.")
    return sequence(script_steps(body), text, "Script", identity=name)


def validate_plugin(manifest):
    if not isinstance(manifest, dict) or not re.fullmatch(
        r"[a-z][a-z0-9.-]{1,63}", str(manifest.get("id", ""))
    ):
        raise ValueError("Use a lowercase extension ID (2–64 characters).")
    for key in ("name", "author", "version"):
        if not isinstance(manifest.get(key), str) or not 1 <= len(manifest[key]) <= 100:
            raise ValueError(f"Provide a valid {key}.")
    if manifest.get("permissions") != ["transform"]:
        raise ValueError("Extensions support only the transform permission.")
    for step in validate_steps(manifest.get("steps")):
        permissions.check_delegation(REGISTRY[step["tool"]], "Plugin")
    return manifest


@tool(
    "extension.run",
    "Run extension",
    "Community Plugins",
    "Run an enabled declarative extension by ID.",
    [f("name", "Extension ID", required=True), f("text", "Extension input", "area")],
)
def extension(name, text):
    manifest = store.items("plugin").get(name)
    if not manifest or not manifest.get("enabled"):
        raise ValueError("Install and enable the extension in Plugin Manager.")
    validate_plugin(manifest)
    return sequence(manifest["steps"], text, "Plugin", identity=name)


def schedules():
    with store.db() as c:
        return [
            dict(r)
            for r in c.execute(
                "SELECT * FROM schedules WHERE project_id=? ORDER BY due",
                (store.scope.get(),),
            )
        ]


def schedule(name, recipe, seconds, text=""):
    if (
        not isinstance(name, str)
        or not 1 <= len(name.strip()) <= 100
        or recipe not in store.items("workflow")
        or not 60 <= int(seconds) <= 31536000
    ):
        raise ValueError(
            "Name the task, select a saved workflow and choose a 60-second to one-year interval."
        )
    if not isinstance(text, str) or len(text) > 1000000:
        raise ValueError("Workflow input must be text under 1 MB.")
    with store.db() as c:
        c.execute(
            "INSERT OR REPLACE INTO schedules(name,recipe,seconds,due,enabled,input,project_id) VALUES(?,?,?,?,1,?,?)",
            (
                name,
                recipe,
                int(seconds),
                time.time() + int(seconds),
                text,
                store.scope.get(),
            ),
        )


def run_due(stop=None):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        now = time.time()
        jobs = list(
            c.execute(
                """SELECT * FROM schedules WHERE enabled=1 AND due<=?
                AND (project_id='' OR project_id IN (SELECT id FROM projects WHERE archived=0 AND owner=?))
                AND (?='' OR project_id=?)""",
                (
                    now,
                    permissions.local_identity(),
                    store.scope.get(),
                    store.scope.get(),
                ),
            )
        )
        for job in jobs:
            c.execute(
                "UPDATE schedules SET due=? WHERE name=? AND project_id=?",
                (now + job["seconds"], job["name"], job["project_id"]),
            )
    for job in jobs:
        if stop and stop.is_set():
            break
        try:
            with projects.use(job["project_id"]):
                execute(
                    "workflow.run",
                    {"name": job["recipe"], "text": job["input"]},
                    source="Schedule",
                    session=job["name"],
                )
        except Exception:
            # The dispatcher already recorded the failed attempt. Never retry
            # the claimed occurrence or prevent the next due job from running.
            continue


def scheduler(stop, session="", cleanup=None, coordinator=None):
    token = lifecycle.owner_session.set(session)
    stopping = lifecycle.owner_stop.set(stop)
    try:
        while not stop.wait(3):
            if cleanup:
                cleanup()
            from . import operations

            lifecycle.recover()
            if (store.data_dir() / "restore.paused").exists():
                operations.RUNTIME["monitor"] = "Unknown"
                continue
            operations.tick()
            run_due(stop)
            from . import knowledge

            knowledge.run_due(stop)
            if coordinator and not stop.is_set():
                from . import studio

                studio.tick(coordinator)
    finally:
        lifecycle.owner_stop.reset(stopping)
        lifecycle.owner_session.reset(token)
