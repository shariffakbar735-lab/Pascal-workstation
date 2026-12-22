"""Compare the complete schema 10 snapshot with a twice-launched portable schema 12 CLI."""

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


def verify(previous, current, tmp, start=10):
    env = {
        **os.environ,
        "PASCAL_DATA_DIR": str(tmp / "data"),
        "USERPROFILE": str(tmp),
        "HOME": str(tmp),
    }
    os.environ["PASCAL_DATA_DIR"] = env["PASCAL_DATA_DIR"]
    old = previous / "PASCAL/pascal.exe"

    def call(*args, expected=0):
        done = subprocess.run(
            [cli, *args], cwd=tmp, env=env, timeout=45, capture_output=True, text=True
        )
        assert done.returncode == expected, (args[0], done.stderr[:280])
        return json.loads(done.stderr if expected else done.stdout)

    cli = old
    project = tmp / "demo"
    project.mkdir()
    (project / "config.yaml").write_bytes(b"workers: 2\r\n")
    pid = call("projects", "create", "Deployment fixture", str(project))["id"]
    projects.configure(pid, dict(network=True, modifications=True))

    def scoped(*args, **kw):
        return call("--project", pid, *args, **kw)

    reviewer = permissions.Reviewer("CLI")

    def approve(*args):
        aid = scoped(*args, expected=3)["approval_id"]
        with projects.use(pid):
            view = reviewer.inspect(aid)
            assert view["tool_id"] == args[0]
            reviewer.decide(aid, "approved", view["review_token"])
        return scoped(*args, "--approval-id", aid)

    cfg = dict(driver="SQLite", path="data.db", access="Read and write")
    approve(
        "dev.profile",
        "--kind",
        "Database",
        "--name",
        "sample",
        "--data",
        json.dumps(cfg),
    )
    approve(
        "dev.write", "--profile", "sample", "--sql", "CREATE TABLE example(id INTEGER)"
    )

    def snapshot(c):
        return {
            t: [tuple(r) for r in c.execute('SELECT * FROM "' + t + '"')]
            for t in tables
        }

    fault = "infra_history" if start == 10 else "studio_triggers"
    additions = (
        ("infra_profiles", "infra_reports")
        if start == 10
        else ("studio_versions", "studio_receipts")
    )
    if start == 11:
        approve("infra.inspect", "--action", "Health")
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == start
        tables = [
            r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        ]
        before = snapshot(c)
        assert before["dev_profiles"] and before["dev_reports"]
        if start == 11:
            assert before["infra_reports"]
        c.execute("CREATE TABLE " + fault + "(conflict TEXT)")
    try:
        store.initialize()
    except sqlite3.OperationalError as exc:
        assert fault in str(exc)
    else:
        raise AssertionError("Injected schema error failed to stop migration")
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[
            0
        ] == start and before == snapshot(c)
        assert not c.execute(
            "SELECT 1 FROM sqlite_master WHERE name in (?,?)", additions
        ).fetchone()
        c.execute("DROP TABLE " + fault)
    with zipfile.ZipFile(current / "PASCAL-Windows-x64.zip") as z:
        assert z.testzip() is None
        z.extractall(tmp)
    cli = tmp / "PASCAL/pascal.exe"
    for _ in range(2):
        subprocess.run(
            [cli, "--version"],
            env=env,
            cwd=tmp,
            timeout=30,
            capture_output=True,
            check=True,
        )
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[
            0
        ] == 12 and before == snapshot(c)
        assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
    print(
        f"Schema {start} fault rollback and two extracted schema 12 launches preserved",
        len(tables),
        "tables, dev profile and reports. SQLite integrity and foreign keys passed.",
        flush=True,
    )
    home = scoped("infra.home")
    assert home["databases"] == ["sample"]
    assert all(home["providers"][k]["installed"] for k in ("AWS", "SSH", "Database"))
    approve(
        "infra.profile",
        "--name",
        "fixture",
        "--environment",
        "Lab",
        "--provider",
        "Database",
        "--settings",
        '{"database":"sample"}',
    )
    row = approve(
        "infra.inspect", "--action", "Schema inventory", "--profile", "fixture"
    )
    assert "example" in str(row["data"])
    assert scoped("infra.report", "--report", row["run"])["data"] == row["data"]
    plan = approve(
        "infra.plan",
        "--action",
        "Save configuration",
        "--file",
        "config.yaml",
        "--text",
        "workers: 3",
    )
    assert (project / "config.yaml").read_bytes() == b"workers: 2\r\n"
    result = approve(
        "infra.apply", "--report", plan["run"], "--confirm", plan["confirmation"]
    )
    assert (project / "config.yaml").read_bytes() == b"workers: 3"
    assert scoped("infra.report", "--report", plan["run"])["consumed"] == result["run"]
    assert not call("infra.home")["history"]
    print(
        "Extracted CLI preserved project scope, used old SQLite profile, approved inspection, config preview, exact apply and persistent plan consumption."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--from-schema", type=int, choices=[10, 11], default=10)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        verify(
            args.previous.resolve(),
            args.current.resolve(),
            Path(folder),
            args.from_schema,
        )
