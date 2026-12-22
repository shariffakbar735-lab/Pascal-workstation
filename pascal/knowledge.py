"""Owner-managed collections, scope gates, incremental indexing and lifecycle adapters."""

import json
import os
import time
from contextvars import ContextVar
from pathlib import Path
from typing import Protocol
from uuid import uuid4

from . import agents, engine, lifecycle, permissions, projects, store
from . import documents as doc
from .engine import field, tool

scheduled = ContextVar("scheduled_source", default=None)


def identifier():
    return uuid4().hex


def owner():
    return permissions.local_identity()


def _collection(c, kid):
    row = c.execute(
        "SELECT * FROM kb_collections WHERE id=? AND owner=? AND pid=?",
        (kid, owner(), store.scope.get()),
    ).fetchone()
    if not row:
        raise PermissionError("Collection unavailable here.")
    store.check_scope(c)
    return dict(row)


def _source(c, sid):
    row = c.execute("SELECT * FROM kb_sources WHERE id=?", (sid,)).fetchone()
    if not row:
        raise PermissionError("Source unavailable here.")
    _collection(c, row["collection"])
    if (
        row["kind"] == "Diagnostic"
        and row["location"].startswith("security/")
        and not row["location"].startswith(permissions.security_namespace() + "/")
    ):
        raise PermissionError("Security snapshot belongs to another computer.")
    return {**dict(row), "options": json.loads(row["options"])}


def access(c, data, private=""):
    pid = store.scope.get()
    fields = {}
    for key in ("agents", "projects"):
        values = data.get(key, [])
        if (
            not isinstance(values, list)
            or len(values) > 100
            or (pid and key == "projects" and values)
        ):
            raise PermissionError("Only Global items may be shared into projects.")
        for val in values:
            if key == "agents":
                agents.get(c, val)
            else:
                projects.get(val, c=c)
        fields[key] = sorted(set(values))
    if private and (fields["agents"] != [private] or fields["projects"]):
        raise PermissionError("Private items belong to one agent only.")
    return fields


def grants(c, kid):
    return {
        kind + "s": [
            v[0]
            for v in c.execute(
                "SELECT subject FROM kb_access WHERE collection=? AND kind=?",
                (kid, kind),
            )
        ]
        for kind in ("agent", "project")
    }


def save_collection(c, d):
    pid = store.scope.get()
    old = _collection(c, d["id"]) if d.get("id") else None
    kind = d.get("kind", "Project" if pid else "Global")
    if (
        kind not in {"Global", "Project", "Agent", "Custom"}
        or (kind == "Global" and pid)
        or (kind == "Project" and not pid)
    ):
        raise ValueError("Select a collection type for this workspace.")
    if old and (kind != old["kind"] or d.get("revision") != old["revision"]):
        raise ValueError("Collection changed. Refresh it.")
    sharing = access(c, d)
    if kind == "Agent" and (
        len(sharing["agents"]) != 1
        or sharing["projects"]
        or old
        and grants(c, old["id"]) != sharing
    ):
        raise PermissionError("Select one fixed agent for private knowledge.")
    name = doc.clean(d["name"], 100, True)
    desc = doc.clean(d.get("description", ""), 600)
    priority = int(d.get("priority", 3))
    if not 1 <= priority <= 5:
        raise ValueError("Choose priority 1–5.")
    now = time.time()
    kid = old["id"] if old else identifier()
    if old:
        c.execute(
            "UPDATE kb_collections SET revision=revision+1,name=?,description=?,priority=?,updated=? WHERE id=?",
            (name, desc, priority, now, kid),
        )
        c.execute("DELETE FROM kb_access WHERE collection=?", (kid,))
    else:
        c.execute(
            "INSERT INTO kb_collections VALUES(?,?,?,?,?,?,?,1,?,?)",
            (kid, owner(), pid, kind, name, desc, priority, now, now),
        )
    c.executemany(
        "INSERT INTO kb_access VALUES(?,?,?)",
        [(kid, k[:-1], value) for k, items in sharing.items() for value in items],
    )
    return kid


def register(c, d):
    kid = d["collection"]
    _collection(c, kid)
    kind = d["kind"]
    raw = doc.clean(d["location"], 1800, True)
    if kind == "URL":
        doc.web_location(raw)
        path = raw
    elif kind in {"File", "Directory", "Project", "Git"}:
        if kind == "Project" and (not store.scope.get() or raw != "."):
            raise ValueError("Open the project and choose its root.")
        path = str(doc.local_path(raw, kind))
    else:
        raise ValueError("Unsupported source type.")
    doc.clean(path, 2000, True)
    name = doc.clean(
        d.get("name")
        or (Path(path).name if kind != "URL" else doc.web_location(path).hostname),
        150,
        True,
    )
    sid = identifier()
    cfg = doc.options(d.get("options", {}))
    c.execute(
        """INSERT INTO kb_sources(id,collection,kind,name,location,options,status,created,interval)
        VALUES(?,?,?,?,?,?,'discovered',?,0)""",
        (sid, kid, kind, name, path, json.dumps(cfg), time.time()),
    )
    return sid


