"""Shared registry, input validation, permission checks and execution log."""

import json
import logging
import sqlite3
import sys
import time
from dataclasses import asdict, dataclass, replace

from . import VERSION, lifecycle, permissions, store

# Optional status projection registered by the desktop/CLI modules.
observer = None


class Registry(dict):
    """Built-ins plus a late-bound view of contributions in the caller's scope."""

    extensions = None

    def get(self, name, default=None):
        if self.extensions and isinstance(name, str) and name.startswith("ext."):
            return self.extensions.resolve(name) or default
        return super().get(name, default)

    def __missing__(self, name):
        spec = self.get(name)
        if spec is None:
            raise KeyError(name)
        return spec

    def __contains__(self, name):
        return self.get(name) is not None

    def scoped(self):
        yield from self.values()
        if self.extensions:
            yield from self.extensions.specs()


REGISTRY = Registry()
HANDLERS = {}
logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExecutionRequest:
    """Trusted adapter input for synchronous local dispatch."""

    tool_id: str
    inputs: dict | None = None
    source: str = "CLI"
    # Accepted only for compatibility. A boolean supplies no authority.
    approved: bool = False
    approval_id: str | None = None
    session: str = ""
    timeout: float | None = None
    idempotency_key: str | None = None
    retry_of: str | None = None
    plugin_id: str = ""


@dataclass(frozen=True)
class ExecutionResult:
    run_id: str
    parent_run_id: str | None
    value: dict | list | str
    approval_id: str | None = None


def field(key, label, kind="text", default="", choices=None, required=False, hint=""):
    return dict(
        key=key,
        label=label,
        kind=kind,
        default=default,
        choices=choices or [],
        required=required,
        hint=hint,
    )


@dataclass
class Tool:
    id: str
    name: str
    group: str
    description: str
    fields: list
    output: str
    permission: str
    network: bool
    automated: bool
    version: str = VERSION
    platforms: tuple = ("Windows", "macOS", "Linux")


def tool(
    id,
    name,
    group,
    description,
    fields=(),
    output="object",
    permission="local",
    network=False,
    automated=False,
    platforms=("Windows", "macOS", "Linux"),
):
    def register(fn):
        if id in REGISTRY:
            raise RuntimeError(f"Duplicate tool: {id}")
        REGISTRY[id] = Tool(
            id,
            name,
            group,
            description,
            list(fields),
            output,
            permission,
            network,
            automated,
            platforms=platforms,
        )
        HANDLERS[id] = fn
        return fn

    return register


def catalog():
    return [
        asdict(t)
        for t in REGISTRY.scoped()
        if t.group not in {"Agent runtime", "Knowledge operations"}
    ]


def execute(
    id, inputs=None, source="CLI", approved=False, *, approval_id=None, session=""
):
    return execute_request(
        ExecutionRequest(id, inputs, source, approved, approval_id, session)
    ).value


def execute_request(request: ExecutionRequest) -> ExecutionResult:
    return execute_prepared(*prepare(request))


def prepare(request):
    if isinstance(request.inputs, dict):
        request = replace(request, inputs=request.inputs.copy())
    spec = REGISTRY.get(request.tool_id)
    handler = HANDLERS.get(request.tool_id)
    if (
        isinstance(request.tool_id, str)
        and request.tool_id.startswith("ext.")
        and REGISTRY.extensions
    ):
        ident = request.tool_id.split(".")[1]
        if request.plugin_id and request.plugin_id != ident:
            raise PermissionError("Plugin identity mismatch.")
        request = replace(request, plugin_id=ident)
        if not spec:
            raise PermissionError(
                "Extension unavailable. Check installation, version, grants and dependencies."
            )
        handler = REGISTRY.extensions.handler(spec)
    elif request.plugin_id:
        raise PermissionError("Plugins cannot directly call arbitrary host tools.")
    return request, spec, handler, lifecycle.Run(request, spec)


def execute_prepared(request, spec, handler, run):
    for retry in range(run.config["retries"] + 1):
        try:
            return _dispatch(request, spec, handler, run)
        except (ConnectionError, TimeoutError) as exc:
            if (
                isinstance(exc, lifecycle.DeadlineExceeded)
                or not run.started
                or run.parent
                or request.tool_id not in lifecycle.SAFE
                or request.approval_id
                or retry >= run.config["retries"]
                or run.stopped
            ):
                raise
            request = replace(request, retry_of=run.id, idempotency_key=None)
            run = lifecycle.Run(
                request, spec, delay=min(30, run.config["backoff_ms"] * 2**retry / 1000)
            )


def execute_interactive(request, handler):
    """Adapter-owned local actions share dispatch without exposing a shell tool to the registry."""
    operations = {
        "shell.open": ("GUI", "modify", ()),
        "files.pcap": ("GUI", "modify", ("destination", "text")),
        "files.brief": (
            "GUI",
            "modify",
            ("destination", "report", "revision", "format", "severity"),
        ),
        "files.export": ("GUI", "modify", ("destination", "text")),
        "environment.guide": ("GUI", "local", ("url",)),
        "history.clear": ("GUI", "review", ()),
        "ai.plan": ("GUI", "review", ("plan",)),
        "workflow.import": ("CLI", "review", ("name", "document", "previous")),
        "script.import": ("CLI", "review", ("name", "document", "previous")),
    }
    source, permission, keys = operations[request.tool_id]
    embedded_import = source == "CLI" and request.source == "Terminal"
    if (
        request.source != source and not embedded_import
    ) or permissions.active_run.get() is not None:
        raise PermissionError("Interactive action requires the local user.")
    spec = Tool(
        request.tool_id,
        request.tool_id,
        "Local",
        "",
        [field(k, k, required=k != "text") for k in keys],
        "object",
        permission,
        False,
        False,
    )
    return _dispatch(request, spec, handler, lifecycle.Run(request, spec)).value


