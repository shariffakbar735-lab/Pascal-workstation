"""Local execution policy and single-use approvals. Only trusted adapters select a caller."""

import base64
import ctypes
import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import time
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit
from uuid import uuid4

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import store

POLICY_VERSION = "local-1"
LIFETIME = 300
DIRECT = {"CLI", "GUI", "Terminal"}
RESTRICTED = {"Workflow", "Script", "Schedule", "AI", "Plugin"}
OPEN = {"pending", "approved"}
KEY_NAME = ".approval-key"
active_run = ContextVar("pascal_active_run", default=None)
active_caller = ContextVar("pascal_active_caller", default=None)
worker_claim = ContextVar("worker_assignment", default=None)
agent_claim = ContextVar("pascal_agent_claim", default=None)
project_agent = ContextVar("pascal_project_agent", default=None)
TRANSFORM_GROUPS = {
    "Programming",
    "Encoding",
    "Cryptography",
    "IP Utilities",
    "Web Security",
    "Network Security",
}
# Only implemented capabilities are grantable. Remote dispatch adds a reviewed
# machine-specific operation. No general remote shell grant exists.
LOCAL_CAPABILITIES = frozenset(
    {
        "read",
        "network.access",
        "network.modify",
        "file.read",
        "directory.read",
        "file.create",
        "file.modify",
        "application.execute",
        "package.install",
        "system.configure",
        "system.modify",
        "container.manage",
        "process.read",
        "history.delete",
        "plan.execute",
        "document.replace",
    }
)
AUTOMATION_CAPABILITIES = frozenset({"read", "network.access", "application.execute"})


def local_identity():
    """Use the OS account rather than environment-supplied user names."""
    if os.name != "nt":
        return f"uid:{os.getuid()}"
    name = ctypes.create_unicode_buffer(512)
    size = ctypes.c_ulong(len(name))
    if not ctypes.windll.secur32.GetUserNameExW(2, name, ctypes.byref(size)):
        raise PermissionError("Cannot identify the signed-in Windows account.")
    return name.value


@dataclass(frozen=True)
class Caller:
    kind: str
    identity: str

    @classmethod
    def local(cls, kind, session=""):
        account = local_identity()
        return cls(kind, account + ("/" + session if session else ""))


@dataclass(frozen=True)
class Action:
    tool_id: str
    version: str
    caller: Caller
    target: str
    capabilities: tuple[str, ...]
    level: str
    project_id: str = ""
    project_revision: int = 0


class PendingApproval(PermissionError):
    def __init__(self, record):
        self.approval_id = record["approval_id"]
        self.run_id = record["run_id"]
        super().__init__(
            f"Approval pending ({self.approval_id}). Review in Settings → Permissions "
            f"or run 'pascal approvals review {self.approval_id}'. "
            f"After approval repeat the same command with --approval-id {self.approval_id}."
        )

    def response(self):
        return {
            "code": "approval_required",
            "approval_id": self.approval_id,
            "run_id": self.run_id,
            "error": str(self),
        }


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def _protected_path(path):
    directory = store.data_dir().resolve()
    if path.resolve().is_relative_to(directory / "snapshots"):
        raise PermissionError("This operation targets protected PASCAL backups.")
    for name in (
        KEY_NAME,
        "snapshot.key",
        "workstation.sqlite3",
        "workstation.sqlite3-wal",
        "workstation.sqlite3-shm",
    ):
        internal = directory / name
        if path == internal:
            raise PermissionError("This operation targets protected PASCAL state.")
        # SQLite removes WAL/SHM files on last close. A preliminary exists()
        # check races that close while another window polls the run monitor.
        try:
            protected = internal.stat()
        except FileNotFoundError:
            continue
        try:
            target = path.stat()
        except FileNotFoundError:
            continue
        if os.path.samestat(target, protected):
            raise PermissionError("This operation targets protected PASCAL state.")


