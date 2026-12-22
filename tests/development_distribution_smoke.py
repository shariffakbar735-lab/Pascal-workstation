"""Verify schema 9 rollback, old evidence, and real extracted workstation tools."""

import argparse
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
from pascal import permissions, projects, store


def verify(previous, current, tmp):
    os.environ["PASCAL_DATA_DIR"] = str(tmp / "profile")
    cli = previous / "PASCAL/pascal.exe"

    def call(*argv, expected=0):
        result = subprocess.run(
            [cli, *argv], cwd=tmp, timeout=60, capture_output=True, text=True
        )
        assert result.returncode == expected, (argv[0], result.stderr[:300])
        return json.loads(result.stderr if expected else result.stdout)

    project = tmp / "demo"
    project.mkdir()
    (project / "sample.py").write_text("print(6*7)\n")
    pid = call("projects", "create", "Workbench fixture", str(project))["id"]
    net = call("lab.subnet", "--address", "192.0.2.5/24")["report"]
    assessment = call(
        "security.assess", "--package", "requests", "--version", "2.31.0"
    )["report"]
    assert assessment["findings"]

    def snapshot(c):
        return {
            t: [tuple(r) for r in c.execute('SELECT * FROM "' + t + '"')]
            for t in tables
        }

    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 9
        tables = [
            r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        ]
        before = snapshot(c)
        assert (
            before["network_reports"]
            and before["security_findings"]
            and before["projects"]
        )
        c.execute("CREATE TABLE dev_history(fault TEXT)")
    try:
        store.initialize()
    except sqlite3.OperationalError as error:
        assert "dev_history" in str(error)
    else:
        raise AssertionError("Fault injection did not stop migration")
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 9
        assert snapshot(c) == before
        assert not c.execute(
            "SELECT 1 FROM sqlite_master WHERE name IN ('dev_profiles','dev_reports')"
        ).fetchone()
        c.execute("DROP TABLE dev_history")
    with zipfile.ZipFile(current / "PASCAL-Windows-x64.zip") as archive:
        assert archive.testzip() is None
        archive.extractall(tmp)
    cli = tmp / "PASCAL/pascal.exe"
    for _ in range(2):
        subprocess.run(
            [cli, "--version"], cwd=tmp, capture_output=True, timeout=20, check=True
        )
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 12
        assert snapshot(c) == before
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
        assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
    print(
        "Phase 8 CLI fixture, rollback and double packaged startup preserved",
        len(tables),
        "tables. Integrity and foreign keys passed.",
    )
    assert call("lab.report", "--report", net["run"]) == net
    assert call("security.report", "--report", assessment["run"]) == assessment
    projects.configure(pid, dict(modifications=True, network=True))

    def scoped(*args, **kw):
        return call("--project", pid, *args, **kw)

    reviewer = permissions.Reviewer("CLI")

    def approve(*argv):
        aid = scoped(*argv, expected=3)["approval_id"]
        with projects.use(pid):
            view = reviewer.inspect(aid)
            assert view["tool_id"] == argv[0]
            reviewer.decide(aid, "approved", view["review_token"])
        return scoped(*argv, "--approval-id", aid)

    assert scoped("dev.open", "sample.py")["language"] == "Python"
    out = approve("dev.run", "--recipe", "Python run", "--source", "sample.py")
    assert out["stdout"].strip() == "42"
    assert scoped("dev.report", out["report"]["run"]) == out["report"]
    sql_profile = json.dumps(
        dict(driver="SQLite", path="demo.sqlite", access="Read and write")
    )
    approve(
        "dev.profile", "--kind", "Database", "--name", "test", "--data", sql_profile
    )
    approve("dev.write", "--profile", "test", "--sql", "CREATE TABLE demo (n INTEGER)")
    assert (
        approve(
            "dev.query", "--profile", "test", "--view", "Columns", "--table", "demo"
        )["rows"][0][1]
        == "n"
    )
    print(
        "Extracted CLI read previous lab and security reports, opened source, ran approved Python, reopened sealed output and used SQLite across launches."
    )


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--previous", type=Path, required=True)
    args.add_argument("--current", type=Path, required=True)
    opts = args.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        verify(opts.previous.resolve(), opts.current.resolve(), Path(temp))