def _edit_source(c, d):
    s = _source(c, d["id"])
    if s["run"]:
        raise ValueError("Cancel the active execution or wait for it to finish.")
    if d.get("revision") != s["revision"]:
        raise ValueError("Refresh this source.")
    if d["action"] == "remove":
        c.execute("DELETE FROM kb_sources WHERE id=?", (s["id"],))
        return True
    if s["kind"] == "Diagnostic":
        raise PermissionError(
            "Diagnostic snapshots are immutable. Remove and publish a new report."
        )
    cfg = doc.options(d.get("options", s["options"]))
    interval = int(d.get("interval", s["interval"]))
    if interval and (not 300 <= interval <= 31536000 or s["kind"] == "URL"):
        raise ValueError(
            "Choose at least 300 seconds for local sources. Web pages require manual review."
        )
    if (
        interval
        and store.scope.get()
        and projects.get(store.scope.get(), c=c)["profile"]["review_reads"]
    ):
        raise PermissionError("Read review requires manual synchronization.")
    paused = int(bool(d.get("paused", s["paused"])))
    status = "outdated" if cfg != s["options"] else s["status"]
    c.execute(
        """UPDATE kb_sources SET revision=revision+1,name=?,options=?,interval=?,due=?,paused=?,status=? WHERE id=?""",
        (
            doc.clean(d.get("name", s["name"]), 150, True),
            json.dumps(cfg),
            interval,
            time.time() + interval if interval else None,
            paused,
            status,
            s["id"],
        ),
    )
    return s["id"]


def _dashboard(c):
    from . import embeddings

    cols, mem = permissions.knowledge_access(c)
    pid = store.scope.get()
    sources = []
    chunks = total = docs = 0
    for k in cols.values():
        k["shared"] = k["pid"] != pid
        if k["shared"]:
            continue
        k.update(grants(c, k["id"]))
        for row in c.execute(
            "SELECT id FROM kb_sources WHERE collection=? AND (kind!='Diagnostic' OR location NOT LIKE 'security/%' OR location LIKE ?) ORDER BY created DESC",
            (k["id"], permissions.security_namespace() + "/%"),
        ):
            s = _source(c, row[0])
            s["documents"], s["bytes"] = c.execute(
                "SELECT count(*),coalesce(sum(size),0) FROM kb_documents WHERE source=?",
                (s["id"],),
            ).fetchone()
            s["chunks"] = c.execute(
                "SELECT count(*) FROM kb_chunks h JOIN kb_documents d ON d.id=h.document WHERE d.source=?",
                (s["id"],),
            ).fetchone()[0]
            chunks += s["chunks"]
            total += s["bytes"]
            docs += s["documents"]
            sources.append(s)
    events = [
        dict(v)
        for v in c.execute(
            "SELECT * FROM kb_history WHERE owner=? AND pid=? ORDER BY id DESC LIMIT 100",
            (owner(), pid),
        )
    ]
    return dict(
        collections=list(cols.values()),
        sources=sorted(sources, key=lambda s: s["created"], reverse=True),
        stats=dict(
            documents=docs, bytes=total, chunks=chunks, active_memories=len(mem)
        ),
        history=events,
        embedding=embeddings.status(c),
        extensions=sorted(doc.TYPES),
        defaults=doc.DEFAULTS,
    )


