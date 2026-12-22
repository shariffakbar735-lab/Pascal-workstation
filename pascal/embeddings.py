"""Independent, opt-in compatible /embeddings transport and atomic vector spaces."""

import hashlib
import json
import math
import re
import struct
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener

import keyring

from . import documents as doc
from . import engine, lifecycle, permissions, projects, retrieval, store
from . import knowledge as kb
from .toolkit import NoRedirect


def status(c):
    return [
        dict(r)
        for r in c.execute(
            """SELECT p.id,p.kind,p.endpoint,p.model,p.version,p.dimension,p.selected,p.active,
      (SELECT count(*) FROM kb_vectors WHERE profile=p.id) vectors FROM kb_profiles p WHERE owner=? AND pid=? AND (active=1 OR selected=1)""",
            (kb.owner(), store.scope.get()),
        )
    ]


def configure(action, d):
    pid = store.scope.get()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        if action == "disconnect":
            for row in c.execute(
                "SELECT credential FROM kb_profiles WHERE owner=? AND pid=?",
                (kb.owner(), pid),
            ).fetchall():
                if row[0]:
                    service = projects.credential_service()
                    if keyring.get_password(service, row[0]) is not None:
                        keyring.delete_password(service, row[0])
                    c.execute(
                        "DELETE FROM docs WHERE kind='credentials' AND project_id=? AND name=?",
                        (pid, row[0]),
                    )
            c.execute(
                "DELETE FROM kb_profiles WHERE owner=? AND pid=?", (kb.owner(), pid)
            )
            return True
        kind = d["kind"]
        endpoint = doc.clean(d["endpoint"], 400, True).rstrip("/")
        u = urlsplit(endpoint)
        if (
            u.query
            or u.fragment
            or u.username is not None
            or not u.hostname
            or kind not in {"Local", "Compatible"}
            or (
                kind == "Local"
                and (
                    u.hostname not in {"localhost", "127.0.0.1", "::1"}
                    or u.scheme not in {"http", "https"}
                )
            )
            or (kind == "Compatible" and u.scheme != "https")
            or not re.fullmatch(r"[/\w.-]*", u.path)
        ):
            raise ValueError(
                "Use a loopback endpoint for Local or HTTPS for Compatible."
            )
        model = doc.clean(d["model"], 120, True)
        version = doc.clean(d["version"], 80, True)
        key = d.get("key", "")
        if kind == "Compatible" and not key:
            raise ValueError("Provide the embedding API key.")
        identity = kb.identifier()
        ref = "embedding." + identity if key else ""
        if ref:
            keyring.set_password(projects.credential_service(), ref, key)
            c.execute("INSERT INTO docs VALUES('credentials',?,'true',?)", (ref, pid))
        c.execute(
            "UPDATE kb_profiles SET selected=0 WHERE owner=? AND pid=?",
            (kb.owner(), pid),
        )
        c.execute(
            "INSERT INTO kb_profiles VALUES(?,?,?,?,?,?,?,?,NULL,1,0)",
            (identity, kb.owner(), pid, kind, endpoint, model, version, ref),
        )
        return identity


def current(c, selected):
    flag = "selected" if selected else "active"
    row = c.execute(
        f"SELECT * FROM kb_profiles WHERE owner=? AND pid=? AND {flag}=1",
        (kb.owner(), store.scope.get()),
    ).fetchone()
    if not row:
        raise ValueError(
            "Semantic retrieval unavailable. Configure embeddings and build a vector index first."
        )
    return dict(row)


def batch(c):
    sql, params = retrieval.allowed(c, own=True)
    ids = [
        row[0]
        for row in c.execute(
            "SELECT id FROM (" + sql + ") ORDER BY id LIMIT 4001", params
        )
    ]
    if not ids or len(ids) > 4000:
        raise ValueError("Vector builds support 1–4000 active chunks per scope.")
    return ids


def policy(tool, values):
    embed = tool == "knowledge.embed"
    with store.db() as c:
        cfg = current(c, embed)
        label = f"{cfg['endpoint']}/embeddings · {cfg['model']} / {cfg['version']} · {cfg['id']}"
        if embed:
            ids = batch(c)
            digest = hashlib.sha256("".join(ids).encode()).hexdigest()
            return f"Send all {len(ids)} local scope chunks including active memories to {label} · {digest}"
        doc.clean(values["text"], 512, True)
        return "Send the query to " + label


