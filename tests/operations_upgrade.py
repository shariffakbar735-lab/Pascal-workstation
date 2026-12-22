"""Upgrade a disposable profile created by the preserved Phase 14 packaged CLI."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    from pascal import snapshots

    old = ROOT / "dist/Phase-14/PASCAL/pascal.exe"
    new = (
        Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist/Phase-15-16"))
        / "PASCAL/pascal.exe"
    )
    with tempfile.TemporaryDirectory() as tmp:
        profile = Path(tmp) / "profile"
        os.environ["PASCAL_DATA_DIR"] = str(profile)
        project = Path(tmp) / "project"
        project.mkdir()

        def invoke(exe, *argv):
            p = subprocess.run([exe, *argv], capture_output=True, text=True, timeout=45)
            assert p.returncode == 0, p.stderr
            return p.stdout

        pid = json.loads(invoke(old, "projects", "create", "Preserved", str(project)))[
            "id"
        ]
        invoke(old, "--project", pid, "hash.text", "--text", "migration marker")
        agent_ids = [a["id"] for a in json.loads(invoke(old, "agents", "list"))]
        with closing(sqlite3.connect(profile / "workstation.sqlite3")) as c:
            old_run = c.execute(
                "SELECT run_id FROM runs WHERE project_id=? AND tool_id='hash.text'",
                (pid,),
            ).fetchone()[0]
            assert not c.execute(
                "SELECT 1 FROM sqlite_master WHERE name='op_schema'"
            ).fetchone()
        upgraded = json.loads(invoke(new, "--project", pid, "ops.inspect"))
        assert any(r["id"] == old_run for r in upgraded["logs"])
        assert [a["id"] for a in json.loads(invoke(new, "agents", "list"))] == agent_ids
        files = snapshots.inventory()
        assert len(files) == 1 and files[0]["id"].startswith("migration-")
        name = files[0]["id"]
        info = snapshots.preview(name)
        assert info["verified"] and info["schema"] == 12
        with closing(sqlite3.connect(":memory:")) as c:
            c.deserialize(snapshots.unpack(name)[1])
            assert not c.execute(
                "SELECT 1 FROM sqlite_master WHERE name='op_schema'"
            ).fetchone()
            assert (
                c.execute("SELECT name FROM projects WHERE id=?", (pid,)).fetchone()[0]
                == "Preserved"
            )
        with closing(sqlite3.connect(profile / "workstation.sqlite3")) as c:
            assert c.execute("select version from op_schema").fetchone() == (1,)
            assert c.execute("PRAGMA integrity_check").fetchone() == ("ok",)
            assert not c.execute("PRAGMA foreign_key_check").fetchall()
        print(
            "PASS genuine packaged Phase 14 profile to packaged Operations, preserved agent IDs, project, execution ID, authenticated pre-change snapshot, one migration, integrity and foreign keys."
        )


if __name__ == "__main__":
    main()