def _docker_scope():
    # Docker's effective target can be changed outside the application.
    config = (
        Path(os.environ.get("DOCKER_CONFIG", Path.home() / ".docker")) / "config.json"
    )
    context = os.environ.get("DOCKER_CONTEXT")
    endpoint = os.environ.get("DOCKER_HOST")
    if not context and not endpoint and config.is_file():
        context = json.loads(config.read_text(encoding="utf-8")).get("currentContext")
    if context:
        return "context " + context
    if endpoint:
        return "endpoint " + hashlib.sha256(endpoint.encode()).hexdigest()
    return "default context"


def check_delegation(spec, kind):
    if not (
        spec.automated or (kind in {"AI", "Schedule"} and spec.id == "workflow.run")
    ):
        raise PermissionError("This operation requires a direct user session.")
    if kind == "Plugin" and spec.group not in TRANSFORM_GROUPS:
        raise PermissionError("Extension steps must be local data transformations.")


def _resource_identity(values):
    """Include filesystem object identity so a replacement at the same pathname
    or a new parent directory requires another review.
    """
    identity = {}
    for field in ("path", "repo", "destination"):
        if field not in values:
            continue
        path = Path(values[field])
        try:
            stat = path.stat()
        except FileNotFoundError:
            identity[field] = None
        else:
            identity[field] = (stat.st_dev, stat.st_ino)
        try:
            parent = path.parent.stat()
        except FileNotFoundError:
            identity[field + "-parent"] = None
        else:
            identity[field + "-parent"] = (parent.st_dev, parent.st_ino)
    return identity


def security_namespace():
    import hashlib
    import socket

    return "security/" + hashlib.sha256(socket.gethostname().encode()).hexdigest()


def knowledge_access(c, *, agent=None):
    """Materialize the allowed IDs before reading any indexed text or vector."""
    from . import projects

    pid = store.scope.get()
    owner = local_identity()
    store.check_scope(c)
    claim = agent_claim.get()
    if claim:
        if agent and claim.aid != agent:
            raise PermissionError("Cannot change the calling agent.")
        claim.check(c, "knowledge.search")
        agent = claim.aid
    elif agent is not None:
        raise PermissionError("Missing trusted agent context.")
    if (
        agent
        and pid
        and "knowledge.search"
        not in projects.get(pid, c=c)["profile"]["agents"].get(agent, [])
    ):
        raise PermissionError("No knowledge permission for this agent.")
    collections = {}
    for row in c.execute(
        """SELECT * FROM kb_collections k WHERE owner=? AND (pid=? OR
        (pid='' AND ?!='' AND EXISTS (SELECT 1 FROM kb_access a WHERE a.collection=k.id AND a.kind='project' AND a.subject=?)))""",
        (owner, pid, pid, pid),
    ):
        if (
            agent
            and not c.execute(
                "SELECT 1 FROM kb_access WHERE collection=? AND kind='agent' AND subject=?",
                (row["id"], agent),
            ).fetchone()
        ):
            continue
        collections[row["id"]] = dict(row)
    memories = set()
    for r in c.execute(
        """SELECT id,pid,agent,access FROM kb_memory WHERE owner=? AND (pid=? OR pid='')
      AND status='active' AND (expires IS NULL OR expires>?)""",
        (owner, pid, time.time()),
    ):
        access = json.loads(r["access"])
        if r["pid"] != pid and (r["agent"] or pid not in access["projects"]):
            continue
        if agent and (
            r["agent"] != agent if r["agent"] else agent not in access["agents"]
        ):
            continue
        memories.add(r["id"])
    return collections, memories