def _vectors(cfg, items, expected=None):
    permissions.check_access({"network.access"})
    headers = {"Content-Type": "application/json"}
    if cfg["credential"]:
        secret = keyring.get_password(projects.credential_service(), cfg["credential"])
        if not secret:
            raise PermissionError("Embedding credential is missing.")
        headers["Authorization"] = "Bearer " + secret
    body = json.dumps({"model": cfg["model"], "input": items}).encode()
    req = Request(cfg["endpoint"] + "/embeddings", headers=headers, data=body)
    try:
        with build_opener(NoRedirect()).open(
            req, timeout=lifecycle.remaining(25)
        ) as response:
            obj = json.loads(response.read(8000000))
        if obj.get("model", cfg["model"]) != cfg["model"]:
            raise ValueError()
        data = sorted(obj["data"], key=lambda r: r["index"])
        if [r["index"] for r in data] != list(range(len(items))):
            raise ValueError()
        result = []
        for item in data:
            v = item["embedding"]
            if (
                not isinstance(v, list)
                or not 1 <= len(v) <= 8192
                or any(type(n) not in (float, int) or not math.isfinite(n) for n in v)
            ):
                raise ValueError()
            if expected and len(v) != expected:
                raise ValueError()
            expected = len(v)
            norm = math.hypot(*v)
            if not math.isfinite(norm) or not norm:
                raise ValueError()
            result.append([x / norm for x in v])
        return result
    except HTTPError as e:
        raise ValueError(
            f"Embedding provider HTTP {e.code}. Check access, rate limit and model."
        ) from None
    except (OSError, TimeoutError) as exc:
        if isinstance(exc, lifecycle.DeadlineExceeded):
            raise
        raise ValueError("Embedding service unavailable or timed out.") from None
    except (ValueError, OverflowError, KeyError, TypeError, AttributeError):
        raise ValueError("Invalid embedding response, model or dimension.") from None


def cosine(v, raw):
    if len(raw) != len(v) * 4:
        raise ValueError("Embedding dimension mismatch. Rebuild this index.")
    return sum(a * b for a, b in zip(v, struct.unpack("<%df" % len(v), raw)))


@engine.tool(
    "knowledge.embed",
    "Build vector index",
    "Knowledge operations",
    "Send all current local chunks and memories to the selected embedding profile after approval.",
    permission="review",
    network=True,
)
def build():
    with store.db() as c:
        profile = current(c, True)
        ids = batch(c)
    run = lifecycle.current.get()
    with store.db() as c:
        row = c.execute(
            "SELECT target FROM approvals WHERE execution_run_id=?", (run.id,)
        ).fetchone()
    if not row or not row[0].endswith(
        profile["id"] + " · " + hashlib.sha256("".join(ids).encode()).hexdigest()
    ):
        raise PermissionError("Index changed after review.")
    dimension = profile["dimension"]
    vectors = []
    lifecycle.progress(0, len(ids), "items")
    for i in range(0, len(ids), 16):
        lifecycle.checkpoint()
        part = ids[i : i + 16]
        with store.db() as c:
            if current(c, True)["id"] != profile["id"]:
                raise PermissionError("Embedding profile changed.")
            retrieval.verify(c, [{"chunk": x} for x in part])
            texts = [
                c.execute(
                    "SELECT content FROM kb_chunks WHERE id=?", (cid,)
                ).fetchone()[0]
                for cid in part
            ]
        data = _vectors(profile, texts, dimension)
        dimension = len(data[0])
        vectors.extend(
            (cid, struct.pack("<%df" % dimension, *v)) for cid, v in zip(part, data)
        )
        lifecycle.progress(len(vectors), len(ids), "items")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if current(c, True)["id"] != profile["id"] or ids != batch(c):
            raise ValueError("Index changed. Review a new build.")
        lifecycle._stop(lifecycle._get(c, run.id))
        c.execute(
            "UPDATE kb_profiles SET active=0 WHERE owner=? AND pid=?",
            (kb.owner(), store.scope.get()),
        )
        c.execute(
            "UPDATE kb_profiles SET active=1,dimension=? WHERE id=?",
            (dimension, profile["id"]),
        )
        c.execute(
            "DELETE FROM kb_vectors WHERE profile IN (SELECT id FROM kb_profiles WHERE owner=? AND pid=?)",
            (kb.owner(), store.scope.get()),
        )
        c.executemany(
            "INSERT INTO kb_vectors VALUES(?,?,?,?)",
            [(profile["id"], cid, v, time.time()) for cid, v in vectors],
        )
    return {"indexed": len(vectors), "dimensions": dimension}


@engine.tool(
    "knowledge.semantic",
    "Semantic search",
    "Knowledge operations",
    "Send one query to the active embedding provider after approval.",
    [
        *retrieval.FIELDS,
        engine.field("mode", "Mode", default="Hybrid", choices=["Hybrid", "Semantic"]),
    ],
    network=True,
    permission="review",
)
def semantic(mode, **filters):
    with store.db() as c:
        cfg = current(c, False)
        retrieval.allowed(c, filters)
        if not c.execute(
            "SELECT 1 FROM approvals WHERE execution_run_id=? AND target LIKE ?",
            (permissions.active_run.get(), "%" + cfg["id"]),
        ).fetchone():
            raise PermissionError("Embedding provider changed.")
    v = _vectors(cfg, [filters["text"]], cfg["dimension"])[0]
    return retrieval.search(filters, mode, (cfg["id"], v))
