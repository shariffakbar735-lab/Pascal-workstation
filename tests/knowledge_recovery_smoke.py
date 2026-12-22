"""Independent crash and restart qualification with a disposable Git project."""

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from test_knowledge import pdf

from pascal import projects, store
from pascal.desktop import Desktop


def qualify():
    dist = Path(__file__).resolve().parents[1] / "dist"
    executable = Path(os.environ.get("PASCAL_DIST_DIR", dist)) / "PASCAL/pascal.exe"
    with tempfile.TemporaryDirectory() as temp:
        os.environ["PASCAL_DATA_DIR"] = str(Path(temp) / "state")
        repo = Path(temp) / "repo"
        repo.mkdir()
        subprocess.run(["git", "init", "--quiet", str(repo)], check=True)
        (repo / ".gitignore").write_text("omit.txt\n")
        (repo / "omit.txt").write_text("exclusionmarker")
        (repo / "report.pdf").write_bytes(pdf())
        for n in range(180):
            (repo / f"file{n}.md").write_text(f"# Chapter {n}\ncrashmarker {n}")
        app = Desktop()
        try:
            pid = projects.register("Crash fixture", str(repo), dict(repository="."))[
                "id"
            ]
            app.dispatch("project_switch", dict(id=pid))

            def kb(action, **data):
                return app.dispatch("knowledge", dict(action=action, **data))

            kid = kb("collection", name="Guide")
            sid = kb("register", collection=kid, kind="Git", location=".")
        finally:
            app.close()
        command = [executable, "--project", pid, "knowledge.sync", "--source", sid]
        child = subprocess.Popen(
            command, stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        try:
            deadline = time.monotonic() + 30
            while child.poll() is None and time.monotonic() < deadline:
                with store.db() as c:
                    source = c.execute(
                        "SELECT status,run FROM kb_sources WHERE id=?", (sid,)
                    ).fetchone()
                if source["status"] == "processing":
                    child.terminate()
                    child.wait(timeout=10)
                    break
                time.sleep(0.012)
            else:
                raise AssertionError("No active publishing window observed")
        finally:
            if child.poll() is None:
                child.terminate()
                child.wait(timeout=10)
        app = Desktop()
        try:
            app.dispatch("project_switch", dict(id=pid))
            recovered = kb("inspect", id=sid)
            assert recovered["paused"] and recovered["status"] == "outdated", recovered[
                "status"
            ]
            assert not recovered["documents"]
            with store.db() as c:
                assert (
                    c.execute(
                        "SELECT state FROM runs WHERE run_id=?", (source["run"],)
                    ).fetchone()[0]
                    == "interrupted"
                )
            kb("configure", id=sid, revision=1, paused=False)
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=120
            )
            assert result.returncode == 0, result.stderr
            assert len(kb("inspect", id=sid)["documents"]) == 181
            assert kb("check")["consistent"]

            def hits(text):
                return app.dispatch(
                    "run", dict(id="knowledge.search", args={"text": text})
                )["results"]

            assert hits("Appendices")[0]["reference"]["page"] == 2
            assert not hits("exclusionmarker") and hits("crashmarker")
            print(
                "Packaged sync interrupted during processing. Restart recorded interruption, paused the source and exposed zero partial files. Manual resume indexed 181 files, excluded the Git-ignored file and cited PDF page 2."
            )
        finally:
            app.close()


if __name__ == "__main__":
    qualify()
