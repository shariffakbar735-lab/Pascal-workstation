"""Schema, real TLS transport, scope and worker lifecycle qualification."""

import hashlib
import json
import os
import socket
import sqlite3
import ssl
import subprocess
import sys
import time
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import test_agents
from legacy_schema import drop_remote

from pascal import (
    VERSION,
    agents,
    cli,
    engine,
    lifecycle,
    machines,
    permissions,
    remote,
    remote_schema,
    store,
    transport,
    trust,
    worker,
)
from pascal.desktop import Desktop


def eventually(fn, seconds=25):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        result = fn()
        if result:
            return result
        time.sleep(0.1)
    raise AssertionError("Timed out waiting for worker state")


class RemoteTests(unittest.TestCase):
    base = test_agents.AgentTests
    manager, op, grant, step = base.manager, base.op, base.grant, base.step
    begin, wait, review = base.begin, base.wait, base.review
    register, switch = base.register, base.switch

    def setUp(self):
        self.base.setUp(self)
        self.endpoint = self.m("start", host="127.0.0.1", port=0)["address"]
        self.process = None
        self.addCleanup(self.stop)

    def m(self, action, **kw):
        return self.app.dispatch("machines", dict(action=action, **kw))

    def invite(self):
        return self.m("invite")

    def apply(self, inv, install=None):
        kid, key = trust.newkey()
        install = install or uuid4().hex
        cfg = dict(host=inv["host"], port=inv["port"], ca=inv["ca"])
        msg = dict(
            action="enroll",
            name="Test",
            install=install,
            csr=trust.csr(key, install),
            token=inv["token"],
        )
        resp = transport.request(cfg, msg)
        self.assertEqual(resp["fingerprint"], trust.public(key.public_key()))
        return cfg, msg, resp, kid

    def peer(self, install=None, rotate=""):
        cfg, msg, req, kid = self.apply(self.m("invite", rotate=rotate), install)
        mid = self.m("approve", id=req["ticket"], fingerprint=req["fingerprint"])
        cert = transport.request(cfg, dict(action="ticket", ticket=req["ticket"]))[
            "certificate"
        ]
        return dict(
            **cfg, certificate=cert, key=kid, machine=mid, install=msg["install"]
        )

    def caps(self):
        with store.db() as c:
            return worker.health(c, [], None)

    def poll(self, cfg, n=1, mid=None, caps=None):
        return transport.request(
            cfg,
            dict(
                action="poll",
                machine=mid or cfg["machine"],
                seq=n,
                caps=caps or self.caps(),
                update=None,
            ),
        )

    def test_one_time_invitation_and_duplicate_identity(self):
        inv = self.invite()
        cfg, msg, reply, _ = self.apply(inv)
        for data in [msg, {**msg, "token": "Z" * 43}]:
            with self.assertRaises(PermissionError):
                transport.request(cfg, data)
        with self.assertRaises(PermissionError):
            self.apply(self.invite(), msg["install"])
        with self.assertRaises(PermissionError):
            self.m("approve", id=reply["ticket"], fingerprint="wrong")
        self.assertEqual(self.m("list"), [])
        self.m("reject", id=reply["ticket"])
        self.assertEqual(
            transport.request(cfg, dict(action="ticket", ticket=reply["ticket"]))[
                "state"
            ],
            "rejected",
        )
        with self.assertRaises(PermissionError):
            self.m("approve", id=reply["ticket"], fingerprint=reply["fingerprint"])

    def test_expired_and_withdrawn_invitations(self):
        inv = self.invite()
        self.m("withdraw", id=inv["id"])
        with self.assertRaises(PermissionError):
            self.apply(inv)
        inv = self.invite()
        with store.db() as c:
            c.execute("UPDATE rm_invites SET expires=1")
        with self.assertRaises(PermissionError):
            self.apply(inv)
        self.assertFalse(self.m("pending"))

    def test_mtls_required_wrong_authority_and_hostname(self):
        inv = self.invite()
        with self.assertRaises(PermissionError):
            self.poll({**inv, "machine": uuid4().hex})
        _, key = trust.newkey()
        ca = trust.issue(
            key, trust.name("different"), "different", key.public_key(), "ca", 1
        )
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.apply({**inv, "ca": trust.pem(ca)})
        with self.assertRaises(ssl.SSLCertVerificationError):
            self.apply({**inv, "host": "localhost"})
        cfg = self.peer()
        with self.assertRaises((ssl.SSLError, ValueError, PermissionError)):
            trust.client({**cfg, "key": trust.newkey()[0]})

    def test_impersonation_replay_revocation_and_rotation(self):
        cfg = self.peer()
        other = self.peer()
        mid = cfg["machine"]
        self.assertEqual(self.poll(cfg)["command"], "idle")
        with self.assertRaises(PermissionError):
            self.poll(cfg)
        with self.assertRaises(PermissionError):
            self.poll(cfg, 2, other["machine"])
        new = self.peer(cfg["install"], mid)
        self.assertEqual(new["machine"], mid)
        with self.assertRaises(PermissionError):
            self.poll(cfg, 3)
        self.poll(new)
        self.m("revoke", id=mid)
        with self.assertRaises(PermissionError):
            self.poll(new, 2)
        self.assertEqual(self.m("show", id=mid)["status"], "revoked")
        self.m("remove", id=mid)
        self.assertEqual(len(self.m("list")), 1)

    def test_expired_certificate_and_missing_capability(self):
        cfg = self.peer()
        mid = cfg["machine"]
        for bad in (
            {"version": "old"},
            {"tools": {"files.copy": VERSION}},
            {"tools": {"hash.text": "unavailable"}},
            {"allows": [["", "operator", "shell.open"]]},
        ):
            with self.assertRaises(PermissionError):
                self.poll(cfg, caps={**self.caps(), **bad})
        self.poll(cfg, caps={**self.caps(), "tools": {}})
        self.m("grant", id=mid, operations=["hash.text"])
        self.assertFalse(self.m("show", id=mid)["usable"])
        with store.db() as c:
            c.execute("UPDATE rm_machines SET expires=1")
        with self.assertRaises(PermissionError):
            self.poll(cfg, 2)

    def test_group_ceiling_is_not_a_grant_and_stale_heartbeat(self):
        cfg = self.peer()
        mid = cfg["machine"]
        caps = self.caps()
        caps["allows"] = [["", "operator", "system.info"]]
        self.poll(cfg, caps=caps)
        gid = self.m("group", name="Inspection", operations=["system.info"])
        self.m("configure", id=mid, group=gid, name="New name")
        self.assertFalse(self.m("show", id=mid)["usable"])
        self.m("grant", id=mid, operations=["system.info"])
        self.assertEqual(self.m("show", id=mid)["usable"], ["system.info"])
        self.m("group", id=gid, name="Closed", operations=[])
        self.assertFalse(self.m("show", id=mid)["usable"])
        self.m("refresh", id=mid)
        self.assertTrue(self.poll(cfg, 2)["refresh"])
        with store.db() as c:
            c.execute("UPDATE rm_machines SET seen=1")
        self.assertEqual(self.m("show", id=mid)["status"], "unavailable")
        self.m("disable", id=mid)
        self.assertEqual(self.poll(cfg, 3)["command"], "disconnect")
        self.m("connect", id=mid)
        self.assertEqual(self.poll(cfg, 4)["command"], "idle")

    def test_valid_cert_cannot_grant_or_request_controller_metadata(self):
        peer = self.peer()
        for action in ("grant", "approve", "show", "logs", "run", "invite"):
            with self.assertRaises(PermissionError):
                transport.request(peer, dict(action=action, id=peer["machine"]))
        self.assertEqual(self.m("show", id=peer["machine"])["grants"], [])

    def test_denied_worker_and_arbitrary_execution(self):
        for source in ("Worker", "Plugin", "AI", "Schedule", "Workflow"):
            with self.assertRaises(PermissionError):
                engine.execute(
                    "remote.run", {"machine": "x", "operation": "system.info"}, source
                )
        with self.assertRaises(PermissionError):
            engine.execute("system.info", {}, "Worker")
        for name in (
            "shell.open",
            "files.copy",
            "python.syntax",
            "knowledge.search",
            "agent.model",
        ):
            with self.assertRaises(PermissionError):
                remote.arguments(name, "", uuid4().hex)
        for name in (
            "../outside",
            "/windows",
            "C:\\temp",
            "secret.key",
            ".hidden",
            "sub/../../file",
            "a//b",
            "name:stream",
        ):
            with self.assertRaises(PermissionError):
                remote.arguments("files.hash", name, "p")
        with self.assertRaises(ValueError):
            remote.arguments("hash.text", "password=hidden", "")

    def test_signed_envelope_expiry_tamper_replay_and_local_denial(self):
        cfg = self.peer()
        with store.db() as c:
            controller = machines.config(c)
            worker.save(c, "connection", cfg)
        leaf = trust.load(controller["leaf"])
        signer = trust.secret(controller["server_key"])
        now = time.time()
        e = dict(
            protocol=1,
            run=uuid4().hex,
            machine=cfg["machine"],
            certificate=trust.fingerprint(trust.load(cfg["certificate"])),
            project="",
            principal="operator",
            task="",
            parent="",
            operation="system.info",
            version=VERSION,
            resource="",
            args={},
            approval=uuid4().hex,
            policy="valid",
            revision=1,
            issued=now,
            deadline=now + 60,
        )
        from cryptography.exceptions import InvalidSignature

        def validate(data, signed=None):
            with store.db() as c:
                return worker.validate(
                    c, data, leaf, trust.sign(signer, signed or data)
                )

        with self.assertRaises(PermissionError):
            validate(e)
        worker.grant("", "operator", ["system.info"])
        self.assertEqual(validate(e), "")
        with self.assertRaises(InvalidSignature):
            validate({**e, "args": {"path": "x"}}, e)
        for bad in (
            {"operation": "files.copy"},
            {"resource": "x"},
            {"args": {"code": "x"}},
            {"unexpected": True},
            {"machine": uuid4().hex},
            {"deadline": now - 5},
            {"approval": ""},
        ):
            with self.assertRaises(PermissionError):
                validate({**e, **bad})
        with store.db() as c:
            c.execute(
                "INSERT INTO rm_receipts VALUES(?,?,?,?,?,?,?,?)",
                (
                    e["run"],
                    cfg["machine"],
                    None,
                    "completed",
                    None,
                    1,
                    now,
                    e["approval"],
                ),
            )
        with self.assertRaises(PermissionError):
            validate(e)
        with self.assertRaises(PermissionError):
            validate({**e, "run": uuid4().hex})

    def test_no_plaintext_secrets_in_controller_tables(self):
        inv = self.invite()
        self.apply(inv)
        self.peer()
        with store.db() as c:
            data = str(
                [
                    tuple(v)
                    for table in c.execute(
                        "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'rm_%'"
                    )
                    for v in c.execute("SELECT * FROM " + table[0])
                ]
            )
        self.assertNotIn(inv["token"], data)
        self.assertNotIn("PRIVATE KEY", data)
        self.assertTrue(
            all(
                b"ENCRYPTED PRIVATE KEY" in p.read_bytes()
                for p in trust.folder().glob("*.key")
            )
        )

    def test_approval_binds_machine_resource_and_revision(self):
        first, second = self.peer(), self.peer()
        for cfg in (first, second):
            self.poll(
                cfg, caps={**self.caps(), "allows": [["", "operator", "hash.text"]]}
            )
            self.m("grant", id=cfg["machine"], operations=["hash.text"])
        self.mid = first["machine"]
        request = self.approved("hash.text", "demo")
        for patch_arg in ({"machine": second["machine"]}, {"resource": "different"}):
            with self.assertRaises(PermissionError):
                self.app.dispatch(
                    "run", {**request, "args": {**request["args"], **patch_arg}}
                )
        self.m("configure", id=self.mid, name="Changed")
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", request)
        self.assertEqual(self.m("runs"), [])

    def test_socket_timeouts_and_bounded_frames(self):
        sock, other = socket.socketpair()
        with sock, other:
            sock.settimeout(0.1)
            with self.assertRaises(TimeoutError):
                transport.receive(sock)
            other.sendall(b"\xff\xff\xff\xff")
            with self.assertRaises(PermissionError):
                transport.receive(sock)

    def test_schema6_rollback_and_data_preservation(self):
        self.app.dispatch(
            "knowledge",
            dict(
                action="remember",
                scope="Global",
                subject="Status",
                category="Fact",
                content="persistent",
            ),
        )
        with store.db() as c:
            drop_remote(c)
            c.execute("PRAGMA user_version=6")
            prev = {
                r[0]: [tuple(v) for v in c.execute("SELECT * FROM " + r[0])]
                for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
        migrate = remote_schema.migrate

        def fail(c):
            migrate(c)
            raise sqlite3.OperationalError("test collision")

        with (
            patch.object(remote_schema, "migrate", fail),
            self.assertRaises(sqlite3.OperationalError),
        ):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 6)
            self.assertIsNone(
                c.execute(
                    "SELECT 1 FROM sqlite_master WHERE name LIKE 'rm_%'"
                ).fetchone()
            )
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())
            for k, v in prev.items():
                self.assertEqual([tuple(r) for r in c.execute("SELECT * FROM " + k)], v)

    def start(
        self,
        operations=("system.info", "machine.sample", "hash.text"),
        project="",
        principal="operator",
    ):
        env = self.env = {**os.environ, "PASCAL_WORKER_HOME": str(self.root / "worker")}
        command = [sys.executable, "-m", "pascal.worker"]

        def run(*args, stdin=""):
            r = subprocess.run(
                [*command, *args],
                capture_output=True,
                env=env,
                input=stdin,
                text=True,
                timeout=40,
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            return json.loads(r.stdout)

        reply = run("enroll", "--name", "Worker", stdin=json.dumps(self.invite()))
        self.mid = self.m(
            "approve", id=reply["ticket"], fingerprint=reply["fingerprint"]
        )
        run("finish")
        self.m("configure", id=self.mid, heartbeat=1)
        if project:
            self.remote_root = self.root / "worker-files"
            self.remote_root.mkdir()
            (self.remote_root / "sample.txt").write_text("only-on-worker")
            run("map", project, str(self.remote_root))
        run("allow", "--project", project, "--principal", principal, *operations)
        self.m(
            "grant",
            id=self.mid,
            project=project,
            principal=principal,
            operations=list(operations),
        )
        self.spawn()
        eventually(lambda: self.m("show", id=self.mid)["status"] == "connected")

    def spawn(self):
        self.process = subprocess.Popen(
            [sys.executable, "-m", "pascal.worker", "run", "--backoff", "2"],
            env=self.env,
            stdout=subprocess.DEVNULL,
        )

    def stop(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.process.wait(timeout=15)

    def approved(self, operation="system.info", resource="", **opts):
        req = dict(
            id="remote.run",
            args=dict(machine=self.mid, operation=operation, resource=resource, **opts),
        )
        with self.assertRaises(permissions.PendingApproval) as event:
            self.app.dispatch("run", req)
        aid = event.exception.approval_id
        view = self.app.dispatch("approval_inspect", dict(approval_id=aid))
        self.app.dispatch(
            "approval_decide",
            dict(
                approval_id=aid, decision="approved", review_token=view["review_token"]
            ),
        )
        return {**req, "approval_id": aid}

    def test_live_worker_cli_replay_and_workflow(self):
        self.start()
        store.save(
            "workflow",
            "Diagnostic",
            [{"tool": "hash.text", "args": {"text": "sample", "algorithm": "sha256"}}],
        )
        req = self.approved("hash.text", "sample", workflow="Diagnostic")
        result = self.app.dispatch("run", req)
        self.assertEqual(result["evidence"], hashlib.sha256(b"sample").hexdigest())
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", req)
        self.assertEqual(cli.invoke(["machines", "list"])[0]["id"], self.mid)
        proof = cli.invoke(["machines", "run", result["execution"]])
        self.assertEqual(proof["worker_run"], result["worker_run"])
        self.assertEqual(proof["evidence"], result["evidence"])
        phases = [e["kind"] for e in proof["events"]]
        for phase in ("dispatching", "issued", "accepted", "queued", "completed"):
            self.assertIn(phase, phases)
        self.assertNotIn("sample", str(proof["events"]))

    def test_live_project_mapping_failure_and_replaced_root(self):
        pid = self.register(network=True)
        beta = self.register("Beta", network=True)
        self.start(["files.hash"], pid)
        self.switch(beta)
        with self.assertRaises(PermissionError):
            self.approved("files.hash", "sample.txt")
        self.switch(pid)
        result = self.app.dispatch("run", self.approved("files.hash", "sample.txt"))
        self.assertEqual(
            result["evidence"], hashlib.sha256(b"only-on-worker").hexdigest()
        )
        with self.assertRaises(ValueError):
            self.app.dispatch("run", self.approved("files.hash", "missing.txt"))
        self.remote_root.rename(self.root / "previous-root")
        self.remote_root.mkdir()
        eventually(lambda: not self.m("show", id=self.mid)["usable"])
        with self.assertRaises(PermissionError):
            self.approved("files.hash", "sample.txt")
        self.switch(beta)
        with self.assertRaises(PermissionError):
            self.m("run", id=result["execution"])

    def test_live_progress_and_confirmed_cancel(self):
        self.start()
        req = self.approved("machine.sample", "20")
        rid = self.app.dispatch("submit_run", req)
        eventually(lambda: (lifecycle.runs(rid)["progress"] or 0) > 0)
        self.m("cancel", id=rid)
        eventually(lambda: lifecycle.runs(rid)["state"] == "cancelled")
        self.assertEqual(self.m("run", id=rid)["phase"], "cancelled")
        self.assertEqual(self.m("run", id=rid)["cancel"], 1)

    def test_controller_process_loss_and_persistent_evidence(self):
        self.start()
        cmd = [
            sys.executable,
            str(Path(__file__).resolve().parents[1] / "command.py"),
            "remote.run",
            "--machine",
            self.mid,
            "--operation",
            "machine.sample",
            "--resource",
            "5",
        ]
        pending = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        self.assertEqual(pending.returncode, 3, pending.stderr)
        aid = json.loads(pending.stderr)["approval_id"]
        view = self.app.reviewer.inspect(aid)
        self.app.reviewer.decide(aid, "approved", view["review_token"])
        child = subprocess.Popen(
            [*cmd, "--approval-id", aid], stdout=subprocess.DEVNULL
        )
        try:
            eventually(
                lambda: self.m("runs") and self.m("runs")[0]["phase"] == "running"
            )
            rid = self.m("runs")[0]["run"]
            self.app.close()
        finally:
            if child.poll() is None:
                child.terminate()
            child.wait(timeout=10)
        self.app = Desktop()
        self.addCleanup(self.app.close)
        self.assertEqual(lifecycle.runs(rid)["state"], "recovery_required")
        self.m("start", host=self.endpoint[0], port=self.endpoint[1])
        eventually(lambda: lifecycle.runs(rid)["state"] == "completed")
        self.assertEqual(self.m("run", id=rid)["evidence"]["seconds"], 5)
        self.assertEqual(len(self.m("runs")), 1)

    def test_live_worker_interruption_unknown_and_restart(self):
        self.start()
        rid = self.app.dispatch("submit_run", self.approved("machine.sample", "25"))
        eventually(lambda: self.m("runs") and self.m("runs")[0]["phase"] == "running")
        self.stop()
        with store.db() as c:
            c.execute("UPDATE rm_machines SET seen=1")
        eventually(lambda: lifecycle.runs(rid)["state"] == "recovery_required")
        self.m("cancel", id=rid)
        self.spawn()
        eventually(lambda: self.m("show", id=self.mid)["status"] == "connected")
        self.assertEqual(self.m("run", id=rid)["phase"], "unknown")
        lifecycle.reconcile(rid, "not_applied")
        self.assertEqual(lifecycle.runs(rid)["state"], "failed")

    def test_live_listener_restart_and_reconciliation(self):
        self.start()
        rid = self.app.dispatch("submit_run", self.approved("machine.sample", "3"))
        eventually(lambda: self.m("runs") and self.m("runs")[0]["phase"] == "running")
        self.app.listener.close()
        with store.db() as c:
            c.execute("UPDATE rm_machines SET seen=1")
        eventually(lambda: lifecycle.runs(rid)["state"] == "recovery_required")
        self.m("start", host=self.endpoint[0], port=self.endpoint[1])

        def reconciled():
            lifecycle.recover()
            return lifecycle.runs(rid)["state"] == "completed"

        eventually(reconciled)
        self.assertEqual(self.m("run", id=rid)["evidence"]["seconds"], 3)
        self.assertEqual(len(self.m("runs")), 1)

    def agent(self):
        cfg = dict(
            agents.template(), tools=["remote.run", "system.info", "machine.sample"]
        )
        a = self.manager("create", config=cfg)
        return self.grant(a, *cfg["tools"])

    def test_agent_selection_and_supervised_dispatch(self):
        a = self.agent()
        self.start(["system.info"], principal=a["id"])
        args = dict(machine="auto", operation="system.info")
        with self.assertRaises(PermissionError):
            self.begin(
                self.step(
                    "remote.run", args, a, worker_preferences={"os": "Unsupported"}
                )
            )
        oid = self.begin(self.step("remote.run", args, a))
        view = self.review(oid, "remote.run")
        self.assertEqual(view["arguments"]["machine"], self.mid)
        result = self.wait(oid, timeout=50)
        self.assertEqual(result["state"], "completed", result)
        row = self.m("runs")[0]
        self.assertEqual(row["principal"], a["id"])
        self.assertEqual(row["task"], result["tasks"][0]["id"])
        self.assertTrue(row["parent_run_id"])
        with self.assertRaises(PermissionError):
            self.approved()

    def test_agent_disconnect_and_no_rerouting(self):
        a = self.agent()
        self.start(["machine.sample"], principal=a["id"])
        oid = self.begin(
            self.step(
                "remote.run",
                dict(machine=self.mid, operation="machine.sample", resource="20"),
                a,
            )
        )
        self.review(oid, "remote.run")
        eventually(lambda: self.m("runs") and self.m("runs")[0]["phase"] == "running")
        self.m("disconnect", id=self.mid)
        result = self.wait(oid, timeout=40)
        self.assertEqual(result["state"], "recovery_required")
        self.assertEqual(len(self.m("runs")), 1)
        self.assertEqual(self.m("runs")[0]["machine"], self.mid)