def describe(spec, values, caller):
    """Normalize the private argument snapshot that will actually reach the handler."""
    tool = spec.id
    claim = agent_claim.get()
    if (
        claim is not None
        or caller.kind == "Agent"
        or tool
        in {
            "studio.approve",
            "agent.task",
            "agent.model",
            "project.edit",
            "project.source",
        }
    ):
        if (
            not claim
            or caller.kind != "Agent"
            or caller.identity != Caller.local("Agent", claim.session).identity
        ):
            raise PermissionError(
                "Agent operations require a trusted coordinator assignment."
            )
        with store.db() as c:
            claim.check(c, tool)
    if caller.kind == "Worker" or worker_claim.get():
        from . import worker

        worker.policy(caller, tool, values)
    if (
        caller.kind not in DIRECT | RESTRICTED | {"Agent", "Worker"}
        or not caller.identity
    ):
        raise PermissionError("Unknown caller. No execution profile is available.")
    parent = active_caller.get()
    if parent and parent.kind in RESTRICTED and parent.kind != caller.kind:
        if not (parent.kind == "AI" and caller.kind == "Workflow"):
            raise PermissionError("A delegated tool cannot switch execution profiles.")
    schedule_sync = caller.kind == "Schedule" and tool == "knowledge.sync"
    if caller.kind in RESTRICTED and not schedule_sync:
        check_delegation(spec, caller.kind)
    if spec.permission not in {"local", "modify", "review"}:
        raise PermissionError("Unsupported permission level.")
    pid = store.scope.get()
    if not pid and tool.startswith("project."):
        raise PermissionError("Open a project first.")
    project = None
    if pid:
        from . import projects

        project = projects.get(pid)
        projects.root(project)
        if tool in projects.GLOBAL_ONLY or tool.startswith(("docker.", "kube.")):
            raise PermissionError(
                "This machine-wide operation is available in Global mode only."
            )
        agent = project_agent.get() or ("operator" if caller.kind == "AI" else None)
        if agent and tool not in project["profile"]["agents"].get(agent, []):
            raise PermissionError(
                "This tool has no explicit grant for the project agent."
            )

    if tool.startswith(("ext.", "plugins.")):
        from . import extensions

        return extensions.authorize(spec, values, caller, project)
    capabilities = {"read"}
    if spec.network:
        capabilities.add("network.access")
    target = "local workstation"
    if tool.startswith(("files.", "sqlite.", "git.", "project.")):
        for field in ("path", "repo", "destination"):
            if field in values:
                if project:
                    if field == "repo" and values[field] == ".":
                        values[field] = project["profile"]["repository"]
                    path = projects.resolve(values[field], project)
                    if field == "repo":
                        projects.git_boundary(path, project, values)
                    if tool.startswith("sqlite."):
                        for suffix in ("-journal", "-shm", "-wal"):
                            projects.resolve(str(path) + suffix, project)
                else:
                    path = Path(values[field]).expanduser()
                if field == "destination" and path.is_symlink():
                    raise PermissionError(
                        "Choose an unused destination without a symbolic link."
                    )
                path = path.resolve()
                _protected_path(path)
                values[field] = str(path)
        target = values.get("destination") or values.get("repo") or values["path"]
        capabilities.add("directory.read" if tool == "files.list" else "file.read")
    if tool == "files.copy":
        capabilities.add("file.create")
    elif tool == "project.edit":
        capabilities.add("file.modify")
    elif tool == "studio.approve":
        target = values["message"]
    elif tool == "studio.durable":
        target = (
            "Trusted local Durable service on port "
            + values["port"]
            + " / "
            + values["action"]
        )
    elif tool == "studio.generate":
        target = values["kind"] + " / " + values["model"] + " / " + values["endpoint"]
    elif tool == "agent.model":
        target = values["endpoint"] + " / " + values["model"]
    elif tool == "files.brief":
        from . import security_reports

        security_reports.validate(values)
        if (
            Path(target).exists()
            or Path(target).suffix.lower() != "." + values["format"].lower()
        ):
            raise ValueError(
                "Choose a new filename with the selected report extension."
            )
        capabilities.add("file.create")
    elif tool in {"files.export", "files.pcap"}:
        capabilities.add("file.modify" if Path(target).exists() else "file.create")
    elif tool == "environment.guide":
        capabilities.update(("network.access", "application.execute"))
        target = values["url"]
    elif tool in {"sqlite.write", "git.change"}:
        capabilities.add("file.modify")
    elif tool == "environment.install":
        capabilities.update(
            ("application.execute", "package.install", "system.configure")
        )
        target = "winget / " + values["binary"]
    elif tool == "docker.control":
        capabilities.update(("application.execute", "container.manage"))
        target = _docker_scope() + " / " + values["container"]
    elif tool == "api.send":
        url = urlsplit(values["url"])
        if (
            url.scheme not in {"http", "https"}
            or not url.hostname
            or url.username is not None
        ):
            raise ValueError("Enter an HTTP or HTTPS URL without embedded credentials.")
        target = f"{url.scheme}://{url.netloc}"
        if values["method"] not in {"GET", "HEAD"}:
            capabilities.add("network.modify")
    elif tool == "localapi.health":
        target = "127.0.0.1:" + values["port"] + values["path"]
    elif "host" in values:
        target = values["host"]
    elif tool == "kube.resources":
        target = "/".join(
            (
                values["context"] or "current context",
                values["namespace"],
                values["resource"],
            )
        )
    elif tool == "system.processes":
        capabilities.add("process.read")
    elif tool == "shell.open":
        capabilities.add("application.execute")
        target = "Interactive native shell"
    elif tool == "history.clear":
        capabilities.add("history.delete")
        target = "Local execution history"
    elif tool == "ai.plan":
        capabilities.add("plan.execute")
        target = "Reviewed local tool sequence"
    elif tool in {"workflow.import", "script.import"}:
        capabilities.add("document.replace")
        target = values["name"]
    if tool.startswith(("git.", "docker.", "kube.")) or tool in {
        "network.routes",
        "environment.detect",
    }:
        capabilities.add("application.execute")
    if tool.startswith(("ops.", "experiment.")):
        from . import operations

        target, extra = operations.policy(tool, values, caller, project)
        capabilities.update(extra)
    if tool.startswith("infra."):
        from . import infrastructure

        target, extra = infrastructure.policy(tool, values, caller)
        capabilities.update(extra)
    if tool.startswith("dev."):
        from . import development

        target, extra = development.policy(tool, values, caller, project)
        capabilities.update(extra)
    if tool.startswith("security."):
        from . import security

        target, extra = security.policy(tool, values, caller)
        capabilities.update(extra)
    if tool.startswith("lab."):
        from . import lab

        target, extra = lab.policy(tool, values, caller)
        capabilities.update(extra)
    knowledge_review = False
    if tool == "remote.run":
        from . import remote

        target = remote.policy(values)
    if tool.startswith("knowledge."):
        from . import knowledge

        target, extra, knowledge_review = knowledge.policy(tool, values, caller)
        capabilities.update(extra)
    requires_review = (
        knowledge_review
        or spec.permission in {"modify", "review"}
        or "network.modify" in capabilities
    )
    if (
        project
        and project["profile"]["review_reads"]
        and capabilities.intersection({"directory.read", "file.read", "network.access"})
    ):
        requires_review = True
    if claim and (
        spec.network
        or tool.startswith(("security.", "dev.", "infra."))
        or (
            claim.tool == "studio.node"
            and tool in {"files.list", "files.hash", "git.status", "git.inspect"}
        )
        or tool in {"project.source", "files.inspect"}
    ):
        requires_review = True
    if requires_review and caller.kind not in DIRECT and not claim:
        raise PermissionError(
            "Delegated operations cannot request a privileged action."
        )
    if caller.kind == "Plugin" and capabilities != {"read"}:
        raise PermissionError("Extensions are limited to local data transformations.")
    if spec.permission == "modify" or "network.modify" in capabilities:
        capabilities.add("system.modify")
    allowed = (
        LOCAL_CAPABILITIES
        if caller.kind in DIRECT or claim or schedule_sync or worker_claim.get()
        else AUTOMATION_CAPABILITIES
    )
    if not capabilities <= allowed:
        raise PermissionError("The caller profile lacks a required capability.")
    return Action(
        tool,
        spec.version,
        caller,
        target,
        tuple(sorted(capabilities)),
        "review" if requires_review else "allow",
        pid,
        project["revision"] if project else 0,
    )


