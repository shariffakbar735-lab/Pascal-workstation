"""Headless outbound worker. All tasks execute through engine.execute_prepared."""

import argparse
import json
import os
import platform
import shutil
import signal
import socket
import ssl
import sys
import threading
import time
from pathlib import Path
from uuid import uuid4

import psutil

from . import (
    VERSION,
    agents,
    engine,
    lifecycle,
    machines,
    permissions,
    projects,
    remote,
    store,
    transport,
    trust,
)
from . import host as host
from .trust import guard, ident


def read(c, name, default=None):
    row = c.execute("SELECT v FROM rm_worker WHERE k=?", (name,)).fetchone()
    return json.loads(row[0]) if row else default


def save(c, name, data):
    c.execute("INSERT OR REPLACE INTO rm_worker VALUES(?,?)", (name, json.dumps(data)))


def enrollment(invitation, label):
    guard(
        set(invitation) == {"id", "host", "port", "token", "expires", "ca"}
        and time.time() < invitation["expires"] <= time.time() + 420,
        "Invalid or expired invitation.",
    )
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        install = read(c, "install", uuid4().hex)
        old = read(c, "connection")
        if old:
            guard(
                old["ca"] == invitation["ca"],
                "Remove the previous identity before changing controller.",
            )
        save(c, "install", install)
    kid, key = trust.newkey()
    data = {k: invitation[k] for k in ("host", "port", "ca")}
    reply = transport.request(
        data,
        dict(
            action="enroll",
            name=machines.safe(label),
            install=install,
            csr=trust.csr(key, install),
            token=invitation["token"],
        ),
    )
    guard(
        reply["fingerprint"] == trust.public(key.public_key())
        and reply["ticket"] == invitation["id"]
    )
    with store.db() as c:
        save(c, "pending", {**data, "key": kid, **reply})
    return reply


def finish():
    with store.db() as c:
        data = read(c, "pending")
    guard(data, "Request enrollment first.")
    reply = transport.request(data, dict(action="ticket", ticket=data["ticket"]))
    guard(reply["state"] == "approved", "Enrollment " + reply["state"] + ".")
    cert = trust.load(reply["certificate"])
    cert.verify_directly_issued_by(trust.load(data["ca"]))
    guard(
        cert.subject == trust.name(ident(reply["mid"]))
        and trust.public(cert.public_key()) == data["fingerprint"]
    )
    data.update(machine=reply["mid"], certificate=reply["certificate"])
    trust.client(data)
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        save(c, "connection", data)
        save(c, "pending", None)
        save(c, "seq", 0)
        save(c, "allows", [])
    return {
        "machine": data["machine"],
        "certificate": trust.fingerprint(cert),
        "expires": cert.not_valid_after_utc.timestamp(),
    }


def mapping(pid, directory):
    ident(pid)
    guard(len(directory) > 0)
    with store.db() as c:
        existing = read(c, "mapping", {}).get(pid)
    if existing:
        guard(
            projects.root(projects.get(existing)) == Path(directory).resolve(),
            "Existing mapping differs. Unmap first.",
        )
        return existing
    local = projects.register("Worker " + pid, str(directory))["id"]
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        links = read(c, "mapping", {})
        guard(pid not in links and len(links) < 64)
        save(c, "mapping", {**links, pid: local})
    return local


def unmap(pid):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        links = read(c, "mapping", {})
        local = links.pop(ident(pid))
        save(c, "mapping", links)
        save(c, "allows", [x for x in read(c, "allows", []) if x[0] != pid])
    projects.change_status(local, "archive")
    projects.change_status(local, "remove", local)
    return True


def grant(pid, principal, ops):
    guard(principal == "operator" or ident(principal))
    guard(set(ops) <= set(machines.OPS) and (pid or "files.hash" not in ops))
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        guard(
            not pid or ident(pid) in read(c, "mapping", {}),
            "Map the controller project first.",
        )
        rows = [x for x in read(c, "allows", []) if x[:2] != [pid, principal]]
        rows.extend([pid, principal, op] for op in sorted(set(ops)))
        guard(len(rows) <= 128)
        save(c, "allows", rows)
    return True


def rights(c):
    projects_here = []
    for pid, local in read(c, "mapping", {}).items():
        try:
            projects.root(projects.get(local, c=c))
            projects_here.append(pid)
        except (ValueError, PermissionError, OSError):
            continue
    tools = {
        op: engine.REGISTRY[op].version
        for op in machines.OPS
        if op in engine.REGISTRY and op in engine.HANDLERS
    }
    return dict(
        tools=tools,
        projects=projects_here,
        allows=[
            a
            for a in read(c, "allows", [])
            if a[2] in tools and (not a[0] or a[0] in projects_here)
        ],
    )


