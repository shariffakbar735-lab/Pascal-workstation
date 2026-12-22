"""Filtered candidate selection, hybrid ranking, source references and redacted audit."""

import json
import re
import time

from . import documents as doc
from . import engine, lifecycle, permissions, store

FIELDS = [
    engine.field("text", "Search terms", required=True),
    engine.field("collection", "Collection ID"),
    engine.field("source", "Source ID"),
    engine.field("path", "File name contains"),
    engine.field("section", "Section contains"),
    engine.field("format", "Format or memory category"),
    engine.field("limit", "Results", default="10"),
    engine.field("budget", "Character budget", default="6000"),
]


def allowed(c, filters=None, *, own=False):
    filters = filters or {}
    cols, mem = permissions.knowledge_access(c)
    pid = store.scope.get()
    if own:
        cols = {k: v for k, v in cols.items() if v["pid"] == pid}
        mem = {
            r[0]
            for r in c.execute(
                "SELECT id FROM kb_memory WHERE pid=? AND id IN (SELECT value FROM json_each(?))",
                (pid, json.dumps(list(mem))),
            )
        }
    kid, sid = filters.get("collection"), filters.get("source")
    if kid:
        if kid not in cols:
            raise PermissionError("Collection unavailable here.")
        cols = {kid: cols[kid]}
    if sid:
        s = c.execute("SELECT collection FROM kb_sources WHERE id=?", (sid,)).fetchone()
        if not s or s[0] not in cols:
            raise PermissionError("Source unavailable here.")
    if kid or sid or filters.get("path"):
        mem = set()
    params = [json.dumps(list(cols)), json.dumps(list(mem))]
    sql = """SELECT h.id,h.rowid AS number,h.section,h.page,h.offset,h.created,d.path,d.mime,d.version AS file_version,
       s.version,s.id AS source,s.name AS source_name,k.id AS collection,k.name AS collection_name,k.pid,k.priority,
       m.id AS memory,m.subject,m.version AS memory_version,m.category,m.scope,m.importance,m.reliability
       FROM kb_chunks h LEFT JOIN kb_documents d ON d.id=h.document LEFT JOIN kb_sources s ON s.id=d.source
       LEFT JOIN kb_collections k ON k.id=s.collection LEFT JOIN kb_memory m ON m.id=h.memory
       WHERE ((s.status IN ('indexed','partially indexed') AND k.id IN (SELECT value FROM json_each(?)))
             OR m.id IN (SELECT value FROM json_each(?)))"""
    # Diagnostic security snapshots stay machine- and workspace-local even
    # when an operator subsequently shares a Global collection with a project.
    sql += """ AND (s.kind IS NULL OR s.kind!='Diagnostic' OR s.location NOT LIKE 'security/%'
                OR (k.pid=? AND s.location LIKE ?))"""
    params.extend([pid, permissions.security_namespace() + "/%"])
    for key, expr in (
        ("source", "s.id=?"),
        ("path", "instr(lower(d.path),lower(?))>0"),
        ("section", "instr(lower(h.section),lower(?))>0"),
        ("format", "lower(coalesce(d.mime,m.category))=lower(?)"),
    ):
        if filters.get(key):
            sql += " AND " + expr
            params.append(doc.clean(filters[key], 400, True))
    return sql, params


def verify(c, refs):
    if not refs:
        return
    sql, params = allowed(c)
    ids = {r["chunk"] for r in refs}
    rows = {
        r[0]
        for r in c.execute(
            "SELECT id FROM (" + sql + ") WHERE id IN (SELECT value FROM json_each(?))",
            [*params, json.dumps(list(ids))],
        )
    }
    if rows != ids:
        raise PermissionError("Knowledge changed or access revoked. Retrieve again.")


def _query(text):
    text = doc.clean(text, 512, True)
    parts = re.findall(r'"([^"]+)"|([\w]+)', text)
    if not parts or len(parts) > 32:
        raise ValueError("Use 1–32 terms or quoted phrases.")
    terms = [a or b for a, b in parts]
    return terms, (" AND " if '"' in text else " OR ").join(
        '"' + v + '"' for v in terms
    )