def _policy(c, pid=None):
    settings = store.profile(c)
    revision = c.execute(
        "SELECT revision FROM authorization_state WHERE singleton=1"
    ).fetchone()
    if not revision or not isinstance(revision[0], int) or revision[0] < 1:
        raise PermissionError("The permission policy is unavailable.")
    if not isinstance(settings, dict):
        raise PermissionError("Invalid permission policy.")
    enabled = tuple(settings.get(k, True) for k in ("network", "modifications"))
    if any(type(v) is not bool for v in enabled):
        raise PermissionError("Invalid permission policy.")
    network, modifications = enabled
    pid = store.scope.get() if pid is None else pid
    suffix = ""
    if pid:
        from . import projects

        project = projects.get(pid, c=c)
        cfg = project["profile"]
        network = network and cfg["network"] is True
        modifications = modifications and cfg["modifications"] is True
        suffix = f":{pid}:{project['revision']}"
    return (
        f"{POLICY_VERSION}:{revision[0]}:{int(network)}:{int(modifications)}" + suffix,
        network,
        modifications,
    )


def _check_policy(policy, capabilities):
    _, network, modifications = policy
    if not set(capabilities) <= LOCAL_CAPABILITIES:
        raise PermissionError("The operation requires unavailable capabilities.")
    if "network.access" in capabilities and not network:
        raise PermissionError("Network tools are disabled in Settings.")
    if "system.modify" in capabilities and not modifications:
        raise PermissionError("System modifications are disabled in Permissions.")


