"""Explicit memory creation, review, revisions and scoped deletion."""

import json
import time

from . import agents, store
from . import documents as doc
from . import knowledge as kb
from .engine import field, tool


def _get(c, mid):
    row = c.execute(
        "SELECT * FROM kb_memory WHERE id=? AND pid=? AND owner=?",
        (mid, store.scope.get(), kb.owner()),
    ).fetchone()
    if not row:
        raise PermissionError("Memory unavailable here.")
    return dict(row)


def _commit(c, row, previous=None):
    mid = row["id"]
    if previous:
        if previous["version"] + 1 != row["version"]:
            raise ValueError("Memory changed. Refresh before saving.")
        c.execute(
            "UPDATE kb_memory SET "
            + ",".join(k + "=:" + k for k in row)
            + " WHERE id=:id",
            row,
        )
    else:
        c.execute(
            "INSERT INTO kb_memory("
            + ",".join(row)
            + ") VALUES("
            + ",".join(":" + k for k in row)
            + ")",
            row,
        )
    c.execute(
        "INSERT INTO kb_memory_versions VALUES(?,?,?,?)",
        (mid, row["version"], json.dumps(row), time.time()),
    )
    c.execute("DELETE FROM kb_chunks WHERE memory=?", (mid,))
    if row["status"] == "active":
        c.execute(
            "INSERT INTO kb_chunks VALUES(NULL,?,NULL,?,?,NULL,0,?,?)",
            (
                kb.identifier(),
                mid,
                row["category"] + " · " + row["subject"],
                row["content"],
                time.time(),
            ),
        )
    return mid


def _conflicts(c, row):
    return [
        v[0]
        for v in c.execute(
            """SELECT id FROM kb_memory WHERE owner=? AND pid=? AND agent=? AND id!=?
      AND category=? COLLATE NOCASE AND subject=? COLLATE NOCASE AND status='active' AND (expires IS NULL OR expires>?)""",
            (
                kb.owner(),
                store.scope.get(),
                row["agent"],
                row["id"],
                row["category"],
                row["subject"],
                time.time(),
            ),
        )
    ]


def _save(c, d, *, suggestion=False):
    pid = store.scope.get()
    old = _get(c, d["id"]) if d.get("id") else None
    scope = d["scope"]
    agent = d.get("agent", "")
    if (
        scope not in {"Global", "Project", "Agent"}
        or scope == "Global"
        and pid
        or scope == "Project"
        and not pid
        or bool(agent) != (scope == "Agent")
    ):
        raise PermissionError("Select a memory scope available here.")
    if old and (
        scope != old["scope"]
        or agent != old["agent"]
        or d.get("version") != old["version"]
    ):
        raise PermissionError("Scope or revision changed.")
    if agent:
        agents.get(c, agent)
    permissions_map = kb.access(
        c, {"agents": [agent], "projects": []} if agent else d, agent
    )
    content = doc.clean(d["content"], 4000, True)
    digest = doc.fingerprint(" ".join(content.casefold().split()).encode())
    confidence = d.get("reliability", "Verified")
    rank = int(d.get("importance", 3))
    expires = float(d.get("expires") or 0) or None
    if (
        confidence not in {"Verified", "Inferred", "Temporary"}
        or not 1 <= rank <= 5
        or (expires is not None and not time.time() < expires < 32503680000)
        or (confidence == "Temporary" and not expires)
    ):
        raise ValueError(
            "Choose a reliability, importance 1–5 and a future expiry for temporary notes."
        )
    status = "pending" if suggestion else (old["status"] if old else "active")
    now = time.time()
    row = dict(
        id=old["id"] if old else kb.identifier(),
        owner=kb.owner(),
        pid=pid,
        scope=scope,
        agent=agent,
        category=doc.clean(d["category"], 100, True),
        subject=doc.clean(d["subject"], 160, True),
        content=content,
        digest=digest,
        provenance=old["provenance"]
        if old and old["provenance"].startswith("Task ")
        else doc.clean(d.get("provenance", "Operator"), 500, True),
        reason=doc.clean(d.get("reason", ""), 300),
        reliability=confidence,
        importance=rank,
        created=old["created"] if old else now,
        updated=now,
        expires=expires,
        status=status,
        version=old["version"] + 1 if old else 1,
        access=json.dumps(permissions_map),
    )
    if c.execute(
        "SELECT 1 FROM kb_memory WHERE id!=? AND owner=? AND pid=? AND agent=? AND digest=?",
        (row["id"], kb.owner(), pid, agent, digest),
    ).fetchone():
        raise ValueError("Duplicate memory in this scope.")
    if (
        not suggestion
        and (
            _conflicts(c, row)
            or old
            and old["importance"] >= 4
            and old["content"] != content
        )
        and d.get("confirm") is not True
    ):
        raise ValueError(
            "Potential conflict or important change. Compare revisions and explicitly confirm."
        )
    return _commit(c, row, old)


