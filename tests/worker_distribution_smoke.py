"""Run a packaged controller and two independent worker profiles on Windows loopback."""

import hashlib
import json
import os
import subprocess
import sys
import tarfile
import tempfile
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pascal import permissions

DIST = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist")).resolve()


def run(base):
    os.environ["PASCAL_DATA_DIR"] = str(base / "controller")
    os.environ.pop("PYTHONPATH", None)
    for folder in ("PASCAL", "PASCAL-Worker"):
        with zipfile.ZipFile(DIST / (folder + "-Windows-x64.zip")) as z:
            assert z.testzip() is None
            z.extractall(base)
    with tarfile.open(DIST / "PASCAL-Worker-Linux-source.tar.gz") as archive:
        archive.extractall(base / "source", filter="data")
    ctl = [base / "PASCAL/pascal.exe"]
    worker = [base / "PASCAL-Worker/pascal-worker.exe"]
    src = base / "source/PASCAL-Worker"
    assert not (src / "pascal/desktop.py").exists()
    assert not (src / "pascal/native.py").exists()

    def call(command, *args, data="", expected=0, **opts):
        proc = subprocess.run(
            [*command, *args],
            input=data,
            capture_output=True,
            text=True,
            timeout=50,
            **opts,
        )
        assert proc.returncode == expected, (args[0], proc.returncode, proc.stderr)
        return proc.stderr if expected else proc.stdout

    def machines(*args):
        return call(ctl, "machines", *args, cwd=base)

    def stop(proc):
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=15)

    with ExitStack() as stack:
        listener = subprocess.Popen(
            [*ctl, "machines", "serve", "127.0.0.1", "0"],
            cwd=base,
            stdout=subprocess.PIPE,
            text=True,
        )
        stack.callback(stop, listener)
        assert json.loads(listener.stdout.readline())["listening"]
        peers = []
        for name, command, folder in (
            ("Native", worker, base),
            ("Source", [sys.executable, "-m", "pascal.worker"], src),
        ):
            opts = dict(
                cwd=folder, env={**os.environ, "PASCAL_WORKER_HOME": str(base / name)}
            )
            version = call(command, "--version", **opts).strip()
            assert json.loads(call(command, "status", **opts))["version"] == version
            pending = json.loads(
                call(command, "enroll", "--name", name, data=machines("invite"), **opts)
            )
            mid = machines("approve", pending["ticket"], pending["fingerprint"]).strip()
            assert json.loads(call(command, "finish", **opts))["machine"] == mid
            call(command, "allow", "hash.text", **opts)
            machines("configure", json.dumps({"id": mid, "heartbeat": 1}))
            machines("grant", json.dumps({"id": mid, "operations": ["hash.text"]}))
            proc = subprocess.Popen(
                [*command, "run"], stdout=subprocess.DEVNULL, **opts
            )
            stack.callback(stop, proc)
            peers.append((mid, name))
        limit = time.monotonic() + 30
        while time.monotonic() < limit:
            rows = json.loads(machines("list"))
            if len(rows) == 2 and all(row["usable"] == ["hash.text"] for row in rows):
                break
        else:
            raise AssertionError("Both workers must be available")
        assert len({r["cert"] for r in rows}) == 2
        reviewer = permissions.Reviewer("CLI")
        commands = []
        for mid, label in peers:
            args = [
                "remote.run",
                "--machine",
                mid,
                "--operation",
                "hash.text",
                "--resource",
                label,
            ]
            approval = json.loads(call(ctl, *args, expected=3, cwd=base))["approval_id"]
            view = reviewer.inspect(approval)
            assert mid in view["target"] and view["arguments"]["resource"] == label
            reviewer.decide(approval, "approved", view["review_token"])
            commands.append([*args, "--approval-id", approval])

        with ThreadPoolExecutor(max_workers=2) as pool:
            outputs = list(
                pool.map(lambda args: json.loads(call(ctl, *args, cwd=base)), commands)
            )
        assert (
            len({r["execution"] for r in outputs})
            == len({r["worker_run"] for r in outputs})
            == 2
        )
        for (mid, label), result in zip(peers, outputs, strict=True):
            assert result["machine"] == mid
            assert result["evidence"] == hashlib.sha256(label.encode()).hexdigest()
            assert (
                json.loads(machines("run", result["execution"]))["phase"] == "completed"
            )
        machines("revoke", peers[0][0])
        assert json.loads(machines("show", peers[0][0]))["status"] == "revoked"
        assert json.loads(machines("show", peers[1][0]))["usable"] == ["hash.text"]
        machines("revoke", peers[1][0])
        print(
            "Extracted CLI listener, native and source workers on Windows loopback, two fingerprints, independent reviews, concurrent digests, linked evidence and selective revocation passed."
        )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder))