def _dispatch(request, spec, handler, attempt):
    id, inputs, source = request.tool_id, request.inputs, request.source
    start = time.monotonic()
    run_id, parent_run_id = attempt.id, permissions.active_run.get()
    context = lifecycle.current.set(attempt)
    token = permissions.active_run.set(run_id)
    failure_code = "unknown_tool"
    error = None
    completed = False
    result = None
    approval_id = None
    consumed = False
    pending_review = False
    uncertain = False
    final_state = "failed"
    try:
        attempt.enter()
        if spec is None:
            raise ValueError(f"Unknown tool: {id}")
        failure_code = "invalid_input"
        inputs = {} if inputs is None else inputs
        if not isinstance(inputs, dict) or set(inputs) - {
            f["key"] for f in spec.fields
        }:
            raise ValueError(
                "Unexpected tool arguments. Check the tool's input fields."
            )
        values = {}
        for f in spec.fields:
            value = inputs.get(f["key"], f["default"])
            if not isinstance(value, str) or len(value) > 1000000:
                raise ValueError(f"{f['label']} must be text under 1 MB.")
            if f["required"] and not value.strip():
                raise ValueError(f"Enter {f['label'].lower()}.")
            if f["choices"] and value not in f["choices"]:
                raise ValueError(f"Choose a supported {f['label'].lower()}.")
            values[f["key"]] = value
        failure_code = "permission_denied"
        if parent_run_id and source in permissions.DIRECT:
            raise PermissionError("Nested handlers cannot claim a direct user session.")
        caller = attempt.caller
        action = permissions.describe(spec, values, caller)
        try:
            receipt = permissions.authorize(
                action, values, run_id, parent_run_id, request.approval_id
            )
        except permissions.PendingApproval as pending:
            approval_id = pending.approval_id
            pending_review = pending.run_id == run_id
            raise
        except sqlite3.Error:
            failure_code = "authorization_unavailable"
            raise
        approval_id = request.approval_id
        consumed = approval_id is not None
        attempt.start(action)
        if consumed:
            permissions.check_dispatch(spec, values, action, receipt)
            attempt.check()
        elif (
            action.project_id or permissions.agent_claim.get() or request.plugin_id
        ) and permissions.describe(spec, dict(values), caller) != action:
            raise PermissionError("Project changed before dispatch.")
        failure_code = "handler_error"
        attempt.effect = consumed
        caller_token = permissions.active_caller.set(caller)
        try:
            result = handler(**values)
        finally:
            if observer:
                try:
                    observer(id, values, result, sys.exc_info()[1])
                except Exception:
                    logger.warning("Measurement omitted for %s", run_id)
            permissions.active_caller.reset(caller_token)
        # A late, confirmed external result is evidence. Do not describe
        # it as rolled back merely because a stop arrived concurrently.
        if not consumed:
            attempt.check()
        failure_code = "invalid_output"
        types = {"object": dict, "array": list, "text": str}
        if not isinstance(result, types[spec.output]):
            raise ValueError("Tool returned an unexpected result type.")
        json.dumps(result, allow_nan=False)
    except BaseException as exc:
        error = type(exc).__name__
        if isinstance(exc, TimeoutError) and time.monotonic() >= attempt.deadline:
            failure_code = "timeout"
            attempt.stopped = True
        if isinstance(exc, lifecycle.Cancelled):
            final_state = "cancelled"
            failure_code = "cancelled"
            attempt.stopped = True
        elif isinstance(exc, lifecycle.DeadlineExceeded):
            failure_code = "timeout"
            attempt.stopped = True
        elif not isinstance(exc, Exception):
            final_state = "interrupted"
            failure_code = "interrupted"
        if attempt.effect:
            uncertain = (
                final_state == "interrupted"
                or failure_code == "invalid_output"
                or id
                in {
                    "environment.install",
                    "docker.control",
                    "git.change",
                    "api.send",
                    "project.edit",
                    "files.brief",
                    "files.export",
                    "files.pcap",
                    "lab.http",
                    "shell.open",
                }
                or not getattr(exc, "confirmed_exit", False)
                and id
                in {
                    "dev.run",
                    "dev.package",
                    "dev.debug",
                    "dev.file",
                    "dev.save",
                    "dev.git",
                    "dev.sync",
                    "dev.comment",
                    "dev.write",
                    "dev.request",
                }
                or getattr(exc, "uncertain", False)
            )
        raise
    else:
        completed = True
        return ExecutionResult(run_id, parent_run_id, result, approval_id)
    finally:
        permissions.active_run.reset(token)
        lifecycle.current.reset(context)
        if not pending_review:
            try:
                attempt.finish(
                    "completed" if completed else final_state,
                    None if completed else failure_code,
                    spec.output if completed else None,
                    uncertain,
                )
            except sqlite3.Error:
                logger.warning("Could not finalize execution %s", run_id)
        if completed or error is not None:
            if consumed and final_state != "interrupted":
                try:
                    permissions.finish(
                        approval_id,
                        run_id,
                        "succeeded"
                        if completed
                        else "unknown"
                        if uncertain
                        else failure_code,
                    )
                except (sqlite3.Error, OSError):
                    logger.warning(
                        "Could not finalize approval for execution %s", run_id
                    )
            try:
                store.record(
                    id,
                    source,
                    completed,
                    (time.monotonic() - start) * 1000,
                    error or "",
                    run_id=run_id,
                    parent_run_id=parent_run_id,
                    error_code=failure_code if error else None,
                    approval_id=approval_id,
                )
            except sqlite3.Error:
                logger.warning("Could not record execution %s", run_id)
