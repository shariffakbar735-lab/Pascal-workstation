"""Scoped profile generations and single-use, sealed infrastructure evidence."""

import json
import time
from uuid import uuid4

from . import agents, knowledge, lab, lifecycle, permissions, store
from . import dev_state as db
from .infra_core import pick, require

TTL = 900


def envelope(*keys):
    return json.dumps(["infrastructure", *db.scope(), *keys])


def profiles(c):
    store.check_scope(c)
    rows = c.execute(
        "SELECT * FROM infra_profiles WHERE owner=? AND project=? AND machine=?",
        db.scope(),
    )
    return {
        x["name"]: agents.unseal(
            c, envelope("profile", x["name"], x["revision"]), x["sealed"]
        )
        for x in rows
    }


def profile(name):
    if name == "Local":
        return dict(
            provider="Workstation",
            name=name,
            environment="Local",
            revision="builtin",
            settings={},
        )
    with store.db() as c:
        value = profiles(c).get(name)
        require(value, "Profile unavailable. Check project, machine or revocation.")
        return value


def active(c):
    store.check_scope(c)
    rid = permissions.active_run.get()
    run = lifecycle._get(c, rid)
    lifecycle._stop(run)
    approval = permissions._load(c, permissions._key(c), run["approval_id"])
    if approval["execution_run_id"] != rid:
        raise PermissionError("Review belongs to another execution.")
    return run, approval["target"]


def settings(value, revoke):
    name = value["name"]
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        active(c)
        current = profiles(c)
        require(
            current.get(name, {}).get("revision", "") == value["revision"],
            "Profile changed. Reload.",
        )
        if revoke:
            c.execute(
                "DELETE FROM infra_profiles WHERE owner=? AND project=? AND machine=? AND name=?",
                (*db.scope(), name),
            )
            return dict(revoked=name)
        require(name in current or len(current) < 128, "Remove unused profiles first.")
        rev = uuid4().hex
        value = {**value, "revision": rev}
        c.execute(
            "INSERT OR REPLACE INTO infra_profiles VALUES(?,?,?,?,?,?)",
            (
                *db.scope(),
                name,
                rev,
                agents.seal(c, envelope("profile", name, rev), value),
            ),
        )
        return value


def decode(c, row):
    require(row, "Evidence unavailable in this project on this machine.")
    item = agents.unseal(c, envelope("report", row["run"]), row["sealed"])
    item["consumed"] = row["consumed"]
    return item


def read(rid, c=None):
    if c is None:
        with store.db() as conn:
            return read(rid, conn)
    store.check_scope(c)
    row = c.execute(
        "SELECT * FROM infra_reports WHERE run=? AND owner=? AND project=? AND machine=?",
        (rid, *db.scope()),
    ).fetchone()
    return decode(c, row)


def public(item):
    return {k: v for k, v in item.items() if k != "private"}


def summary(item):
    data = item.get("data", {})
    stats = []
    for k, v in data.items():
        if k in {
            "cpu_percent",
            "memory_available",
            "storage_free",
            "version",
            "Containers",
            "Images",
            "quick_check",
            "authenticated",
            "bytes",
        }:
            if k in {"memory_available", "storage_free", "bytes"} and isinstance(
                v, (int, float)
            ):
                stats.append(
                    f"{k.replace('_', ' ').capitalize()} {v / 1073741824:.2f} GiB"
                )
            elif k == "cpu_percent":
                stats.append(f"CPU {v}%")
            else:
                stats.append(f"{k} {v}")
        elif isinstance(v, list) and k != "lines":
            stats.append(f"{len(v)} {k}")
    return dict(
        sample=" · ".join(stats),
        **pick(
            item,
            "run time machine project profile provider revision environment operation kind outcome resource option file impact commit artifact failure consumed plan expires rollback",
        ),
    )


def history(c):
    rows = c.execute(
        "SELECT * FROM infra_reports WHERE owner=? AND project=? AND machine=? ORDER BY stamp DESC LIMIT 200",
        db.scope(),
    )
    return [summary(decode(c, r)) for r in rows]


def save(row):
    if not store.prefs().get("history", True):
        require(
            row["kind"] != "plan",
            "Enable local history to preserve reviewed deployment plans.",
        )
        return public(row)
    require(
        len(permissions._canonical(row)) <= 800000,
        "Report too large. Narrow the request.",
    )
    rid = row["run"]
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        c.execute(
            "INSERT INTO infra_reports VALUES(?,?,?,?,?,?,?,NULL)",
            (
                rid,
                *db.scope(),
                row["time"],
                row["kind"],
                agents.seal(c, envelope("report", rid), row),
            ),
        )
        c.execute(
            """DELETE FROM infra_reports WHERE run IN
        (SELECT run FROM infra_reports WHERE owner=? AND project=? AND machine=? ORDER BY stamp DESC LIMIT -1 OFFSET 250)""",
            db.scope(),
        )
    return public(row)


def plan(rid, c=None):
    require(
        (store.profile(c) if c else store.prefs()).get("history", True),
        "Enable local history before applying a change.",
    )
    row = read(rid, c)
    require(
        row["kind"] == "plan"
        and row["outcome"] == "review"
        and not row["consumed"]
        and row["time"] <= time.time() < row["expires"],
        "Plan expired, consumed or unavailable. Review a new plan.",
    )
    return row


def consume(row, target):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        _, signed = active(c)
        require(signed == target, "Action target changed.")
        item = plan(row["run"], c)
        require(item == row, "Plan changed.")
        if row["profile"] != "Local":
            require(
                profiles(c).get(row["profile"], {}).get("revision") == row["revision"],
                "Profile revoked or changed.",
            )
        updated = c.execute(
            "UPDATE infra_reports SET consumed=? WHERE run=? AND consumed IS NULL",
            (permissions.active_run.get(), row["run"]),
        )
        require(updated.rowcount == 1, "Plan already consumed.")


def destination(c, v):
    row = read(v["report"], c)
    k = knowledge._collection(c, v["collection"])
    return f"{row['provider']} {row['operation']} {row['run']} → {k['name']} {k['id']} r{k['revision']}"


def publish(v):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        run, target = active(c)
        require(target == destination(c, v), "Destination changed.")
        row = read(v["report"], c)
        # Never index log text, config, credentials, endpoints, tags or provider payloads.
        data = pick(
            row,
            "run time machine project provider operation kind commit artifact outcome plan",
        )
        data["operation"] = "infrastructure-" + row["kind"]
        data["action"] = row["operation"]
        return lab.index_snapshot(
            c,
            run,
            v["report"],
            v["collection"],
            data,
            permissions.security_namespace() + "/infrastructure",
        )