def check(c, e):
    cfg = read(c, "connection")
    guard(
        cfg
        and cfg["machine"] == e["machine"]
        and trust.fingerprint(trust.load(cfg["certificate"])) == e["certificate"]
        and trust.load(cfg["certificate"]).not_valid_after_utc.timestamp() > time.time()
    )
    pid = e["project"]
    p = e["principal"]
    op = e["operation"]
    allowed = rights(c)
    guard(
        e["version"] == allowed["tools"].get(op) and [pid, p, op] in allowed["allows"],
        "Worker permission denied.",
    )
    local = read(c, "mapping", {}).get(pid, "")
    if pid:
        projects.root(projects.get(local, c=c))
    return local


def validate(c, e, certificate, signature):
    trust.verify(certificate, e, signature)
    guard(
        set(e)
        == {
            "protocol",
            "run",
            "machine",
            "certificate",
            "project",
            "principal",
            "task",
            "parent",
            "operation",
            "version",
            "resource",
            "args",
            "approval",
            "policy",
            "revision",
            "issued",
            "deadline",
        }
    )
    guard(e["protocol"] == 1 and type(e["revision"]) is int and e["revision"] > 0)
    for k in ("run", "machine", "approval"):
        ident(e[k])
    if e["project"]:
        ident(e["project"])
    if e["parent"]:
        ident(e["parent"])
    if e["principal"] != "operator":
        ident(e["principal"])
        ident(e["task"])
        ident(e["parent"])
    else:
        guard(not e["task"])
    guard(
        isinstance(e["policy"], str)
        and e["policy"]
        and e["issued"] - 30 <= time.time() < e["deadline"] <= e["issued"] + 300.1
    )
    guard(e["args"] == remote.arguments(e["operation"], e["resource"], e["project"]))
    guard(
        not c.execute(
            "SELECT 1 FROM rm_receipts WHERE run=? OR approval=?",
            (e["run"], e["approval"]),
        ).fetchone(),
        "Replay refused.",
    )
    return check(c, e)


def policy(caller, tool, values):
    e = permissions.worker_claim.get()
    guard(
        e
        and caller == permissions.Caller.local("Worker", e["run"])
        and tool == e["operation"]
        and time.time() < e["deadline"]
    )
    with store.db() as c:
        local = check(c, e)
        guard(local == store.scope.get())
        row = c.execute("SELECT * FROM rm_receipts WHERE run=?", (e["run"],)).fetchone()
        guard(
            row
            and row["phase"] == "running"
            and row["local_run"] == permissions.active_run.get()
        )
    expected = dict(e["args"])
    if tool == "files.hash":
        path = projects.resolve(expected["path"])
        guard(
            path.is_file() and path.stat().st_size <= 1024**3,
            "Choose a project file up to one GiB.",
        )
        expected["path"] = str(path)
        guard(str(projects.resolve(values["path"])) == str(path))
        values["path"] = str(path)
    guard(values == expected)


def state(c, rid, phase, value=None, local_run=None):
    c.execute(
        """UPDATE rm_receipts SET phase=?,local_run=coalesce(?,local_run),output=?,stamp=? WHERE run=?""",
        (
            phase,
            local_run,
            agents.seal(c, rid + "/worker", value) if value is not None else None,
            time.time(),
            rid,
        ),
    )


def recover():
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        for row in c.execute(
            "SELECT * FROM rm_receipts WHERE phase IN ('accepted','queued','running')"
        ).fetchall():
            if row["local_run"]:
                r = lifecycle._get(c, row["local_run"])
                guard(
                    r["state"] in lifecycle.FINAL or r["state"] == "recovery_required",
                    "Worker already running.",
                )
            state(c, row["run"], "lost" if row["phase"] == "running" else "cancelled")


def health(c, installed, update):
    memory = psutil.virtual_memory()
    return dict(
        os=platform.system(),
        os_version=platform.release().replace("+", "-"),
        architecture=platform.machine(),
        version=VERSION,
        installed=installed,
        cores=psutil.cpu_count() or 1,
        cpu=psutil.cpu_percent(),
        memory=memory.percent,
        free_mb=memory.available // 1048576,
        disk_mb=psutil.disk_usage(str(store.data_dir())).free // 1048576,
        active=int(bool(update and update["phase"] == "running")),
        queued=int(bool(update and update["phase"] in {"accepted", "queued"})),
        **rights(c),
    )


