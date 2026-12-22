"""Local encrypted SQLite snapshots. No arbitrary input/output paths or live replacement."""

import hashlib
import os
import re
import sqlite3
import uuid
from contextlib import closing

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from . import permissions, store

LIMIT = 256 * 1024 * 1024
PREFS = {
    "experience",
    "panelLayout",
    "editorSize",
    "editorTab",
    "editorWrap",
    "terminalFont",
    "terminalPlacement",
    "theme",
    "interface",
    "navigation",
    "density",
    "fontSize",
    "mode",
    "appearance",
    "contrast",
    "accent",
    "workspaceMode",
    "startup",
    "projectStart",
    "motion",
    "color",
    "textSize",
    "reducedMotion",
}


def folder():
    p = store.data_dir() / "snapshots"
    p.mkdir(mode=0o700, exist_ok=True)
    if p.is_symlink() or p.resolve().parent != store.data_dir().resolve():
        raise PermissionError("Invalid snapshot folder.")
    return p


def write(path, data):
    with os.fdopen(
        os.open(path, os.O_EXCL | os.O_CREAT | os.O_WRONLY, 0o600), "wb"
    ) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def cipher(create=False):
    path = store.data_dir() / "snapshot.key"
    if create and not path.exists():
        if any(folder().glob("*.psb")):
            raise PermissionError("Restore the original snapshot key first.")
        write(path, os.urandom(32))
    if path.is_symlink() or os.name != "nt" and path.stat().st_mode & 0o077:
        raise PermissionError("Unsafe snapshot key.")
    return AESGCM(path.read_bytes())


def inventory():
    items = []
    for path in folder().glob("*.psb"):
        if path.is_symlink() or not re.fullmatch(
            r"(manual|migration|scheduled|safety)-[a-f0-9]{32}", path.stem
        ):
            continue
        st = path.stat()
        items.append(dict(id=path.stem, stamp=st.st_mtime, bytes=st.st_size))
    return sorted(items, key=lambda x: x["stamp"], reverse=True)


def make(kind, keep=10):
    name = kind + "-" + uuid.uuid4().hex
    with store.db() as src, closing(sqlite3.connect(":memory:")) as copy:
        src.execute("BEGIN")
        if (
            src.execute("pragma page_count").fetchone()[0]
            * src.execute("pragma page_size").fetchone()[0]
            > LIMIT
        ):
            raise ValueError(
                "Database exceeds 256 MiB. Make an offline profile backup."
            )
        src.backup(copy)
        if copy.execute("pragma quick_check").fetchone()[0] != "ok":
            raise ValueError("Database integrity check failed.")
        data = bytearray(copy.serialize())
        data[18:20] = b"\x01\x01"
        path = store.data_dir() / permissions.KEY_NAME
        ledger = permissions._key(src) if path.exists() else b""
    nonce = os.urandom(12)
    encrypted = nonce + cipher(True).encrypt(
        nonce, bytes([len(ledger)]) + ledger + bytes(data), name.encode()
    )
    dest = folder() / (name + ".psb")
    tmp = dest.with_suffix(".tmp")
    write(tmp, encrypted)
    tmp.replace(dest)
    preview(name)
    if kind in {"manual", "scheduled", "safety"}:
        prior = [
            r for r in inventory() if r["id"].startswith(kind + "-") and r["id"] != name
        ]
        for r in prior[max(1, keep) - 1 :]:
            (folder() / (r["id"] + ".psb")).unlink(missing_ok=True)
    return dict(id=name, bytes=len(encrypted), verified=True)


def unpack(name):
    if name not in {r["id"] for r in inventory() if r["bytes"] <= LIMIT + 4096}:
        raise ValueError("Select a local snapshot.")
    raw = (folder() / (name + ".psb")).read_bytes()
    try:
        plain = cipher().decrypt(raw[:12], raw[12:], name.encode())
    except Exception:
        raise ValueError(
            "Snapshot authentication failed. Check the file and snapshot key."
        ) from None
    k = 1 + plain[0]
    return plain[1:k], plain[k:], hashlib.sha256(raw).hexdigest()


def preview(name):
    ledger, data, digest = unpack(name)
    with closing(sqlite3.connect(":memory:")) as c, store.db() as live:
        c.deserialize(data)
        if c.execute("pragma integrity_check").fetchone()[0] != "ok":
            raise ValueError("Snapshot failed integrity verification.")
        tables = {
            r[0] for r in c.execute("select name from sqlite_master where type='table'")
        }
        counts = {
            t: c.execute("select count(*) from " + t).fetchone()[0]
            for t in (
                "docs",
                "projects",
                "agents",
                "kb_sources",
                "kb_memory",
                "studio_versions",
                "extension_state",
                "runs",
                "op_incidents",
                "ai_versions",
            )
            if t in tables
        }
        prefs = (
            store.profile(c)
            if "docs" in tables
            and "project_id" in {r[1] for r in c.execute("pragma table_info(docs)")}
            else {}
        )
        current = (
            store.profile(live)
            if "project_id" in {r[1] for r in live.execute("pragma table_info(docs)")}
            else {}
        )
        changes = {k: v for k, v in prefs.items() if k in PREFS and current.get(k) != v}
        return dict(
            id=name,
            verified=True,
            sha256=digest,
            schema=c.execute("pragma user_version").fetchone()[0],
            records=counts,
            changes=changes,
            conflicts=sorted(changes.keys() & current.keys()),
            full="New profile only. Existing projects still refer to original paths. OS vault, external files and services excluded. Review schedules before use.",
            token=hashlib.sha256(permissions._canonical([digest, current])).hexdigest(),
        )


def restore(name, token, mode):
    info = preview(name)
    if not token or token != info["token"]:
        raise ValueError("Preview this snapshot again before restoring.")
    ledger, data, digest = unpack(name)
    if digest != info["sha256"]:
        raise ValueError("Snapshot changed.")
    safety = make("safety")
    if mode == "Preferences":
        store.update_profile(info["changes"])
        return dict(safety=safety, restored=list(info["changes"]))
    target = folder() / ("restored-" + uuid.uuid4().hex)
    target.mkdir(mode=0o700)
    if ledger:
        write(target / permissions.KEY_NAME, ledger)
    write(
        target / "restore.paused",
        b"Scheduled jobs are paused for this restored profile. Review the schedules, then close PASCAL and remove this marker to resume.",
    )
    write(target / "workstation.sqlite3", data)
    return dict(safety=safety, profile=str(target), restored=info["records"])
