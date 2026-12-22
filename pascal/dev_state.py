"""Project-scoped configuration and reduced development evidence."""

import hashlib
import json
import re
import socket
import time
from pathlib import Path

from . import agents, documents, lifecycle, permissions, projects, store


def project():
    return projects.get(store.scope.get())


def scope():
    return permissions.local_identity(), store.scope.get(), socket.gethostname()


def path(value, *, allow_meta=False, database=False):
    if (
        not store.scope.get()
        or not str(value).strip()
        or str(value).startswith(("\\\\", "//"))
    ):
        raise PermissionError("Open the project and choose a local path.")
    p = project()
    root = projects.root(p)
    item = projects.resolve(value, p)
    parts = item.relative_to(root).parts
    if database:
        if item.suffix.lower() not in {".sqlite", ".sqlite3", ".db"}:
            raise ValueError("Use a project .sqlite, .sqlite3 or .db file.")
        parts = (*parts[:-1], item.stem)
    if (
        item.is_relative_to(store.data_dir().resolve())
        or any(
            x.lower() in {".git", ".ssh", ".aws", ".gnupg", ".pascal"} for x in parts
        )
        or not allow_meta
        and any(
            documents.PRIVATE.search(x)
            and x.lower()
            not in {
                ".venv",
                ".github",
                ".vscode",
                ".editorconfig",
                ".gitignore",
                ".gitlab-ci.yml",
                ".prettierrc",
                ".eslintrc",
            }
            for x in parts
        )
    ):
        raise PermissionError(
            "Protected credentials, hidden state and Git internals cannot be opened here."
        )
    permissions._protected_path(item)
    with store.db() as c:
        for r in c.execute("SELECT root FROM projects WHERE id<>?", (p["id"],)):
            other = Path(r[0])
            if other.is_relative_to(root) and item.is_relative_to(other):
                raise PermissionError("Open the nested project to use this path.")
    return item


def relative(p):
    return p.relative_to(projects.root(project())).as_posix()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def safe(text):
    text = str(text)
    if documents.SENSITIVE.search(text) or re.search(
        r"(?i)(?:^|[\s-])(?:password|token|secret|api[-_]?key|authorization|credential)(?:\s|=|:)",
        text,
    ):
        raise ValueError(
            "Remove credential material. Use a project vault reference instead."
        )
    return text


def redact(text):
    # Stop private-key blocks even if output is cut before the end marker.
    text = re.sub(
        r"-----BEGIN [^-\n]*PRIVATE KEY-----.*?(?:-----END [^-\n]*PRIVATE KEY-----|\Z)",
        "[private key removed]",
        text,
        flags=re.S,
    )
    return "\n".join(
        "[redacted]"
        if len(s) > 16384
        or documents.SENSITIVE.search(s)
        or re.search(
            r"(?i)\b(password|token|secret|credential|apikey|api_key|authorization)\b",
            s,
        )
        else s
        for s in text.splitlines()
    )


def envelope(*keys):
    return json.dumps(["dev", *scope(), *keys])


def profiles(c=None):
    if c is None:
        with store.db() as db:
            return profiles(db)
    store.check_scope(c)
    data = {}
    for r in c.execute(
        "SELECT * FROM dev_profiles WHERE owner=? AND project=? AND machine=?", scope()
    ):
        kind, name, rev = r["kind"], r["name"], r["revision"]
        data.setdefault(kind, {})[name] = dict(
            revision=rev, value=agents.unseal(c, envelope(kind, name, rev), r["sealed"])
        )
    return data


def get(kind, name, default=None):
    return profiles().get(kind, {}).get(name, {}).get("value", default)


def settings(kind, name, value, revision):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        old = profiles(c).get(kind, {}).get(name, {})
        if str(old.get("revision", 0)) != revision:
            raise PermissionError("Profile changed. Refresh before saving.")
        rid = permissions.active_run.get()
        lifecycle._stop(lifecycle._get(c, rid))
        rev = int(revision) + 1
        if value is None:
            c.execute(
                "DELETE FROM dev_profiles WHERE owner=? AND project=? AND machine=? AND kind=? AND name=?",
                (*scope(), kind, name),
            )
        else:
            if (
                not old
                and c.execute(
                    "SELECT count(*) FROM dev_profiles WHERE owner=? AND project=? AND machine=?",
                    scope(),
                ).fetchone()[0]
                >= 128
            ):
                raise ValueError("Remove unused profiles first.")
            c.execute(
                "INSERT OR REPLACE INTO dev_profiles VALUES(?,?,?,?,?,?,?)",
                (
                    *scope(),
                    kind,
                    name,
                    rev,
                    agents.seal(c, envelope(kind, name, rev), value),
                ),
            )
        lifecycle._event(c, rid, "profile", kind)
    return dict(name=name, kind=kind, revision=rev, removed=value is None)


def record(op, value):
    rid = permissions.active_run.get()
    row = dict(
        run=rid,
        operation=op,
        time=time.time(),
        project=store.scope.get(),
        machine=scope()[2],
        **value,
    )
    if not store.prefs().get("history", True):
        return row
    if len(permissions._canonical(row)) > 524288:
        raise ValueError("Development report exceeds the limit.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        c.execute(
            "INSERT INTO dev_reports VALUES(?,?,?,?,?,?,?)",
            (rid, *scope(), row["time"], op, agents.seal(c, envelope(rid), row)),
        )
        c.execute(
            "DELETE FROM dev_reports WHERE run IN (SELECT run FROM dev_reports WHERE owner=? AND project=? AND machine=? ORDER BY stamp DESC LIMIT -1 OFFSET 250)",
            scope(),
        )
    return row


def reports(run=""):
    with store.db() as c:
        store.check_scope(c)
        sql = "SELECT run,sealed FROM dev_reports WHERE owner=? AND project=? AND machine=? "
        params = scope()
        if run:
            sql += "AND run=? "
            params += (run,)
        rows = c.execute(sql + "ORDER BY stamp DESC LIMIT 250", params)
        for r in rows:
            yield agents.unseal(c, envelope(r[0]), r[1])


def report(run):
    if not run or (value := next(reports(run), None)) is None:
        raise PermissionError("Report unavailable in this project on this computer.")
    return value


def history():
    fields = {
        "run",
        "time",
        "operation",
        "target",
        "elapsed",
        "exit_code",
        "counts",
        "commit",
        "outcome",
        "action",
        "diagnostic_count",
        "fingerprint",
    }
    return dict(rows=[{k: v for k, v in r.items() if k in fields} for r in reports()])