def check_access(capabilities):
    """Recheck live policy for allowed actions and ongoing local sessions."""
    with store.db() as c:
        _check_policy(_policy(c), capabilities)


def _key(c, *, create=False):
    # Key creation runs inside the same write lock as first issuance. Never replace
    # a missing key for an existing ledger, even after a failed upgrade or restore.
    path = store.data_dir() / KEY_NAME
    if path.is_symlink():
        raise PermissionError("Invalid approval key path.")
    if (
        create
        and not path.exists()
        and not c.execute("SELECT 1 FROM approvals LIMIT 1").fetchone()
        and not c.execute("SELECT 1 FROM objectives LIMIT 1").fetchone()
    ):
        with os.fdopen(
            os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb"
        ) as f:
            f.write(secrets.token_bytes(32))
            f.flush()
            os.fsync(f.fileno())
    if not path.is_file() or (os.name != "nt" and path.stat().st_mode & 0o077):
        raise PermissionError(
            "The private approval key is unavailable or has unsafe permissions."
        )
    raw = path.read_bytes()
    if len(raw) != 32:
        raise PermissionError("Invalid approval key.")
    return raw


def _mac(key, purpose, value):
    return hmac.new(
        key, purpose + b"\0" + _canonical(value), hashlib.sha256
    ).hexdigest()


def _preview(key, approval_id, values):
    # Preserve enough to review a pending request after a restart. Request
    # credentials are bound by the fingerprint but omitted from the preview.
    safe = dict(values)
    if "url" in safe and "limit" in safe:
        url = urlsplit(safe["url"])
        safe["url"] = url.scheme + "://" + url.netloc
        if safe.get("body"):
            safe["body"] = "[redacted]"
    if "url" in safe:
        safe["url"] = safe["url"].split("?", 1)[0].split("#", 1)[0]
    for field in ("token", "password", "key", "headers", "query"):
        if safe.get(field):
            safe[field] = "[redacted]"
    nonce = secrets.token_bytes(12)
    cipher = AESGCM(hmac.digest(key, b"preview", "sha256"))
    sealed = cipher.encrypt(nonce, _canonical(safe), approval_id.encode())
    return base64.b64encode(nonce + sealed).decode()


