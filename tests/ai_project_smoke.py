"""End to end packaged CLI and Python sample, with the direct reviewer in isolated state."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    from pascal import cli, engine, knowledge, permissions, projects, store

    assert cli
    bundle = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist")) / "PASCAL"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        os.environ["PASCAL_DATA_DIR"] = str(folder / "data")
        store.initialize()
        demo = folder / "project"
        shutil.copytree(bundle / "examples/ai_project", demo)
        pid = projects.register("Example", str(demo), dict(modifications=True))["id"]

        def invoke(action, *args, code=0):
            proc = subprocess.run(
                [
                    sys.executable,
                    str(demo / "run.py"),
                    pid,
                    action,
                    "--cli",
                    str(bundle / "pascal.exe"),
                    *args,
                ],
                text=True,
                capture_output=True,
                timeout=60,
            )
            if code is not None:
                assert proc.returncode == code, (proc.stdout, proc.stderr)
            return proc

        with projects.use(pid):
            kid = knowledge.manage("collection", dict(name="Documents"))
            sid = knowledge.manage(
                "register",
                dict(
                    collection=kid,
                    kind="Directory",
                    location=str(demo),
                    options=dict(extensions=["md"]),
                ),
            )
            engine.execute("knowledge.sync", dict(source=sid))
            assert json.loads(invoke("library").stdout)["versions"] == []
            pending = invoke("save", code=None)
            assert pending.returncode != 0
            reviewer = permissions.Reviewer("CLI")
            with store.db() as c:
                aid = c.execute(
                    "select approval_id from approvals where project_id=? and tool_id='experiment.save' and status='pending'",
                    (pid,),
                ).fetchone()[0]
            view = reviewer.inspect(aid)
            reviewer.decide(aid, "approved", view["review_token"])
            assert (
                json.loads(invoke("save", "--approval-id", aid).stdout)["version"] == 1
            )
            row = json.loads(invoke("evaluate").stdout)
            assert row["status"] == "Pass" and row["measurements"]["recall"] == 1, row
            assert "measurements" in json.loads(invoke("trace").stdout)
            print(
                "PASS packaged Python starter, CLI library, signed save, retrieval precision and recall, report."
            )

        # Use the public approval path for a second pass over the encrypted trial.
        def snapshot(action, **kwargs):
            values = dict(action=action, **kwargs)
            try:
                engine.execute("ops.backup", values)
            except permissions.PendingApproval as pending:
                approval = pending.approval_id
            else:
                raise AssertionError("Backup operation did not require review.")
            view = reviewer.inspect(approval)
            reviewer.decide(approval, "approved", view["review_token"])
            return engine.execute("ops.backup", values, approval_id=approval)

        name = snapshot("Create")["id"]
        preview = snapshot("Preview", snapshot=name)
        assert preview["records"]["ai_versions"] == 1
        staged = snapshot("Full", snapshot=name, token=preview["token"])
        assert staged["safety"]["verified"]
        restored = Path(staged["profile"])
        assert (restored / "restore.paused").exists()
        original = os.environ["PASCAL_DATA_DIR"]
        try:
            os.environ["PASCAL_DATA_DIR"] = str(restored)
            history = json.loads(invoke("library").stdout)
            assert len(history["history"]) == 1
            assert history["history"][0]["run"] == row["run"]
            with projects.use(pid):
                recovered = engine.execute("experiment.result", dict(run=row["run"]))
                assert recovered["references"] == row["references"]
            again = json.loads(invoke("evaluate").stdout)
            assert again["status"] == "Pass" and again["run"] != row["run"]
        finally:
            os.environ["PASCAL_DATA_DIR"] = original
        assert len(json.loads(invoke("library").stdout)["history"]) == 1
        print(
            "PASS approved staged restore, sealed dataset, citation history, new CLI trial and original profile isolation."
        )


if __name__ == "__main__":
    main()