def receipt(c, mid):
    row = c.execute(
        "SELECT * FROM rm_receipts WHERE machine=? AND ack=0 ORDER BY stamp LIMIT 1",
        (mid,),
    ).fetchone()
    if not row:
        return None
    data = dict(run=row["run"], worker_run=row["local_run"] or "", phase=row["phase"])
    if row["phase"] == "completed":
        data["value"] = agents.unseal(c, row["run"] + "/worker", row["output"])
    if row["phase"] == "running":
        r = lifecycle._get(c, row["local_run"])
        data["progress"] = [r["progress"] or 0, r["total"] or 0, r["unit"] or "items"]
    return data


class Worker:
    def __init__(self):
        with store.db() as c:
            self.cfg = read(c, "connection")
            guard(self.cfg, "Complete enrollment first.")
        self.context = trust.client(self.cfg)
        self.pending = None
        self.thread = None
        self.refresh = True
        self.last_refresh = 0
        self.last_contact = 0
        self.heartbeat = 3
        self.connection = "connecting"

    def accept(self, reply):
        e = reply["task"]
        rid = ident(e["run"])
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            if c.execute("SELECT 1 FROM rm_receipts WHERE run=?", (rid,)).fetchone():
                raise PermissionError("Duplicate execution.")
            try:
                validate(c, e, reply["_peer"], reply["signature"])
                phase = "accepted"
            except Exception:
                phase = "rejected"
            c.execute(
                "INSERT INTO rm_receipts(run,machine,phase,stamp,approval) VALUES(?,?,?,?,?)",
                (
                    rid,
                    self.cfg["machine"],
                    phase,
                    time.time(),
                    e.get("approval") if phase == "accepted" else None,
                ),
            )
            if phase == "accepted":
                self.pending = e

    def launch(self, e):
        rid = e["run"]
        token = permissions.worker_claim.set(e)
        try:
            with store.db() as c:
                local = check(c, e)
            with projects.use(local):
                request = engine.ExecutionRequest(
                    e["operation"],
                    e["args"],
                    "Worker",
                    session=rid,
                    idempotency_key="remote:" + rid,
                    timeout=max(0.01, e["deadline"] - time.time()),
                )
                prepared = engine.prepare(request)
                local_run = prepared[-1].id
                with store.db() as c:
                    state(c, rid, "running", local_run=local_run)
                value = engine.execute_prepared(*prepared).value
                if e["operation"] == "system.info":
                    value = {
                        k: value[k]
                        for k in ("os", "architecture", "threads", "version")
                    }
                with store.db() as c:
                    state(c, rid, "completed", remote.evidence(e["operation"], value))
        except lifecycle.Cancelled:
            with store.db() as c:
                state(c, rid, "cancelled")
        except Exception:
            with store.db() as c:
                state(c, rid, "failed")
        finally:
            permissions.worker_claim.reset(token)

    def cancel(self):
        if not self.pending:
            return
        rid = self.pending["run"]
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT * FROM rm_receipts WHERE run=?", (rid,)).fetchone()
            if row["phase"] in ("accepted", "queued"):
                state(c, rid, "cancelled")
            elif row["phase"] == "running":
                lifecycle._cancel(c, row["local_run"], "remote")

    def tick(self):
        if self.refresh or time.monotonic() - self.last_refresh > 300:
            self.installed = [v for v in transport.BINARIES if shutil.which(v)]
            self.last_refresh = time.monotonic()
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            guard(
                read(c, "connection") == self.cfg, "Worker identity changed. Restart."
            )
            seq = read(c, "seq", 0) + 1
            save(c, "seq", seq)
            update = receipt(c, self.cfg["machine"])
            caps = health(c, self.installed, update)
        self.connection = "authenticating"
        reply = transport.request(
            self.cfg,
            dict(
                action="poll",
                machine=self.cfg["machine"],
                seq=seq,
                caps=caps,
                update=update,
            ),
            self.context,
        )
        self.last_contact = time.monotonic()
        self.heartbeat = reply["heartbeat"]
        self.refresh = reply.get("refresh", False)
        cmd = reply["command"]
        self.connection = "disconnected" if cmd == "disconnect" else "connected"
        if cmd in ("disconnect", "cancel"):
            self.cancel()
        elif cmd == "task":
            self.accept(reply)
        elif cmd == "ack":
            guard(update and reply["run"] == update["run"])
            with store.db() as c:
                c.execute("UPDATE rm_receipts SET ack=1 WHERE run=?", (update["run"],))
            self.pending = None
            self.thread = None
        elif cmd == "continue":
            guard(update and self.pending and reply["run"] == self.pending["run"])
            if update["phase"] == "accepted":
                with store.db() as c:
                    state(c, update["run"], "queued")
            elif update["phase"] == "queued" and self.thread is None:
                self.thread = threading.Thread(target=self.launch, args=(self.pending,))
                self.thread.start()
        return cmd

    def run(self, stop, reconnect=30):
        recover()
        pause = 1
        previous = ""
        try:
            while not stop.is_set():
                try:
                    self.tick()
                    pause = 1
                    delay = 0.25 if self.pending or self.refresh else self.heartbeat
                except (OSError, PermissionError, ValueError, ssl.SSLError):
                    self.connection = "unavailable"
                    delay = pause
                    pause = min(reconnect, pause * 2)
                    if time.monotonic() - self.last_contact > max(
                        6, 3 * self.heartbeat
                    ):
                        self.cancel()
                if previous != self.connection:
                    print("Worker", self.connection, flush=True)
                    previous = self.connection
                stop.wait(delay)
        finally:
            self.cancel()
            if self.thread:
                self.thread.join(timeout=6)