def suggest(c, t, result, idea):
    """Called only when the coordinator has a successfully completed tool result."""
    source = f"Task {t['id']} · objective {t['objective']} · agent {t['agent_id']} · run {result['evidence']['execution']}"
    try:
        return _save(
            c,
            dict(
                scope="Agent",
                agent=t["agent_id"],
                subject=idea["subject"],
                content=idea["content"],
                category="Task lesson",
                provenance=source,
                reason=doc.clean(idea["reason"], 300, True),
                reliability="Inferred",
            ),
            suggestion=True,
        )
    except (ValueError, KeyError, TypeError, PermissionError):
        return None


def manage(c, action, d):
    if action == "memories":
        rows = [
            dict(r)
            for r in c.execute(
                "SELECT * FROM kb_memory WHERE owner=? AND pid=? ORDER BY updated DESC",
                (kb.owner(), store.scope.get()),
            )
        ]
        for row in rows:
            row["access"] = json.loads(row["access"])
            row["conflicts"] = _conflicts(c, row)
            row["expired"] = bool(row["expires"] and row["expires"] <= time.time())
        return rows
    if action == "remember":
        if d.get("task"):
            from . import orchestration

            obj = orchestration._objective(c, d["objective"])
            t = next(
                (
                    t
                    for t in orchestration._tasks(c, obj["id"])
                    if t["id"] == d["task"] and t["state"] == "completed"
                ),
                None,
            )
            if not t:
                raise PermissionError("Select a completed task here.")
            result = agents.unseal(c, t["id"] + "/result", t["result"])
            d = {
                **d,
                "provenance": f"Task {t['id']} · objective {obj['id']} · agent {t['agent_id']} · run {result['evidence']['execution']}",
            }
        return _save(c, d)
    row = _get(c, d["id"])
    if action == "versions":
        return [
            json.loads(r[0])
            for r in c.execute(
                "SELECT snapshot FROM kb_memory_versions WHERE memory=? ORDER BY version DESC",
                (row["id"],),
            )
        ]
    if d.get("version") != row["version"]:
        raise ValueError("Refresh this memory first.")
    if action == "forget":
        c.execute("DELETE FROM kb_memory WHERE id=?", (row["id"],))
        return True
    if action == "toggle" and row["status"] != "pending":
        if row["status"] == "disabled" and _conflicts(c, row) and not d.get("confirm"):
            raise ValueError("Confirm the potential conflict first.")
        return _commit(
            c,
            {
                **row,
                "updated": time.time(),
                "version": row["version"] + 1,
                "status": "disabled" if row["status"] == "active" else "active",
            },
            row,
        )
    raise PermissionError("Use the reviewed suggestion action.")


def review_target(c, values):
    row = _get(c, values["memory"])
    if (
        row["status"] != "pending"
        or str(row["version"]) != values["version"]
        or any(
            row[x] != values[x] for x in ("content", "subject", "reason", "provenance")
        )
    ):
        raise PermissionError("Suggestion unavailable or changed.")
    return f"Agent memory {row['agent']} · {row['id']} · conflicts {','.join(_conflicts(c, row)) or 'none'}"


@tool(
    "knowledge.accept",
    "Accept memory suggestion",
    "Knowledge operations",
    "Review an agent lesson before making it available.",
    [
        field(k, k, required=True)
        for k in ("memory", "version", "content", "subject", "reason", "provenance")
    ],
    permission="review",
)
def accept(**values):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        review_target(c, values)
        row = _get(c, values["memory"])
        return {
            "id": _commit(
                c,
                {
                    **row,
                    "version": row["version"] + 1,
                    "updated": time.time(),
                    "status": "active",
                },
                row,
            )
        }