def _find(c, filters, vector, mode):
    from . import embeddings

    terms, match = _query(filters["text"])
    sql, params = allowed(c, filters)
    if vector:
        profile, needle = vector
        if embeddings.current(c, False)["id"] != profile:
            raise PermissionError("Embedding profile changed.")
    choices = {}
    if mode != "Semantic":
        rows = c.execute(
            "SELECT a.*,h.content FROM ("
            + sql
            + ") a JOIN kb_chunks h ON a.id=h.id WHERE a.number IN (SELECT rowid FROM kb_fts WHERE kb_fts MATCH ?) ORDER BY a.number LIMIT 3000",
            [*params, match],
        )
        for row in rows:
            body = row["content"].casefold()
            title = (row["section"] + " " + (row["path"] or "")).casefold()
            lexical = sum(
                (1 if v.casefold() in body else 0)
                + (0.6 if v.casefold() in title else 0)
                for v in terms
            ) / len(terms)
            choices[row["id"]] = [dict(row), max(0.1, lexical), 0]
    if vector:
        for n, row in enumerate(
            c.execute(
                "SELECT a.*,v.vector FROM ("
                + sql
                + ") a JOIN kb_vectors v ON a.id=v.chunk WHERE v.profile=?",
                [*params, profile],
            )
        ):
            if n % 100 == 0:
                lifecycle.checkpoint()
            sim = embeddings.cosine(needle, row["vector"])
            if sim >= 0.2:
                key = row["id"]
                if key not in choices:
                    datum = dict(row)
                    datum.pop("vector")
                    choices[key] = [datum, 0, 0]
                choices[key][2] = sim
    ranked = []
    for data, lex, sim in choices.values():
        weight = (data["priority"] or data["importance"]) / 100
        score = (
            lex
            if mode == "Keyword"
            else sim
            if mode == "Semantic"
            else 0.55 * lex + 0.45 * sim
        ) + weight
        ranked.append((score, data, lex, sim))
    ranked.sort(key=lambda r: (-r[0], r[1]["id"]))
    budget = int(filters.get("budget", "6000"))
    limit = int(filters.get("limit", "10"))
    if not 1 <= limit <= 40 or not 128 <= budget <= 24000:
        raise ValueError("Choose 1–40 results and 128–24000 characters.")
    if permissions.agent_claim.get():
        budget = min(4000, budget)
        limit = min(6, limit)
    seen = set()
    results = []
    for score, data, lex, sim in ranked:
        body = (
            data.get("content")
            or c.execute(
                "SELECT content FROM kb_chunks WHERE id=?", (data["id"],)
            ).fetchone()[0]
        )
        fingerprint = " ".join(body.casefold().split())
        if fingerprint in seen:
            continue
        seen.add(fingerprint)
        pos = min(
            (
                body.casefold().index(term.casefold())
                for term in terms
                if term.casefold() in body
            ),
            default=0,
        )
        start = max(0, pos - 180)
        excerpt = body[start : start + min(budget, 1400)]
        why = (
            "Keyword and semantic" if lex and sim else "Keyword" if lex else "Semantic"
        )
        citation = dict(
            chunk=data["id"],
            collection=data["collection"],
            source=data["source"],
            memory=data["memory"],
            version=data["version"] or data["memory_version"],
            file_version=data["file_version"],
            section=data["section"],
            path=data["path"],
            page=data["page"],
            offset=data["offset"] + start,
        )
        results.append(
            dict(
                reference=citation,
                title=data["source_name"] or data["subject"],
                collection=data["collection_name"] or data["scope"],
                format=data["mime"] or data["category"],
                reliability=data["reliability"],
                excerpt=excerpt,
                score=round(score, 5),
                reason=why,
            )
        )
        budget -= len(excerpt)
        if budget < 1 or len(results) >= limit:
            break
    return results


def search(filters, mode="Keyword", vector=None):
    claim = permissions.agent_claim.get()
    if not permissions.active_run.get():
        raise PermissionError("Use the retrieval registry tool.")
    with store.db() as c:
        c.execute("BEGIN")
        results = _find(c, filters, vector, mode)
    refs = [r["reference"] for r in results]
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        verify(c, refs)
        c.execute(
            """INSERT INTO kb_history(owner,pid,agent,task,run,stamp,mode,refs) VALUES(?,?,?,?,?,?,?,?)""",
            (
                permissions.local_identity(),
                store.scope.get(),
                claim.aid if claim else "",
                claim.task if claim else "",
                permissions.active_run.get(),
                time.time(),
                mode,
                json.dumps(
                    [
                        {
                            "chunk": r["reference"]["chunk"],
                            "reason": r["reason"],
                            "score": r["score"],
                        }
                        for r in results
                    ]
                ),
            ),
        )
    return dict(
        results=results,
        mode=mode,
        count=len(results),
        message="" if results else "No relevant authorized context found.",
    )


@engine.tool(
    "knowledge.search",
    "Knowledge search",
    "Knowledge Search",
    "Find authorized local documents and memories. Use double quotes for a phrase.",
    FIELDS,
)
def keyword(**filters):
    return search(filters)