def lock():
    handle = (trust.folder() / "worker.lock").open("a+b")
    try:
        if os.name == "nt":
            import msvcrt

            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return handle
    except OSError:
        handle.close()
        raise PermissionError("Stop the running worker first.") from None


def command(args):
    if args.action == "run":
        with lock():
            stop = threading.Event()
            for number in (signal.SIGINT, signal.SIGTERM):
                signal.signal(number, lambda *a: stop.set())
            with store.db() as anchor:
                anchor.execute("SELECT 1 FROM rm_worker")
                Worker().run(stop, max(1, min(args.backoff, 300)))
        return {"state": "stopped"}
    if args.action == "enroll":
        import getpass

        text = (
            getpass.getpass("Paste the invitation JSON: ")
            if sys.stdin.isatty()
            else sys.stdin.read(16384)
        )
        with lock():
            return enrollment(json.loads(text), args.name)
    if args.action == "finish":
        with lock():
            return finish()
    if args.action == "allow":
        return grant(args.project, args.principal, args.operations)
    if args.action == "map":
        return mapping(args.project, args.path)
    if args.action == "unmap":
        with lock():
            return unmap(args.project)
    if args.action == "forget":
        with lock(), store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            for k in ("connection", "pending", "allows", "install", "mapping", "seq"):
                c.execute("DELETE FROM rm_worker WHERE k=?", (k,))
        return True
    with store.db() as c:
        cfg = read(c, "connection") or {}
        return dict(
            version=VERSION,
            machine=cfg.get("machine"),
            controller=cfg.get("host"),
            **rights(c),
        )


def main(argv=None):
    parser = argparse.ArgumentParser(prog="pascal-worker")
    parser.add_argument("--version", action="version", version=VERSION)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("enroll").add_argument("--name", default=socket.gethostname())
    sub.add_parser("finish")
    sub.add_parser("run").add_argument("--backoff", type=int, default=30)
    sub.add_parser("status")
    sub.add_parser("forget")
    link = sub.add_parser("map")
    link.add_argument("project")
    link.add_argument("path")
    sub.add_parser("unmap").add_argument("project")
    access = sub.add_parser("allow")
    access.add_argument("--project", default="")
    access.add_argument("--principal", default="operator")
    access.add_argument("operations", nargs="*")
    args = parser.parse_args(argv)
    try:
        base = Path(
            os.environ.get("PASCAL_WORKER_HOME", str(Path.home() / ".pascal-worker"))
        ).resolve()
        guard(base != store.data_dir().resolve(), "Use a dedicated worker directory.")
        base.mkdir(mode=0o700, parents=True, exist_ok=True)
        guard(
            os.name == "nt" or base.stat().st_mode & 0o077 == 0,
            "Worker directory must be private.",
        )
        os.environ["PASCAL_DATA_DIR"] = str(base)
        store.initialize()
        with store.db() as c:
            guard(
                not c.execute("SELECT 1 FROM rm_controller").fetchone(),
                "Use an independent worker profile.",
            )
        print(json.dumps(command(args)), flush=True)
        return 0
    except Exception as exc:
        print(
            str(exc)
            if type(exc) is PermissionError
            else "Worker request failed. Check the endpoint, enrollment and local configuration. "
            + type(exc).__name__,
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