def _signature(key, row):
    # Empty Global scope keeps the original schema 2/3 signed representation.
    return _mac(
        key,
        b"record",
        {
            k: v
            for k, v in row.items()
            if k != "signature" and not (k == "project_id" and v == "")
        },
    )


def _write(c, key, row, *, new=False):
    previous = row.get("signature")
    row["signature"] = _signature(key, row)
    if new:
        columns = ",".join(row)
        params = ",".join(":" + k for k in row)
        result = c.execute(f"INSERT INTO approvals({columns}) VALUES({params})", row)
    else:
        result = c.execute(
            """UPDATE approvals SET status=:status, decided_by=:decided_by,
            decided_at=:decided_at, approved_by=:approved_by, consumed_at=:consumed_at,
            execution_run_id=:execution_run_id, outcome=:outcome, finished_at=:finished_at,
            preview=:preview, signature=:signature
            WHERE approval_id=:approval_id AND signature=:previous_signature""",
            {**row, "previous_signature": previous},
        )
    if result.rowcount != 1:
        raise sqlite3.IntegrityError("Approval could not be persisted.")
    from . import lifecycle

    lifecycle.approval_changed(c, row)


def _load(c, key, approval_id):
    if not isinstance(approval_id, str) or len(approval_id) != 32:
        raise PermissionError("Invalid approval ID.")
    record = c.execute(
        "SELECT * FROM approvals WHERE approval_id=?", (approval_id,)
    ).fetchone()
    if record is None:
        raise PermissionError("Unknown approval ID.")
    row = dict(record)
    try:
        valid = hmac.compare_digest(_signature(key, row), row["signature"])
    except (TypeError, ValueError, OverflowError):
        valid = False
    if not valid:
        raise PermissionError("Approval integrity check failed.")
    if row["status"] in OPEN and (
        not row["preview"]
        or row["execution_run_id"] is not None
        or row["consumed_at"] is not None
        or row["finished_at"] is not None
        or row["expires_at"] - row["created_at"] > LIFETIME + 0.001
        or (
            row["status"] == "approved"
            and (
                not row["decided_at"]
                or row["approved_by"] != row["caller_id"].partition("/")[0]
                or row["decided_by"] != row["approved_by"]
            )
        )
    ):
        raise PermissionError("Approval record is incomplete or invalid.")
    receipt = c.execute(
        "SELECT run_id,consumed_at FROM approval_receipts WHERE approval_id=?",
        (approval_id,),
    ).fetchone()
    if row["status"] == "consumed":
        if not receipt or tuple(receipt) != (
            row["execution_run_id"],
            row["consumed_at"],
        ):
            raise PermissionError("Missing or inconsistent consumption receipt.")
    elif receipt:
        raise PermissionError("Approval has already been consumed.")
    return row


def _refresh(c, key, row, policy, now):
    if row["status"] not in OPEN:
        return
    if now >= row["expires_at"] or now < row["created_at"]:
        row.update(status="expired", outcome="Review window expired")
    elif policy[0] != row["policy_version"]:
        row.update(status="cancelled", outcome="Permission policy changed")
    else:
        return
    row.update(preview=None, finished_at=now)
    _write(c, key, row)


def _fingerprint(key, action, values):
    resources = (
        _resource_identity(values)
        if {"file.read", "directory.read"}.intersection(action.capabilities)
        else {}
    )
    return _mac(key, b"arguments", [values, resources])


def close_review(c, approval_id, *, refresh_only=False):
    """Refresh or cancel an open review under the lifecycle write lock."""
    key = _key(c)
    row = _load(c, key, approval_id)
    if row["status"] not in OPEN:
        return False
    now = time.time()
    _refresh(c, key, row, _policy(c, row["project_id"]), now)
    if not refresh_only and row["status"] in OPEN:
        row.update(
            status="cancelled",
            decided_at=now,
            decided_by=local_identity(),
            preview=None,
            finished_at=now,
            outcome="cancelled",
        )
        _write(c, key, row)
    return True


