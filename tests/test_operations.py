"""Integration scenarios in fresh PASCAL profiles. Only model responses are simulated."""

import json
import os
import sqlite3
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from uuid import uuid4

import test_development
import test_studio

from pascal import (
    agents,
    dev_process,
    operations,
    permissions,
    projects,
    snapshots,
    store,
)


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.requests.append(req)
        self.send_response(200)
        self.end_headers()
        if req.get("stream"):
            self.wfile.write(
                b'data: {"choices":[{"delta":{"content":"ok"}}]}\n\ndata: [DONE]\n\n'
            )
            return
        msg = dict(content='{"n":2}')
        if req.get("tools"):
            msg = dict(
                tool_calls=[
                    dict(
                        type="function",
                        function=dict(name="echo", arguments='{"text":"hi"}'),
                    )
                ]
            )
        self.wfile.write(
            json.dumps(
                dict(choices=[dict(message=msg)], usage=dict(total_tokens=8))
            ).encode()
        )


class Operations(unittest.TestCase):
    base = test_development.DevelopmentTests
    op, grant, manager, step, register, switch, begin, wait, review = (
        base.op,
        base.grant,
        base.manager,
        base.step,
        base.register,
        base.switch,
        base.begin,
        base.wait,
        base.review,
    )
    dispatch, allow, call = base.dispatch, base.allow, base.call

    def setUp(self):
        test_studio.Studio.setUp(self)
        self.pid = self.register(network=True, modifications=True)
        self.switch(self.pid)

    def sample(self):
        return self.call("ops.inspect")

    def configure(self, **cfg):
        return self.call(
            "ops.control",
            action="Configure",
            settings=json.dumps(cfg),
            revision=str(self.sample()["revision"]),
        )

    def connect(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
        self.addCleanup(server.server_close)
        server.requests = []
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        self.dispatch(
            "provider",
            kind="Local",
            model="fixture",
            endpoint="http://127.0.0.1:%d/v1" % server.server_port,
        )
        return server

    def save(self, data, previous=0):
        return self.call(
            "experiment.save",
            name="study",
            previous=str(previous),
            definition=json.dumps(data),
        )

    def evaluate(self, version=1, case=1, local=False):
        return self.call(
            "experiment.search" if local else "experiment.run",
            name="study",
            version=str(version),
            case=str(case),
        )

    def test_A_development_repair(self):
        def edit(body):
            old = self.call("open", path="source.py")
            self.call(
                "save",
                path="source.py",
                sha256=old["sha256"],
                text="def measure():\n    " + body + "\nmeasure()\n",
            )

        edit("assert False")
        for kind, n in [("References", 2), ("Definitions", 1)]:
            self.assertEqual(
                len(self.call("search", query="measure", mode=kind)["matches"]), n
            )
        with self.assertRaises(dev_process.CommandFailure) as caught:
            self.call("run", recipe="Python run", source="source.py")
        rid = caught.exception.result["report"]["run"]
        data = self.sample()
        self.assertTrue(
            any(
                d["trace"] == rid and d["code"] == "process_exit"
                for d in data["diagnostics"]
            )
        )
        edit("assert True")
        self.assertEqual(
            self.call("run", recipe="Python run", source="source.py")["exit_code"], 0
        )
        self.assertTrue(
            any(
                r["tool"] == "dev.run" and r["state"] == "completed"
                for r in self.sample()["logs"]
            )
        )

    def test_B_prompt_version_and_dataset_fixture(self):
        srv = self.connect()
        cfg = dict(
            mode="JSON",
            provider="Local",
            model="fixture",
            system="private marker",
            template="Return {{n}}",
            cases=[
                dict(vars=dict(n=2), required=["n"], expected=dict(n=2)),
                dict(vars=dict(n=3), expected=dict(n=3)),
            ],
        )
        self.save(cfg)
        self.assertEqual(self.evaluate()["status"], "Pass")
        row = self.evaluate()
        self.assertEqual(row["usage"]["total_tokens"], 8)
        self.assertEqual(srv.requests[0]["messages"][1]["content"], "Return 2")
        self.assertEqual(self.evaluate(case=2)["status"], "Fail")
        cfg["template"] = "Number {{n}}"
        self.save(cfg, 1)
        self.assertIn(
            "Number", self.call("experiment.open", name="study", version="2")["diff"]
        )
        self.assertEqual(self.evaluate(2)["dataset"], row["dataset"])
        logs = self.sample()["logs"]
        self.assertNotIn("private marker", json.dumps(logs))
        self.assertIn("fixture", [r.get("model") for r in logs])
        self.assertEqual(len(self.call("experiment.library")["history"]), 4)
        self.switch(self.register("Beta"))
        self.assertFalse(self.call("experiment.library")["versions"])
        with self.assertRaises(ValueError):
            self.call("experiment.result", run=row["run"])

    def test_C_retrieval_ground_truth(self):
        file = self.root / "Alpha" / "notes.md"
        file.write_text("# Architecture\nCobalt migration procedure.")
        kid = self.dispatch("knowledge", action="collection", name="Notes")
        sid = self.dispatch(
            "knowledge",
            action="register",
            collection=kid,
            kind="Directory",
            location=str(file.parent),
            options=dict(size=800, overlap=60, extensions=["md"]),
        )
        self.call("knowledge.sync", source=sid)
        data = dict(
            mode="Keyword",
            filters=dict(source=sid, limit="2"),
            cases=[dict(query="cobalt")],
        )
        self.save(data)
        first = self.evaluate(local=True)
        self.assertEqual(first["status"], "Diagnostic")
        self.assertNotIn("recall", first["measurements"])
        self.assertIn("Cobalt", first["actual"][0]["excerpt"])
        path = first["references"][0]["path"]
        self.assertIn("notes.md", path)
        data["cases"][0].update(
            sources=[path], citations=[path], facts=["procedure"], answer="Cobalt"
        )
        data["filters"]["limit"] = "1"
        self.save(data, 1)
        second = self.evaluate(2, local=True)
        self.assertEqual(second["measurements"]["precision"], 1)
        self.assertEqual(second["measurements"]["citationSupport"], 1)
        self.assertEqual(
            self.call("experiment.result", run=second["run"])["status"], "Pass"
        )
        self.assertEqual(len(self.call("experiment.library")["history"]), 2)

    def test_D_incident_and_approved_recovery(self):
        for _ in range(2):
            with self.assertRaises(ValueError):
                self.call("json.format", text="private-secret")
        s = self.sample()
        self.assertNotIn("private-secret", json.dumps(s))
        i = s["incidents"][0]
        self.assertEqual(i["count"], 2)
        self.assertEqual(self.sample()["incidents"][0]["count"], 2)
        self.assertEqual(self.call("ops.report")["incidents"][0]["id"], i["id"])
        with self.assertRaises(PermissionError):
            self.call("ops.control", action="Verify", incident=i["id"])
        self.configure(mode="Supervised")
        self.assertEqual(
            self.call("ops.control", action="Verify", incident=i["id"], revision="1")[
                "status"
            ],
            "Monitoring",
        )
        self.call("json.format", text="{}")
        with self.assertRaises(permissions.PendingApproval):
            self.dispatch(
                "run",
                id="ops.control",
                args=dict(action="Verify", incident=i["id"], revision="1"),
            )
        for action, status in [("Verify", "Verified"), ("Resolve", "Resolved")]:
            self.assertEqual(
                self.call("ops.control", action=action, incident=i["id"], revision="1")[
                    "status"
                ],
                status,
            )
        self.assertEqual(
            next(x for x in self.sample()["incidents"] if x["id"] == i["id"])["status"],
            "Resolved",
        )

    def test_E_agent_tool_workflow_and_history(self):
        cfg = dict(
            agents.template(),
            name="Operational Intelligence Agent",
            tools=["ops.report"],
        )
        agent = self.manager("create", config=cfg)
        self.grant(agent, "ops.report")
        res = self.wait(self.begin(self.step("ops.report", {}, agent)))
        self.assertEqual(res["state"], "completed")
        custom = self.manager("create", config=agents.template())
        self.grant(custom, "hash.text")
        node = test_studio.node
        doc = test_studio.doc(
            node("input"),
            dict(
                node("agent", "work", ["first"], text="$first"),
                tool="hash.text",
                agent=custom["id"],
            ),
        )
        meta = self.dispatch("studio", action="save", doc=doc)
        oid = self.dispatch(
            "studio", action="start", **meta, nonce=uuid4().hex, text="private-input"
        )
        self.assertEqual(self.wait(oid)["state"], "completed")
        s = self.sample()
        self.assertTrue(s["health"])
        rows = [r for r in s["logs"] if r["trace"] == oid]
        self.assertTrue(
            any(
                r["tool"] == "hash.text" and r["parent"] and r["workflow"] for r in rows
            ),
            rows,
        )
        self.assertNotIn("private-input", json.dumps(rows))
        self.grant(custom)
        with self.assertRaises(PermissionError):
            self.dispatch(
                "studio", action="start", **meta, nonce=uuid4().hex, text="no"
            )
        self.switch("")
        self.assertNotIn(oid, json.dumps(self.sample()))
        self.switch(self.pid)
        self.assertIn(oid, json.dumps(self.sample()))

    def test_stream_and_tool_contract_fixture(self):
        self.connect()
        for n, (mode, expected) in enumerate(
            [("Tool", {"text": "hi"}), ("Stream", "ok")]
        ):
            self.save(
                dict(
                    mode=mode,
                    provider="Local",
                    model="fixture",
                    template="Test",
                    cases=[dict(expected=expected)],
                ),
                n,
            )
            row = self.evaluate(n + 1)
            self.assertEqual(row["status"], "Pass", row)

    def test_snapshot_integrity_restore(self):
        with self.assertRaises(PermissionError):
            self.call("ops.backup", action="Create")
        self.switch("")
        store.update_profile({"interface": "Modern Workstation"})
        store.save("snippet", "test", "snapshot marker")
        name = self.call("ops.backup", action="Create")["id"]
        path = snapshots.folder() / (name + ".psb")
        self.assertNotIn(b"snapshot marker", path.read_bytes())
        store.update_profile({"interface": "Classic Workstation"})
        info = self.call("ops.backup", action="Preview", snapshot=name)
        self.assertEqual(info["conflicts"], ["interface"])
        self.call(
            "ops.backup", action="Preferences", snapshot=name, token=info["token"]
        )
        self.assertEqual(store.prefs()["interface"], "Modern Workstation")
        with self.assertRaises(ValueError):
            self.call("ops.backup", action="Full", snapshot=name, token=info["token"])
        info = self.call("ops.backup", action="Preview", snapshot=name)
        restored = self.call(
            "ops.backup", action="Full", snapshot=name, token=info["token"]
        )
        self.assertTrue(restored["safety"]["verified"])
        # Restoring a whole environment drops empty inherited Git values in the
        # Windows C runtime. Only change the profile variable owned by this test.
        original = os.environ["PASCAL_DATA_DIR"]
        try:
            os.environ["PASCAL_DATA_DIR"] = restored["profile"]
            store.initialize()
            self.assertEqual(store.items("snippet")["test"], "snapshot marker")
            with store.db() as c:
                self.assertEqual(len(permissions._key(c)), 32)
        finally:
            os.environ["PASCAL_DATA_DIR"] = original
        path.write_bytes(path.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            self.call("ops.backup", action="Preview", snapshot=name)

    def test_upgrade_backup_rollback(self):
        self.switch("")
        store.save("snippet", "keep", "old data")
        with store.db() as c:
            for t in (
                "op_schema",
                "op_config",
                "op_samples",
                "op_links",
                "op_incidents",
                "ai_trials",
                "ai_versions",
            ):
                c.execute("DROP TABLE " + t)
        original = store._operations

        def fail(c):
            original(c)
            raise RuntimeError("stop")

        with patch.object(store, "_operations", fail), self.assertRaises(RuntimeError):
            store.initialize()
        with store.db() as c:
            self.assertFalse(
                c.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='op_schema'"
                ).fetchone()
            )
        self.assertTrue(snapshots.preview(snapshots.inventory()[0]["id"])["verified"])
        store.initialize()
        store.initialize()
        self.assertEqual(store.items("snippet")["keep"], "old data")

    def test_database_and_provider_outage(self):
        c = sqlite3.connect(":memory:")
        c.close()
        self.assertEqual(operations.healthcheck(c)[0], "Unavailable")
        self.dispatch(
            "provider",
            kind="Local",
            model="fixture",
            endpoint="http://127.0.0.1:65532/v1",
        )
        with self.assertRaises(ValueError):
            self.call("ops.reconnect", provider="Local")
        self.assertIn("provider_unavailable", json.dumps(self.sample()["diagnostics"]))

    def test_revocation_and_bound(self):
        self.configure(mode="Supervised")
        with self.assertRaises(ValueError):
            self.call("json.format", text="?")
        incident = self.sample()["incidents"][0]
        for _ in range(3):
            self.call(
                "ops.control", action="Verify", revision="1", incident=incident["id"]
            )
        with self.assertRaises(ValueError):
            self.call(
                "ops.control", action="Verify", revision="1", incident=incident["id"]
            )
        store.update_profile({"modifications": False})
        with self.assertRaises(PermissionError):
            self.configure(mode="Policy")

    def test_policy_idempotency_cache_refresh_rollback(self):
        self.configure(mode="Policy", interval=100)
        with self.assertRaises(ValueError):
            self.call("json.format", text="!")
        i = self.sample()["incidents"][0]
        self.assertEqual(i["status"], "Open")
        self.call("json.format", text="[]")
        for _ in range(2):
            i = self.sample()["incidents"][0]
            self.assertEqual(i["status"], "Verified")
            self.assertEqual(len(i["history"]), 1)
        self.assertIn(
            "rssMiB",
            self.call("ops.control", action="Refresh measurements", revision="1"),
        )
        self.assertEqual(
            self.call("ops.control", action="Rollback", revision="1")["mode"], "Monitor"
        )

    def test_disconnected_worker_and_plugin_fixture(self):
        self.switch("")
        with store.db() as c:
            c.execute(
                "INSERT INTO rm_machines(id,owner,mode,seen,heartbeat,expires,caps) VALUES(?,?,?,?,?,?,?)",
                (
                    "m",
                    permissions.local_identity(),
                    "enabled",
                    time.time() - 60,
                    2,
                    time.time() + 3600,
                    "{}",
                ),
            )
        with patch(
            "pascal.operations.extensions.read",
            side_effect=ValueError("fixture private detail"),
        ):
            data = self.sample()
        self.assertNotIn("fixture private detail", json.dumps(data))
        states = {r["component"]: r["state"] for r in data["health"]}
        self.assertEqual(states["Remote"], "Unavailable")
        self.assertEqual(states["Plugins"], "Unavailable")
        self.assertEqual(states["SQLite"], "Healthy")
        self.assertTrue(any(i["component"] == "Remote" for i in data["incidents"]))

    def test_scheduled_backup_and_protected_paths(self):
        self.switch("")
        self.configure(hours=1, copies=1)
        with patch.dict(operations.TICK, {}, clear=True):
            operations.tick()
            self.assertEqual(len(snapshots.inventory()), 1)
            operations.TICK.clear()
            operations.tick()
            self.assertEqual(len(snapshots.inventory()), 1)
        for path in [
            store.data_dir() / "snapshot.key",
            snapshots.folder() / (snapshots.inventory()[0]["id"] + ".psb"),
        ]:
            with self.assertRaises(PermissionError):
                permissions._protected_path(path)

    def test_model_comparison_fixture(self):
        server = self.connect()
        with projects.use(self.pid):
            cfg = store.items("ai_connections")["Local"]
            cfg["models"] = [
                dict(id=m, features=["Tools"], chat=True, price="Unknown")
                for m in ("fixture", "other")
            ]
            store.save("ai_connections", "Local", cfg)
        results = []
        for n, model in enumerate(("fixture", "other")):
            self.save(
                dict(
                    mode="JSON",
                    provider="Local",
                    model=model,
                    template="Return a number",
                    cases=[dict(expected={"n": 2})],
                ),
                n,
            )
            results.append(self.evaluate(n + 1))
        self.assertEqual([r["model"] for r in server.requests], ["fixture", "other"])
        self.assertEqual(results[0]["dataset"], results[1]["dataset"])
        self.assertEqual(len(self.call("experiment.library")["models"]), 2)
