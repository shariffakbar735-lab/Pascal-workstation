"""Shared types and bounded, non-shell plumbing for Infrastructure Workspace adapters."""

import json
import os
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from . import dev_files, documents, host, lifecycle, permissions
from . import dev_state as db


class Issue(ValueError):
    """A safe operator-facing error. Do not include raw provider responses."""


def require(condition, message):
    if not condition:
        raise Issue(message)


def match(value, pattern=r"[A-Za-z0-9][\w.-]{0,126}"):
    require(
        re.fullmatch(pattern, value, re.ASCII),
        "Check the resource identifier or option.",
    )
    return value


def digest(obj):
    return db.digest(
        json.dumps(obj, sort_keys=True, default=str, allow_nan=False).encode()
    )


def unique(entries):
    result = dict(entries)
    require(
        len(result) == len(entries), "Duplicate configuration keys are not allowed."
    )
    return result


def parse(text):
    try:
        return json.loads(text, object_pairs_hook=unique)
    except (ValueError, RecursionError):
        raise Issue("Invalid JSON or duplicate key.") from None


SENSITIVE = re.compile(
    r"(?i)(?:password|passwd|(?:^|\W)pwd|api[-_ ]?key|secret|token|cookie|authorization|"
    r"credential|connectionstring|access[-_ ]?key|private[-_ ]?key|sessionid|"
    r"x-amz-signature|client-key-data|stringData|ssh-rsa|ssh-ed25519|[a-z]+://[^ \n/]*@)"
)


def sensitive(s):
    return bool(documents.SENSITIVE.search(s) or SENSITIVE.search(s))


def logs(text):
    if re.search(r"(?i)-----[^\n]{0,100}PRIVATE KEY-----", text):
        return ["[private key block withheld]"]
    lines = []
    continuation = False
    for line in text.splitlines():
        if not line[:1].isspace():
            continuation = False
        if len(line) > 2048 or continuation or sensitive(line):
            lines.append("[redacted]")
            continuation = True
        else:
            lines.append(line)
    return lines[-200:]


def clean(obj):
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj[:500]]
    if isinstance(obj, dict):
        return {
            str(k): "[redacted]" if sensitive(str(k)) else clean(v)
            for k, v in list(obj.items())[:500]
            if not documents.SENSITIVE.search(str(k))
        }
    if isinstance(obj, str):
        return "[redacted]" if sensitive(obj) else obj
    if isinstance(obj, (float, int, bool)) or obj is None:
        return obj
    return str(obj)


def pick(row, keys):
    return {k: row[k] for k in keys.split() if k in row}


def executable(name):
    found = shutil.which(name)
    if (
        found
        and Path(found).is_absolute()
        and (os.name != "nt" or found.lower().endswith(".exe"))
    ):
        p = Path(found).resolve()
        if p.parent != Path.cwd() and not (
            db.scope()[1] and p.is_relative_to(db.path("."))
        ):
            return str(p)
    return None


@dataclass
class Bound:
    profile: dict
    action: str
    resource: str = ""
    option: str = ""
    file: str = ""
    caps: set = field(default_factory=set)
    identity: dict = field(default_factory=dict)
    data: dict = field(default_factory=dict, repr=False)

    @property
    def cfg(self):
        return self.profile["settings"]

    def source(self):
        p = db.path(self.file)
        blob = dev_files.raw(p)
        self.identity.update(source=db.relative(p), sha256=db.digest(blob))
        self.caps.add("file.read")
        return blob

    def cli(self, name):
        path = executable(name)
        require(path, f"{name} unavailable. Install it on the trusted system PATH.")
        st = Path(path).stat()
        self.identity.update(client=path, version=[st.st_size, st.st_mtime_ns])
        self.caps.add("application.execute")

    def command(self, *args, cwd=None, env=None):
        lifecycle.checkpoint()
        permissions.check_access(self.caps)
        allowed = {
            "PATH",
            "HOME",
            "USERPROFILE",
            "SYSTEMROOT",
            "WINDIR",
            "APPDATA",
            "LOCALAPPDATA",
            "TEMP",
            "TMP",
            "PROGRAMDATA",
            "PROGRAMFILES",
        }
        base = {k: v for k, v in os.environ.items() if k.upper() in allowed}
        try:
            result = host.command(
                [self.identity["client"], *args],
                cwd,
                2097152,
                env={**base, **(env or {})},
                timeout=600
                if self.action
                in {"Build image", "Pull image", "Compose up", "Compose rebuild"}
                else 30,
            )
        except ValueError as exc:
            message = str(exc).lower()
            for token, detail in [
                ("forbidden", "permission denied"),
                ("unauthorized", "authentication required"),
                ("permission denied", "permission denied"),
                ("not found", "resource unavailable"),
                ("connect", "endpoint unreachable"),
                ("conflict", "resource conflict"),
            ]:
                if token in message:
                    raise Issue(
                        "Provider refused the request — " + detail + "."
                    ) from None
            raise Issue(
                "Provider rejected the operation. Check access, resource state and client version."
            ) from None
        require(
            not result.endswith("[Output truncated]"),
            "Output exceeded 2 MiB. Narrow the request.",
        )
        return result
