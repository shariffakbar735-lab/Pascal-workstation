"""Open a populated Phase 12 profile with the new CLI and desktop services."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist"))
sys.path.insert(0, str(ROOT))


def verify(tmp):
    os.environ.update(
        PASCAL_DATA_DIR=str(tmp / "data"), USERPROFILE=str(tmp), HOME=str(tmp)
    )
    from pascal import agents, knowledge, permissions, store
    from pascal.desktop import Desktop

    exe = ROOT / "dist/Phase-12/PASCAL/pascal.exe"

    def call(*args, code=0):
        result = subprocess.run(
            [exe, *args], cwd=tmp, timeout=90, text=True, capture_output=True
        )
        assert result.returncode == code, (
            args[0],
            result.returncode,
            result.stderr[:200],
        )
        return (result.stderr if code else result.stdout).strip()

    def change(action, rev, **data):
        args = (
            "plugins.change",
            "--action",
            action,
            "--revision",
            str(rev),
            "--data",
            json.dumps(data),
        )
        reviewer = permissions.Reviewer("CLI")
        aid = json.loads(call(*args, code=3))["approval_id"]
        view = reviewer.inspect(aid)
        assert view["tool_id"] == "plugins.change"
        reviewer.decide(aid, "approved", view["review_token"])
        assert json.loads(call(*args, "--approval-id", aid))["revision"] == rev + 1

    project = tmp / "previous-project"
    project.mkdir()
    pid = json.loads(call("projects", "create", "Previous", str(project)))["id"]
    path = exe.parent / "pascal_sdk/examples/clean-lines.pascal.json"
    m = json.loads(path.read_bytes())
    change("install", 0, manifest=m)
    change("enable", 1, id=m["id"], acknowledge=True, grants=m["permissions"])
    enabled = json.loads(call("plugins.list"))
    assert enabled["installed"] and enabled["revision"] == 2

    # Populate the archived schema using the unchanged profile and domain APIs.
    legacy = store.update_profile(
        {
            "level": "Advanced",
            "setup": True,
            "theme": "Classic dark",
            "sidebar": 245,
            "network": False,
        }
    )
    store.save(
        "workflow",
        "Retained workflow",
        [{"tool": "hash.text", "args": {"text": "saved"}}],
    )
    agents.manage("list", {})
    with store.db() as c:
        knowledge.save_collection(c, {"name": "Previous collection"})

    def snapshot():
        with store.db() as c:
            assert c.execute("PRAGMA user_version").fetchone()[0] == 12
            assert c.execute("SELECT version FROM extension_schema").fetchone()[0] == 1
            assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            assert not c.execute("PRAGMA foreign_key_check").fetchall()
            rows = {
                table: set(map(tuple, c.execute("SELECT * FROM " + table)))
                for table in (
                    "extension_state",
                    "projects",
                    "agents",
                    "agent_versions",
                    "kb_collections",
                    "authorization_state",
                )
            }
            rows["workflow"] = set(
                map(tuple, c.execute("SELECT * FROM docs WHERE kind='workflow'"))
            )
            assert all(rows.values())
            return rows

    before = snapshot()
    exe = DIST / "PASCAL/pascal.exe"
    assert json.loads(call("plugins.list")) == enabled
    for run in range(2):
        app = Desktop()
        try:
            prefs = app.dispatch("state", {})["prefs"]
            assert prefs["experience"] == "Advanced"
            assert all(prefs[k] == v for k, v in legacy.items())
            if not run:
                assert prefs["interface"] == "Classic Workstation"
                app.dispatch("prefs", {"interface": "Modern Workstation"})
                app.dispatch("pin_tool", {"tool": "ip.calculate", "pinned": True})
            else:
                assert prefs["interface"] == "Modern Workstation"
                assert "ip.calculate" in app.dispatch("state", {})["pins"]
        finally:
            app.close()
        after = snapshot()
        for table, rows in before.items():
            assert after[table] == rows, table
    # Opening a project intentionally advances its recent-use timestamp.
    assert json.loads(call("--project", pid, "plugins.list"))["installed"] == []
    assert (
        call("ext.clean-lines.clean.v1", "--text", "alpha\nalpha\nbeta")
        == "alpha\nbeta"
    )

    print(
        "PASS archived Phase 12 CLI to Phase 13 CLI, profile migration, two desktop service sessions, scoped plugin grants and execution."
    )
    print(
        "PASS projects, agents and versions, knowledge collection, permissions, workflow and extension state unchanged. SQLite integrity and foreign keys passed."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        verify(Path(tmp))
