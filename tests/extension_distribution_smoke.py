"""Exercise a Phase 11.1 database and approved plugin tools in the released ZIP."""

import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist"))
sys.path.insert(0, str(ROOT))


def verify(tmp):
    os.environ.update(
        PASCAL_DATA_DIR=str(tmp / "data"), USERPROFILE=str(tmp), HOME=str(tmp)
    )
    from pascal import permissions, store

    exe = ROOT / "dist/Phase-11.1/PASCAL/pascal.exe"

    def invoke(*args, code=0):
        result = subprocess.run(
            [exe, *args], cwd=tmp, timeout=90, text=True, capture_output=True
        )
        assert result.returncode == code, (
            args[0],
            result.returncode,
            result.stderr[:240],
        )
        return result.stderr if code else result.stdout

    project = tmp / "test-project"
    project.mkdir()
    pid = json.loads(invoke("projects", "create", "Archive fixture", str(project)))[
        "id"
    ]
    invoke("hash.text", "--text", "before upgrade")
    store.save("workflow", "Keep this workflow", [])
    store.save("plugin", "Keep this recipe", {"steps": []})

    def rows(c, table):
        return set(map(tuple, c.execute('SELECT * FROM "' + table + '"')))

    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 12
        tables = [
            r[0]
            for r in c.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            )
        ]
        assert "extension_state" not in tables
        before = {t: rows(c, t) for t in tables}
        assert before["projects"] and before["runs"]
        c.execute("CREATE TABLE extension_events(fault)")

    with zipfile.ZipFile(DIST / "PASCAL-Windows-x64.zip") as z:
        z.extractall(tmp)
    exe = tmp / "PASCAL/pascal.exe"
    fail = subprocess.run(
        [exe, "plugins.list"], cwd=tmp, capture_output=True, text=True, timeout=90
    )
    assert fail.returncode and "extension_events" in fail.stderr, fail.stderr[:350]
    with store.db() as c:
        assert not c.execute(
            "SELECT 1 FROM sqlite_master WHERE name IN ('extension_state','extension_schema')"
        ).fetchone()
        assert all(rows(c, t) == saved for t, saved in before.items())
        c.execute("DROP TABLE extension_events")
    print("Packaged migration fault rolled back, preserving all previous tables.")
    for _ in range(2):
        assert json.loads(invoke("plugins.list")) == {"revision": 0, "installed": []}
    with store.db() as c:
        assert c.execute("PRAGMA user_version").fetchone()[0] == 12
        assert c.execute("SELECT version FROM extension_schema").fetchone()[0] == 1
        assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
        for t, saved in before.items():
            assert saved <= rows(c, t), t
    print(
        f"Archived 11.1 to extracted release, repeated startup, {len(tables)} application tables preserved."
    )
    reviewer = permissions.Reviewer("CLI")

    def approve(*args):
        aid = json.loads(invoke(*args, code=3))["approval_id"]
        view = reviewer.inspect(aid)
        assert view["tool_id"] == args[0]
        reviewer.decide(aid, "approved", view["review_token"])
        return json.loads(invoke(*args, "--approval-id", aid))

    def change(action, rev, **data):
        result = approve(
            "plugins.change",
            "--action",
            action,
            "--revision",
            str(rev),
            "--data",
            json.dumps(data),
        )
        assert result["revision"] == rev + 1

    packages = approve(
        "plugins.discover", "--location", str(exe.parent / "pascal_sdk/examples")
    )["packages"]
    assert len(packages) == 12 and all(p["trust"] == "Official" for p in packages)
    m = next(p["manifest"] for p in packages if p["manifest"]["id"] == "clean-lines")
    change("install", 0, manifest=m)
    assert json.loads(invoke("plugins.list"))["installed"][0]["grants"] == []
    change("enable", 1, id=m["id"], acknowledge=True, grants=m["permissions"])
    assert json.loads(invoke("--project", pid, "plugins.list"))["installed"] == []
    tid = "ext.clean-lines.clean.v1"
    assert invoke(tid, "--text", "  alpha\nbeta\nalpha  ").strip() == "alpha\nbeta"
    change("disable", 2, id=m["id"])
    denied = subprocess.run(
        [exe, tid, "--text", "probe"], cwd=tmp, capture_output=True, timeout=90
    )
    assert denied.returncode
    with store.db() as c:
        assert "execute" in {
            row[0] for row in c.execute("SELECT event FROM extension_events")
        }
    print(
        "PASS 12 official packages, scoped review, install, enable, project isolation, CLI output, log and withdrawal."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        verify(Path(directory))