def manage(action, d):
    projects.operator()
    from . import embeddings, memory

    if action in {"provider", "disconnect"}:
        return embeddings.configure(action, d)
    with store.db() as c:
        c.execute(
            "BEGIN"
            if action in {"home", "inspect", "memories", "versions", "export"}
            else "BEGIN IMMEDIATE"
        )
        store.check_scope(c)
        if action == "home":
            return _dashboard(c)
        if action == "collection":
            return save_collection(c, d)
        if action == "register":
            return register(c, d)
        if action in {"remove", "configure"}:
            return _edit_source(c, {**d, "action": action})
        if action == "export":
            k = _collection(c, d["id"])
            return {
                "format": "pascal-knowledge-1",
                "collection": {
                    v: k[v]
                    for v in (
                        "id",
                        "name",
                        "description",
                        "kind",
                        "priority",
                        "revision",
                        "created",
                        "updated",
                    )
                },
                "sources": [
                    dict(s)
                    for s in c.execute(
                        "SELECT id,name,kind,version,indexed,status FROM kb_sources WHERE collection=? AND (kind!='Diagnostic' OR location NOT LIKE 'security/%' OR location LIKE ?)",
                        (k["id"], permissions.security_namespace() + "/%"),
                    )
                ],
            }
        if action == "inspect":
            s = _source(c, d["id"])
            return {
                **s,
                "documents": [
                    dict(x)
                    for x in c.execute(
                        "SELECT * FROM kb_documents WHERE source=? LIMIT 1000",
                        (s["id"],),
                    )
                ],
                "sync": [
                    dict(x)
                    for x in c.execute(
                        "SELECT * FROM kb_sync WHERE source=? ORDER BY started DESC LIMIT 50",
                        (s["id"],),
                    )
                ],
                "errors": [
                    dict(x)
                    for x in c.execute(
                        "SELECT e.* FROM kb_errors e JOIN kb_sync j ON j.run=e.run WHERE j.source=? ORDER BY e.id DESC LIMIT 100",
                        (s["id"],),
                    )
                ],
            }
        if action == "check":
            c.execute("INSERT INTO kb_fts(kb_fts) VALUES('integrity-check')")
            if (
                c.execute("""SELECT 1 FROM kb_chunks h LEFT JOIN kb_fts f ON f.rowid=h.rowid
              WHERE f.rowid IS NULL OR f.content!=h.content OR f.section!=h.section LIMIT 1""").fetchone()
                or c.execute(
                    "SELECT (SELECT count(*) FROM kb_chunks)!=(SELECT count(*) FROM kb_fts)"
                ).fetchone()[0]
            ):
                raise ValueError("Index mismatch. Reprocess affected sources.")
            return {"consistent": True}
        return memory.manage(c, action, d)


def policy(tool, values, caller):
    """Resolve private resource targets for the central permissions.describe path."""
    from . import embeddings, memory

    if tool == "knowledge.sync":
        with store.db() as c:
            s = _source(c, values["source"])
        if s["kind"] == "Diagnostic":
            raise PermissionError(
                "Diagnostic snapshots have no live source to synchronize."
            )
        if caller.kind == "Schedule" and (
            scheduled.get() != s["id"] or not s["interval"] or s["kind"] == "URL"
        ):
            raise PermissionError("Source has no scheduled grant.")
        if s["paused"]:
            raise PermissionError("Resume this source first.")
        web = s["kind"] == "URL"
        target = f"{s['location']} · {s['id']} r{s['revision']}"
        return (
            target,
            {
                "network.access"
                if web
                else "file.read"
                if s["kind"] == "File"
                else "directory.read"
            },
            web,
        )
    if tool == "knowledge.accept":
        with store.db() as c:
            return memory.review_target(c, values), set(), True
    if tool == "knowledge.search":
        return "Authorized local knowledge", set(), False
    if tool in {"knowledge.embed", "knowledge.semantic"}:
        return embeddings.policy(tool, values), {"network.access"}, True
    raise PermissionError("Unknown knowledge operation.")


class SourceReader(Protocol):
    """Trusted adapters yield a bounded list of label, parser type and file or bytes.
    Future API/database readers must also add registration and policy checks.
    """

    def __call__(self, source: dict, /) -> list[tuple[str, str, Path | bytes]]: ...


def _web(s):
    permissions.check_access({"network.access"})
    body, ext = doc.page(s["location"], s["options"]["max_mb"] * 1024 * 1024)
    return [(s["location"], ext, body)]


def _local(s):
    cfg = s["options"]
    base = doc.local_path(s["location"], s["kind"])
    entries = doc.files(base, cfg)
    if not entries:
        raise doc.Excluded("No eligible files. Review filters and exclusions.")
    return [
        (
            (p.relative_to(base).as_posix() if p != base else p.name),
            p.suffix[1:].lower(),
            p,
        )
        for p in entries
    ]


READERS: dict[str, SourceReader] = {
    "URL": _web,
    "Directory": _local,
    "Git": _local,
    "File": _local,
    "Project": _local,
}


