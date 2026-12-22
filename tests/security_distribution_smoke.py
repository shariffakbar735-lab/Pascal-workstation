"""Cross-release preservation and extracted CLI checks with disposable profiles only."""

import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pascal import permissions, store


def verify(previous, current, folder, live):
    os.environ["PASCAL_DATA_DIR"] = str(folder / "profile")

    def run(exe, *args, expected=0):
        result = subprocess.run(
            [exe, *args], cwd=folder, timeout=40, capture_output=True, text=True
        )
        assert result.returncode == expected, (args[0], result.stderr[:240])
        return json.loads(result.stderr if expected else result.stdout)

    old = previous / "PASCAL/pascal.exe"
    network = run(old, "lab.subnet", "--address", "192.0.2.5/24")["report"]

    def snapshot(c):
        return {
            name: [tuple(r) for r in c.execute('SELECT * FROM "' + name + '"')]
            for name in tables
        }

    with store.db() as c:
        assert c.execute("pragma user_version").fetchone()[0] == 8
        tables = [
            r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        ]
        before = snapshot(c)
        assert before["network_reports"]
        c.execute("CREATE TABLE security_scope(fault TEXT)")
    try:
        store.initialize()
    except sqlite3.OperationalError as error:
        assert "security_scope" in str(error)
    else:
        raise AssertionError("Migration fault did not fire")
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 8
        assert snapshot(c) == before
        assert not c.execute(
            "SELECT 1 FROM sqlite_master WHERE name='security_assessments'"
        ).fetchone()
        c.execute("DROP TABLE security_scope")
    for _ in range(2):
        store.initialize()
    with store.db() as c:
        assert c.execute("pragma user_version").fetchone()[0] == 12
        assert snapshot(c) == before
        assert not c.execute("pragma foreign_key_check").fetchall()
        assert c.execute("pragma integrity_check").fetchone()[0] == "ok"
    print(
        "Real schema 8 CLI fixture, rollback, two reopens,",
        len(tables),
        "tables preserved, SQLite integrity and foreign keys passed.",
    )
    with zipfile.ZipFile(current / "PASCAL-Windows-x64.zip") as archive:
        assert archive.testzip() is None
        archive.extractall(folder)
    cli = folder / "PASCAL/pascal.exe"

    def call(*args, expected=0):
        return run(cli, *args, expected=expected)

    assert call("lab.report", "--report", network["run"]) == network
    reviewer = permissions.Reviewer("CLI")

    def approve(*args):
        aid = call(*args, expected=3)["approval_id"]
        view = reviewer.inspect(aid)
        assert view["tool_id"] == args[0]
        reviewer.decide(aid, "approved", view["review_token"])
        return call(*args, "--approval-id", aid)

    r = call("security.assess", "--package", "requests", "--version", "2.31.0")[
        "report"
    ]
    assert "CVE-2024-35195" in r["findings"][0]["advisories"]
    assert call("security.report", "--report", r["run"]) == r
    sample = folder / "requirements.txt"
    data = b"requests==2.31.0\n"
    sample.write_bytes(data)
    report = approve("security.files", "--path", str(sample))["report"]
    assert (
        report["evidence"]["manifest"][0]["sha256"] == hashlib.sha256(data).hexdigest()
    )
    inventory = approve("security.dependencies", "--path", str(sample))["report"]
    assert inventory["findings"][0]["advisories"] == r["findings"][0]["advisories"]
    assert sample.read_bytes() == data
    print(
        "Extracted Windows CLI, retained Phase 7 diagnostic, scoped advisory readback, one-use approvals, file hash and dependency inventory passed."
    )
    if live:
        audit = approve("security.audit")["report"]["evidence"]
        print(
            "Windows audit groups available",
            sorted(audit["settings"]),
            "unavailable",
            audit["unavailable"],
        )
        result = approve(
            "security.osv", "--package", "requests", "--version", "2.31.0"
        )["report"]["evidence"]
        print(
            "Live OSV requests 2.31.0",
            result["advisories"],
            "matches, partial",
            result["partial"],
            "retrieved",
            result["retrieved"],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Also check local Windows audit and submit the public PyPI requests 2.31.0 coordinate to OSV.",
    )
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as base:
        verify(args.previous.resolve(), args.current.resolve(), Path(base), args.live)