def authorize(action, values, run_id, parent_run_id, approval_id=None):
    """Commit the single-use decision before returning control to a handler."""
    if action.project_id != store.scope.get():
        raise PermissionError("Execution project changed.")
    if action.level == "allow":
        if approval_id is not None:
            raise PermissionError(
                "An approval cannot be transferred to this operation."
            )
        check_access(action.capabilities)
        return
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        policy = _policy(c)
        _check_policy(policy, action.capabilities)
        key = _key(c, create=approval_id is None)
        binding = dict(
            project_id=action.project_id,
            tool_id=action.tool_id,
            tool_version=action.version,
            caller_id=action.caller.identity,
            caller_type=action.caller.kind,
            target=action.target,
            capabilities=_canonical(action.capabilities).decode(),
            fingerprint=_fingerprint(key, action, values),
            parent_run_id=parent_run_id,
        )
        if approval_id is None:
            now = time.time()
            identifier = uuid4().hex
            row = dict(
                **binding,
                approval_id=identifier,
                run_id=run_id,
                execution_run_id=None,
                policy_version=policy[0],
                created_at=now,
                expires_at=now + LIFETIME,
                status="pending",
                decided_by=None,
                decided_at=None,
                approved_by=None,
                consumed_at=None,
                outcome=None,
                finished_at=None,
                preview=_preview(key, identifier, values),
            )
            _write(c, key, row, new=True)
        else:
            row = _load(c, key, approval_id)
            if row["status"] not in OPEN:
                raise PermissionError(
                    f"Approval is {row['status']}. Request a new review."
                )
            if any(row[k] != v for k, v in binding.items()):
                raise PermissionError(
                    "Approval does not match the caller, operation, target or arguments."
                )
            now = time.time()
            _refresh(c, key, row, policy, now)
            if (
                row["status"] == "approved"
                and row["approved_by"]
                and row["consumed_at"] is None
            ):
                row.update(
                    status="consumed",
                    consumed_at=now,
                    execution_run_id=run_id,
                    preview=None,
                    outcome="unknown",
                )
                receipt = c.execute(
                    "INSERT INTO approval_receipts VALUES(?,?,?)",
                    (approval_id, run_id, now),
                )
                if receipt.rowcount != 1:
                    raise sqlite3.IntegrityError(
                        "Approval receipt could not be persisted."
                    )
                _write(c, key, row)
                from . import lifecycle

                # Deliberately exclude volatile object IDs and session IDs. A
                # partially applied action can change its own target identity.
                effect = _mac(key, b"effect", [action.tool_id, action.target, values])
                lifecycle.consume(c, run_id, approval_id, effect)
                return row["policy_version"], row["fingerprint"], row["expires_at"]
    # Raise only after commit so pending and expiry transitions survive.
    if row["status"] == "pending":
        raise PendingApproval(row)
    raise PermissionError(
        f"Approval is {row['status']}. {row['outcome'] or 'Request a new review.'}"
    )


def check_dispatch(spec, values, action, receipt):
    """Catch policy or target changes during the commit, without holding a
    database transaction over an external operation. Never undo consumption.
    """
    version, fingerprint, expiry = receipt
    current = describe(spec, dict(values), action.caller)
    with store.db() as c:
        key = _key(c)
        if current != action or _fingerprint(key, current, values) != fingerprint:
            raise PermissionError("The target changed while authorizing the operation.")
        if _policy(c)[0] != version or time.time() >= expiry:
            raise PermissionError(
                "The policy changed or the approval expired before dispatch."
            )


def finish(approval_id, run_id, outcome):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        key = _key(c)
        row = _load(c, key, approval_id)
        if (
            row["status"] != "consumed"
            or row["execution_run_id"] != run_id
            or row["finished_at"] is not None
        ):
            raise PermissionError("Execution does not match the consumed approval.")
        row.update(outcome=outcome, finished_at=time.time())
        _write(c, key, row)