def _read(item, limit):
    if isinstance(item, bytes):
        return item, 0
    if projects._link(item) or item.stat().st_nlink != 1:
        raise doc.Excluded("Linked file excluded.")
    p = doc.local_path(str(item), "File")
    stat = p.stat()
    if stat.st_size > limit:
        raise doc.Excluded("File exceeds the configured size limit.")
    with p.open("rb") as f:
        data = f.read(limit + 1)
        current = os.fstat(f.fileno())
    if (
        len(data) > limit
        or not os.path.samestat(current, stat)
        or stat.st_mtime_ns != current.st_mtime_ns
    ):
        raise doc.Excluded("File changed during reading.")
    return data, stat.st_mtime_ns


def _scan(s, old, force):
    entries = READERS[s["kind"]](s)
    errors = []
    updates = {}
    kept = set()
    seen = set()
    consumed = count = 0
    lifecycle.progress(0, len(entries), "items")
    for index, (path, ext, item) in enumerate(entries, 1):
        lifecycle.checkpoint()
        try:
            if consumed >= 48 * 1024 * 1024:
                raise doc.Excluded("Source byte budget reached. Split this source.")
            body, mtime = _read(item, s["options"]["max_mb"] * 1024 * 1024)
            consumed += len(body)
            if consumed > 48 * 1024 * 1024:
                raise doc.Excluded("Source byte budget reached. Split this source.")
            digest = doc.fingerprint(body)
            if digest in seen:
                errors.append((path, "Duplicate document.", "excluded"))
                continue
            if (
                not force
                and path in old
                and old[path]["digest"] == digest
                and old[path]["modified"] == mtime
            ):
                kept.add(path)
            else:
                records = doc.chunks(body, ext, s["options"])
                count += sum(len(t[-1]) for t in records)
                if count > 12_000_000:
                    raise doc.Excluded("Extracted text budget reached.")
                updates[path] = (ext, digest, mtime, len(body), records)
            seen.add(digest)
        except (lifecycle.Cancelled, lifecycle.DeadlineExceeded):
            raise
        except doc.Excluded as exc:
            errors.append((path, str(exc), "excluded"))
        except Exception:
            errors.append(
                (
                    path,
                    "Could not extract readable text. Check format, encoding and file access.",
                    "failed",
                )
            )
        finally:
            lifecycle.progress(index, len(entries), "items")
    return updates, kept, errors


def _publish(s, rid, old, updates, kept, errors):
    now = time.time()
    remove = set(old) - kept
    status = (
        ("partially indexed" if errors else "indexed")
        if kept or updates
        else ("failed" if any(r[2] == "failed" for r in errors) else "excluded")
    )
    version = s["version"] + int(bool(updates or remove or not s["version"]))
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        current = _source(c, s["id"])
        if current["run"] != rid or current["revision"] != s["revision"]:
            raise PermissionError("Source changed before commit.")
        lifecycle._stop(lifecycle._get(c, rid))
        c.executemany(
            "DELETE FROM kb_documents WHERE id=?",
            [(old[path]["id"],) for path in remove],
        )
        for path, (ext, digest, mtime, size, records) in updates.items():
            did = identifier()
            c.execute(
                "INSERT INTO kb_documents VALUES(?,?,?,?,?,?,?,?)",
                (did, s["id"], path, ext, digest, mtime, size, version),
            )
            c.executemany(
                "INSERT INTO kb_chunks VALUES(NULL,?,?,NULL,?,?,?,?,?)",
                [(identifier(), did, *record, now) for record in records],
            )
        if version != s["version"]:
            manifest = doc.fingerprint(
                json.dumps(
                    [
                        tuple(row)
                        for row in c.execute(
                            "SELECT path,digest FROM kb_documents WHERE source=? ORDER BY path",
                            (s["id"],),
                        )
                    ]
                ).encode()
            )
            c.execute(
                "INSERT INTO kb_source_versions VALUES(?,?,?,?,?)",
                (s["id"], version, now, manifest, json.dumps(s["options"])),
            )
        c.executemany(
            "INSERT INTO kb_errors(run,path,reason,status) VALUES(?,?,?,?)",
            [(rid, *e) for e in errors],
        )
        c.execute(
            """UPDATE kb_sources SET run=NULL,status=?,version=?,indexed=?,synced=?,error=? WHERE id=?""",
            (
                status,
                version,
                now if kept or updates else None,
                now,
                errors[0][1] if errors else None,
                s["id"],
            ),
        )
        c.execute(
            "UPDATE kb_sync SET status=?,finished=?,changed=?,retained=?,removed=? WHERE run=?",
            (status, now, len(updates), len(kept), len(remove - set(updates)), rid),
        )
    return dict(
        status=status,
        version=version,
        changed=len(updates),
        retained=len(kept),
        removed=len(remove - set(updates)),
        issues=len(errors),
        run=rid,
    )


