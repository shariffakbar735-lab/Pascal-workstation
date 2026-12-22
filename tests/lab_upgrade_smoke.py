"""Optional cross-release qualification using two real portable distributions."""

import argparse
import json
import os
import sqlite3
import subprocess
import tempfile
import time
from contextlib import closing
from pathlib import Path


def check(previous, current, tmp, start, end):
    env = {
        **os.environ,
        "PASCAL_DATA_DIR": str(tmp / "controller"),
        "PASCAL_WORKER_HOME": str(tmp / "worker"),
    }

    def call(exe, *args, data=""):
        r = subprocess.run(
            [exe, *args],
            env=env,
            input=data,
            text=True,
            capture_output=True,
            timeout=30,
        )
        assert r.returncode == 0, (args[0], r.stderr)
        return r.stdout.strip()

    def snapshot(scope, version):
        with closing(sqlite3.connect(tmp / scope / "workstation.sqlite3")) as db:
            assert db.execute("pragma user_version").fetchone()[0] == version
            assert db.execute("pragma integrity_check").fetchone()[0] == "ok"
            assert not db.execute("pragma foreign_key_check").fetchall()
            return {
                table: [tuple(r) for r in db.execute("select * from " + table)]
                for (table,) in db.execute(
                    "select name from sqlite_master where type='table' and name like 'rm_%'"
                )
            }

    cli = previous / "PASCAL/pascal.exe"
    worker = previous / "PASCAL-Worker/pascal-worker.exe"

    def machines(*args):
        return call(cli, "machines", *args)

    def listener(port):
        return subprocess.Popen(
            [cli, "machines", "serve", "127.0.0.1", str(port)],
            env=env,
            stdout=subprocess.PIPE,
            text=True,
        )

    def stop(proc):
        if proc.poll() is None:
            proc.terminate()
        proc.wait(timeout=15)

    old = listener(0)
    try:
        port = json.loads(old.stdout.readline())["address"][1]
        pending = json.loads(
            call(worker, "enroll", "--name", "Upgrade fixture", data=machines("invite"))
        )
        mid = machines("approve", pending["ticket"], pending["fingerprint"])
        identity = json.loads(call(worker, "finish"))
        assert identity["machine"] == mid
        call(worker, "allow", "system.info")
        machines("grant", json.dumps({"id": mid, "operations": ["system.info"]}))
    finally:
        stop(old)

    before = [snapshot(scope, start) for scope in ("controller", "worker")]
    cli = current / "PASCAL/pascal.exe"
    worker = current / "PASCAL-Worker/pascal-worker.exe"
    for _ in range(2):
        row = json.loads(machines("show", mid))
        assert row["cert"] == identity["certificate"]
        assert json.loads(call(worker, "status"))["machine"] == mid
    assert before == [snapshot(scope, end) for scope in ("controller", "worker")]
    new = listener(port)
    try:
        assert json.loads(new.stdout.readline())["listening"]
        child = subprocess.Popen([worker, "run"], env=env, stdout=subprocess.DEVNULL)
        try:
            until = time.monotonic() + 30
            while time.monotonic() < until:
                row = json.loads(machines("show", mid))
                if row["status"] == "connected" and row["usable"] == ["system.info"]:
                    break
            else:
                raise AssertionError("Upgraded worker did not authenticate")
            assert row["cert"] == identity["certificate"]
            machines("revoke", mid)
        finally:
            stop(child)
    finally:
        stop(new)
    print(
        f"Schema {start} to {end} upgrade passed. Real enrollment, both profiles, all rm_ tables, two reopens, same-key TLS reconnect, scoped grant and revocation."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--from-schema", type=int, default=7)
    parser.add_argument("--to-schema", type=int, default=8)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        check(
            args.previous.resolve(),
            args.current.resolve(),
            Path(temp),
            args.from_schema,
            args.to_schema,
        )