def _public(row):
    result = {k: v for k, v in row.items() if k not in {"signature", "preview"}}
    result["capabilities"] = json.loads(result["capabilities"])
    return result


class Reviewer:
    """Owned by an authenticated desktop session or an interactive local CLI.

    Never construct a reviewer from a tool request, model output or JSON caller data.
    """

    def __init__(self, channel):
        if channel not in {"GUI", "CLI"}:
            raise PermissionError("Review requires a direct local user.")
        self.identity = local_identity()
        self.channel = channel
        self._secret = secrets.token_bytes(32)

    def _check(self, row):
        if (
            active_run.get() is not None
            or self.identity != local_identity()
            or row["caller_id"].partition("/")[0] != self.identity
            or row["project_id"] != store.scope.get()
        ):
            raise PermissionError(
                "Only the requesting local account can review this action."
            )

    def inspect(self, approval_id):
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            key = _key(c)
            row = _load(c, key, approval_id)
            self._check(row)
            _refresh(c, key, row, _policy(c), time.time())
            view = _public(row)
            if row["caller_type"] == "Agent":
                from .orchestration import approval_info

                view["assignment"] = approval_info(c, row["run_id"])
            if row["status"] in OPEN:
                view["review_token"] = _mac(self._secret, b"review", row["signature"])
                data = base64.b64decode(row["preview"], validate=True)
                cipher = AESGCM(hmac.digest(key, b"preview", "sha256"))
                view["arguments"] = json.loads(
                    cipher.decrypt(data[:12], data[12:], approval_id.encode())
                )
                if row["tool_id"] == "project.edit":
                    import difflib

                    from .agent_runtime import _source

                    args = view["arguments"]
                    try:
                        original = _source(args["path"])
                        if original["sha256"] != args["original_sha256"]:
                            raise ValueError()
                        view["diff"] = "".join(
                            difflib.unified_diff(
                                original["text"].splitlines(keepends=True),
                                args["replacement"].splitlines(keepends=True),
                                fromfile=args["path"],
                                tofile="Proposed replacement",
                            )
                        )
                    except (OSError, ValueError, PermissionError):
                        view["diff"] = (
                            "Source unavailable or changed. Reject and re-plan."
                        )
            return view

    def decide(self, approval_id, decision, review_token):
        if decision not in {"approved", "rejected", "cancelled"}:
            raise ValueError("Choose approve, reject or cancel.")
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            key = _key(c)
            row = _load(c, key, approval_id)
            self._check(row)
            expected = _mac(self._secret, b"review", row["signature"])
            if (
                not isinstance(review_token, str)
                or not review_token.isascii()
                or not hmac.compare_digest(expected, review_token)
            ):
                raise PermissionError(
                    "Invalid or stale review. Inspect the request again."
                )
            now = time.time()
            policy = _policy(c)
            _refresh(c, key, row, policy, now)
            if row["status"] == "pending" or (
                row["status"] == "approved" and decision == "cancelled"
            ):
                if decision == "approved":
                    _check_policy(policy, json.loads(row["capabilities"]))
                    row["approved_by"] = self.identity
                else:
                    row.update(preview=None, finished_at=now, outcome=decision)
                row.update(status=decision, decided_at=now, decided_by=self.identity)
                _write(c, key, row)
                return _public(row)
        raise PermissionError(f"Approval is {row['status']}. Request a new review.")

    def history(self):
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            ids = c.execute(
                """SELECT approval_id FROM approvals WHERE project_id=?
                ORDER BY status IN ('pending','approved') DESC,created_at DESC LIMIT 200""",
                (store.scope.get(),),
            ).fetchall()
            if not ids:
                return []
            key = _key(c)
            policy = _policy(c)
            rows = []
            for item in ids:
                row = _load(c, key, item[0])
                self._check(row)
                _refresh(c, key, row, policy, time.time())
                rows.append(_public(row))
            return rows