def _failed(c, sid, rid, status, reason):
    c.execute(
        "UPDATE kb_sources SET run=NULL,status=?,error=? WHERE id=? AND run=?",
        (status, reason, sid, rid),
    )
    c.execute(
        "UPDATE kb_sync SET status=?,finished=? WHERE run=?", (status, time.time(), rid)
    )
    c.execute(
        "INSERT INTO kb_errors(run,path,reason,status) VALUES(?,?,?,?)",
        (rid, "", reason, status),
    )


@tool(
    "knowledge.sync",
    "Synchronize knowledge",
    "Knowledge operations",
    "Index one authorized source.",
    [
        field("source", "Source ID", required=True),
        field("force", "Reprocess", default="no", choices=["yes", "no"]),
    ],
)
def sync(source, force):
    rid = permissions.active_run.get()
    if not rid:
        raise PermissionError("Use the shared dispatcher.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        s = _source(c, source)
        if s["run"] or s["paused"]:
            raise ValueError("Source is busy or paused.")
        if (
            s["kind"] == "URL"
            and c.execute(
                "SELECT 1 FROM kb_sync WHERE source=? AND started>?",
                (source, time.time() - 60),
            ).fetchone()
        ):
            raise ValueError("Wait a minute before another web request.")
        old = {
            r["path"]: dict(r)
            for r in c.execute("SELECT * FROM kb_documents WHERE source=?", (source,))
        }
        c.execute(
            "INSERT INTO kb_sync(run,source,started,status) VALUES(?,?,?,'pending')",
            (rid, source, time.time()),
        )
        c.execute(
            "UPDATE kb_sources SET run=?,status='pending',error=NULL WHERE id=?",
            (rid, source),
        )
    try:
        lifecycle.checkpoint()
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            c.execute("UPDATE kb_sources SET status='processing' WHERE run=?", (rid,))
            c.execute("UPDATE kb_sync SET status='processing' WHERE run=?", (rid,))
        results = _scan(
            s,
            old,
            force == "yes" or s["status"] not in {"indexed", "partially indexed"},
        )
        report = _publish(s, rid, old, *results)
    except BaseException as exc:
        status = (
            "outdated"
            if isinstance(exc, (lifecycle.Cancelled, lifecycle.DeadlineExceeded))
            else "excluded"
            if isinstance(exc, doc.Excluded)
            else "failed"
        )
        reason = (
            str(exc)
            if isinstance(exc, doc.Excluded)
            else "Interrupted. Reprocess manually."
            if status == "outdated"
            else "Source unavailable or restricted. Check location and access."
        )
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            _failed(c, source, rid, status, reason)
        if isinstance(
            exc, (lifecycle.Cancelled, lifecycle.DeadlineExceeded)
        ) or not isinstance(exc, Exception):
            raise
        raise ValueError(reason) from None
    if report["status"] in {"failed", "excluded"}:
        raise ValueError("No documents indexed. Inspect source errors.")
    return report


def recover(c):
    for s in c.execute("""SELECT s.id,s.run FROM kb_sources s LEFT JOIN runs r ON r.run_id=s.run
       WHERE s.run IS NOT NULL AND (r.state IS NULL OR r.state IN ('failed','cancelled','interrupted','recovery_required','completed'))""").fetchall():
        _failed(
            c, s["id"], s["run"], "outdated", "Interrupted indexing. Inspect and retry."
        )
        c.execute("UPDATE kb_sources SET paused=1 WHERE id=?", (s["id"],))


def run_due(stop):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        now = time.time()
        rows = c.execute(
            """SELECT s.id,k.pid,s.interval FROM kb_sources s JOIN kb_collections k ON k.id=s.collection
            WHERE k.owner=? AND s.run IS NULL AND s.interval>0 AND s.paused=0 AND s.due<=? AND s.kind!='URL'
            AND (?='' OR k.pid=?) AND (k.pid='' OR EXISTS(SELECT 1 FROM projects p WHERE p.id=k.pid AND p.archived=0))
            ORDER BY due LIMIT 4""",
            (owner(), now, store.scope.get(), store.scope.get()),
        ).fetchall()
        for item in rows:
            c.execute(
                "UPDATE kb_sources SET due=? WHERE id=?",
                (now + item["interval"], item["id"]),
            )
    for sid, pid, _ in rows:
        if stop and stop.is_set():
            break
        token = scheduled.set(sid)
        try:
            with projects.use(pid):
                engine.execute(
                    "knowledge.sync",
                    {"source": sid},
                    "Schedule",
                    session="knowledge-" + sid,
                )
        except Exception:
            pass
        finally:
            scheduled.reset(token)
