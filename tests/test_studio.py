"""Phase 11 acceptance. All state and provider responses are disposable."""

import json
import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import legacy_schema
import test_agents

from pascal import (
    agents,
    assistant,
    durable,
    engine,
    projects,
    providers,
    store,
    studio,
)
from pascal import (
    orchestration as graph,
)


def node(k, i="first", deps=(), **kwargs):
    return dict(id=i, kind=k, args=kwargs, depends=list(deps))


def doc(*nodes, **kwargs):
    return dict(name="Sample", nodes=list(nodes), **kwargs)


class Studio(unittest.TestCase):
    setUp = test_agents.AgentTests.setUp
    manager = test_agents.AgentTests.manager
    op = test_agents.AgentTests.op
    wait = test_agents.AgentTests.wait
    register = test_agents.AgentTests.register
    switch = test_agents.AgentTests.switch
    grant = test_agents.AgentTests.grant
    review = test_agents.AgentTests.review

    def call(self, action, **kw):
        return self.app.dispatch("studio", dict(action=action, **kw))

    def start(self, d, **kw):
        return self.call("start", **self.call("save", doc=d), nonce=uuid4().hex, **kw)

    def test_upgrade_11_atomic(self):
        store.save("workflow", "original", [{"tool": "system.info"}])
        with store.db() as c:
            legacy_schema.drop_studio(c)
            c.execute("PRAGMA user_version=11")
            c.execute("CREATE TABLE studio_triggers(fault)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 11)
            self.assertFalse(
                c.execute(
                    "SELECT 1 FROM sqlite_master WHERE name LIKE 'studio_%' AND name!='studio_triggers'"
                ).fetchall()
            )
            c.execute("DROP TABLE studio_triggers")
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual(store.items("workflow")["original"], [{"tool": "system.info"}])

    def test_versions_sealing_and_stale_edit(self):
        d = doc(node("input"), variables={"city": "private-marker"})
        v = self.call("save", doc=d)
        v2 = self.call("save", doc=dict(d, name="Second"), **v)
        store.initialize()
        self.assertEqual(self.call("load", **v), d)
        self.assertEqual(v2["version"], 2)
        with self.assertRaises(ValueError):
            self.call("save", doc=d, **v)
        with store.db() as c:
            self.assertNotIn(
                "private-marker",
                str(c.execute("SELECT content FROM studio_versions").fetchone()[0]),
            )
        self.switch(self.register())
        self.assertFalse(self.call("list")["versions"])
        with self.assertRaises(PermissionError):
            self.call("load", **v)

    def test_import_and_tool_boundaries(self):
        for d in [
            doc(node("unknown.tool")),
            doc(node("approval", deps=["first"])),
            doc(node("output", value="$missing")),
            doc(node("input"), grants=["all"]),
            doc(node("api.send", url="https://example.test", token="secret")),
            doc(node("transform", repeat="21")),
            doc(node("wait", seconds="-1")),
            doc(node("input"), variables={"key": "sk-1234567890123456789"}),
            doc(node("input"), mode="Durable"),
        ]:
            with self.subTest(d=d), self.assertRaises((PermissionError, ValueError)):
                studio.save(d)
        with self.assertRaises(PermissionError):
            engine.execute("studio.approve", dict(message="x"))
        with self.assertRaises(PermissionError):
            self.op(
                "plan",
                title="bypass",
                tasks=[dict(tool="studio.node", args={}, agent_id=self.custom["id"])],
            )
        self.assertFalse(self.op("inspect"))

    def test_transform_script_and_branch(self):
        store.save("script", "hash", 'hash.text {"text":"$input"}')
        self.assertEqual(
            self.call("expand", kind="script", name="hash")["nodes"][0]["kind"],
            "hash.text",
        )
        d = doc(
            node("transform", mode="append", suffix="!", repeat="2", value="$var:x"),
            node("condition", "test", ["first"], value="$first", contains="!!"),
            dict(
                node("output", "good", ["test", "first"], value="$first"),
                when="test:yes",
            ),
            dict(
                node("validate", "bad", ["test"], contains="impossible"), when="test:no"
            ),
            variables={"x": "Hi"},
        )
        result = self.wait(self.start(d))
        self.assertEqual(result["state"], "completed")
        self.assertEqual(
            result["tasks"][2]["result"]["evidence"]["observation"], "Hi!!"
        )
        self.assertEqual(result["tasks"][3]["result"]["evidence"]["tool"], "skipped")

    def test_parallel_and_parent_runs(self):
        d = doc(
            node("wait", seconds="2"),
            node("wait", "second", seconds="2"),
            node("hash.text", "digest", ["first", "second"], text="$input"),
        )
        oid = self.start(d, text="hi")
        self.wait(oid, lambda o: sum(t["state"] == "running" for t in o["tasks"]) == 2)
        a, b, c = self.wait(oid)["tasks"]
        self.assertEqual(c["parent"], a["id"])
        self.assertEqual(set(c["dependencies"]), {a["id"], b["id"]})
        self.assertEqual(c["runs"][1]["parent_run_id"], c["runs"][0]["run_id"])

    def test_agent_grant_and_revocation(self):
        d = doc(
            node("input"),
            dict(
                node("agent", "worker", ["first"], text="$first"),
                tool="hash.text",
                agent=self.custom["id"],
            ),
        )
        meta = self.call("save", doc=d)
        oid = self.call("start", **meta, text="study", nonce="1" * 32)
        self.assertEqual(self.wait(oid)["state"], "completed")
        with self.assertRaises(ValueError):
            self.call("start", **meta, text="study", nonce="1" * 32)
        self.grant(self.custom)
        with self.assertRaises(PermissionError):
            self.call("start", **meta, text="study", nonce="2" * 32)

    def test_gate_reject_and_retry(self):
        oid = self.start(doc(node("approval"), node("input", "then", ["first"])))
        self.review(oid, "studio.approve", "rejected")
        report = self.wait(oid)
        self.assertEqual(report["state"], "failed")
        self.assertEqual(report["tasks"][1]["state"], "blocked")
        self.op("retry", id=oid, task=report["tasks"][0]["id"])
        self.review(oid, "studio.approve")
        self.assertEqual(self.wait(oid)["state"], "completed")

    def test_manual_pause_cancel(self):
        oid = self.start(doc(node("wait", seconds="20")), debug=True)
        self.op("pause", id=oid)
        report = self.op("inspect", id=oid)
        self.assertEqual(report["tasks"][0]["state"], "waiting")
        self.op("resume", id=oid)
        self.op("initiate", id=oid, task=report["tasks"][0]["id"])
        self.wait(oid, lambda o: o["tasks"][0]["state"] == "running")
        self.op("cancel", id=oid)
        self.assertEqual(self.wait(oid)["state"], "cancelled")

    def test_interrupted_receipt_recovery(self):
        oid = self.start(doc(node("input")), debug=True)
        with store.db() as c:
            c.execute("UPDATE objectives SET pid=-1,birth=0 WHERE id=?", (oid,))
            c.execute(
                "UPDATE agent_tasks SET state='running' WHERE objective=?", (oid,)
            )
            with patch("pascal.lifecycle._alive", return_value=False):
                graph.recover_locked(c)
        report = self.op("inspect", id=oid)
        self.assertEqual(report["state"], "interrupted")
        self.assertEqual(len(self.call("list")["history"]), 1)

    def test_schedule_and_event(self):
        self.switch(self.register())
        meta = self.call("save", doc=doc(node("input")))
        uid = self.call("schedule", **meta, seconds=60)
        self.call("schedule", **meta, watch="readme.txt")
        with self.assertRaises(PermissionError):
            self.call("schedule", **meta, watch="../outside")

        def poll():
            with store.db() as c:
                c.execute("UPDATE studio_triggers SET due=0")
            studio.tick(self.app.coordinator)
            return self.call("list")["history"]

        first = poll()
        self.assertEqual(len(first), 1)
        self.wait(first[0]["reference"])
        self.call("remove", id=uid)
        (self.root / "Alpha" / "readme.txt").write_text("edited file")
        records = poll()
        self.assertEqual(len(records), 2)
        self.wait(records[0]["reference"])
        self.assertEqual(len(poll()), 2)

    def test_protected_project_files(self):
        self.switch(self.register())
        d = doc(node("files.hash", path="readme.txt"))
        oid = self.start(d)
        self.review(oid, "files.hash")
        self.assertEqual(self.wait(oid)["state"], "completed")
        with self.assertRaises(PermissionError):
            studio.save(doc(node("files.hash", path=".env")))

    def test_reviewed_infrastructure_health(self):
        oid = self.start(doc(node("infra.inspect", action="Health")))
        self.review(oid, "infra.inspect")
        t = self.wait(oid)["tasks"][0]
        self.assertEqual(t["state"], "completed", t["error"])
        self.assertIn("memory_total", str(t["result"]))

    def test_development_test_recipe(self):
        self.switch(self.register(modifications=True, network=True))
        oid = self.start(
            doc(node("dev.run", recipe="Python syntax", source="source.py"))
        )
        self.review(oid, "dev.run")
        t = self.wait(oid)["tasks"][0]
        self.assertEqual(t["state"], "completed", t["error"])
        self.assertEqual(t["runs"][-1]["tool_id"], "dev.run")

    def test_preflight_network_denial(self):
        store.update_profile({"network": False})
        with self.assertRaises(PermissionError):
            studio.save(doc(node("api.send", url="https://example.test")))
        self.assertFalse(self.call("list")["versions"])

    def test_durable_example_import_and_publication(self):
        path = (
            Path(__file__).resolve().parents[1] / "docs/PHASE-11-DURABLE-EXAMPLE.json"
        )
        example = json.loads(path.read_text(encoding="utf-8"))
        definition = self.call("validate", doc=example)
        first, second = definition["steps"]
        self.assertEqual(first["config"], {"mode": "upper"})
        self.assertEqual(second["config"], {"source": first["key"], "suffix": "!"})
        saved = self.call("save", doc=example)
        loaded = self.call("load", **saved)
        self.assertEqual(loaded, example)
        self.assertEqual(durable.definition(loaded), definition)

    def test_durable_rejects_unknown_self_and_forward_references(self):
        for source in ("missing", "report", "finish", "", "$format", 1):
            with self.subTest(source=source):
                invalid = doc(
                    node("text.transform", "format"),
                    node("text.concatenate", "report", ["format"], source=source),
                    node("text.transform", "finish", ["report"]),
                    mode="Durable",
                )
                for action in ("validate", "save"):
                    with self.assertRaisesRegex(ValueError, "earlier native source"):
                        self.call(action, doc=invalid)
        self.assertEqual(self.call("list")["versions"], [])

    def test_durable_preserves_input_selection_across_saved_versions(self):
        # An omitted source intentionally reads workflow input, even with depends.
        legacy = doc(
            node("text.transform", "format", mode="upper"),
            node("text.concatenate", "report", ["format"], suffix="!"),
            mode="Durable",
        )
        original = self.call("save", doc=legacy)
        updated = self.call("load", **original)
        updated["nodes"][1]["args"]["source"] = "format"
        revision = self.call("save", doc=updated, **original)
        store.initialize()
        self.assertEqual(self.call("load", **original), legacy)
        self.assertEqual(self.call("load", **revision), updated)
        self.assertNotIn("source", durable.definition(legacy)["steps"][1]["config"])
        self.assertEqual(
            durable.definition(updated)["steps"][1]["config"]["source"], "format"
        )

    def test_native_validation_and_outage(self):
        with self.assertRaises(ValueError):
            studio.save(
                doc(node("math.add"), node("math.multiply", "other"), mode="Durable")
            )
        with self.assertRaises(ValueError):
            durable.health("80")
        with patch.object(durable, "request", side_effect=[{"version": "9"}, []]):
            self.assertFalse(durable.health("8001")["compatible"])
        with self.assertRaises(PermissionError):
            durable.timeline("8001", "foreign")
        self.assertEqual(
            self.wait(self.start(doc(node("input"))))["state"], "completed"
        )


class ProviderCenter(unittest.TestCase):
    setUp = test_agents.AgentTests.setUp
    manager = test_agents.AgentTests.manager
    grant = test_agents.AgentTests.grant
    register = test_agents.AgentTests.register
    switch = test_agents.AgentTests.switch

    def vault(self):
        data = {}
        self.enterContext(
            patch.object(
                providers.keyring,
                "get_password",
                side_effect=lambda s, k: data.get((s, k)),
            )
        )
        self.enterContext(
            patch.object(
                providers.keyring,
                "set_password",
                side_effect=lambda s, k, v: data.update({(s, k): v}),
            )
        )
        self.enterContext(
            patch.object(
                providers.keyring,
                "delete_password",
                side_effect=lambda s, k: data.pop((s, k)),
            )
        )
        return data

    def call(self, action, kind="OpenRouter", **d):
        return self.app.dispatch("providers", dict(action=action, kind=kind, **d))

    def test_discovery_auth_usage_and_price(self):
        def fetch(kind, base, path, headers):
            self.assertEqual(headers["Authorization"], "Bearer fixture-key")
            self.assertTrue(base.startswith("https://openrouter.ai/"))
            if path == "/key":
                return {"data": {"usage": 3, "label": "private"}}, {}
            return {
                "data": [
                    dict(
                        id="test/free",
                        pricing=dict(prompt="0", completion="0"),
                        context_length=128000,
                        supported_parameters=[
                            "tools",
                            "reasoning",
                            "structured_outputs",
                        ],
                        architecture={
                            "input_modalities": ["image"],
                            "output_modalities": ["text"],
                        },
                    ),
                    dict(id="test/paid", pricing=dict(prompt="0.1", completion="0.3")),
                    dict(id="fixture-key"),
                ]
            }, {"retry-after": "30"}

        with patch.object(providers, "fetch", side_effect=fetch):
            info = self.call("test", key="fixture-key")
        self.assertEqual(len(info["models"]), 2)
        free, paid = info["models"]
        self.assertIn("Free with limits", free["price"])
        self.assertIn("Paid", paid["price"])
        self.assertTrue(
            {"Vision", "Tools", "Reasoning", "Structured output", "Text"}
            <= set(free["features"])
        )
        self.assertEqual(info["usage"], {"usage": 3})
        self.assertNotIn("fixture-key", json.dumps(info))
        self.assertFalse(providers.accounts())

    def test_model_selection_and_paid_fallback_opt_in(self):
        self.vault()
        with patch.object(
            providers,
            "fetch",
            return_value=({"data": [{"id": "chat"}, {"id": "embedding"}]}, {}),
        ):
            with self.assertRaises(ValueError):
                self.call("connect", "Groq", key="temporary", model="embedding")
            self.call("connect", "OpenAI", key="temporary", model="chat")
            self.call("fallback", "OpenAI")
            self.call("workflow", "OpenAI")
            self.call("connect", "Groq", key="different", model="chat")
        self.assertEqual(providers.selected("workflow")["kind"], "OpenAI")
        with patch.object(
            assistant, "complete", side_effect=ValueError("quota")
        ) as model:
            with self.assertRaises(ValueError):
                assistant.respond("test")
            self.assertEqual(model.call_count, 1)
        self.assertEqual(agents.provider()["kind"], "Groq")
        self.call("disable", "Groq")
        self.assertFalse(agents.provider())
        self.assertIsNone(providers.selected("provider"))
        self.call("enable", "Groq")
        self.call("provider", "Groq")
        self.assertEqual(agents.provider()["kind"], "Groq")

    def test_vault_replacement_revocation_and_project_isolation(self):
        keys = self.vault()
        alpha, beta = self.register(network=True), self.register("Beta", network=True)
        self.switch(alpha)
        with patch.object(
            providers, "fetch", return_value=({"data": [{"id": "chat"}]}, {})
        ):
            for secret in ("fixture-original", "fixture-replaced"):
                self.call("connect", "Cerebras", key=secret, model="chat")
                self.assertEqual(list(keys.values()), [secret])
                self.assertNotIn(secret, json.dumps(self.call("list")))
                for p in store.data_dir().glob("workstation.sqlite3*"):
                    self.assertNotIn(secret.encode(), p.read_bytes())
        with projects.use(alpha):
            cfg = agents.provider()
            self.assertEqual(providers.secret(cfg), "fixture-replaced")
        self.switch(beta)
        with projects.use(beta):
            self.assertFalse(providers.accounts())
            with self.assertRaises(ValueError):
                providers.secret(cfg)
        self.switch(alpha)
        self.call("remove", "Cerebras")
        self.assertFalse(keys)
        self.assertFalse(agents.provider())

    def test_reject_private_endpoint_and_mixed_dns(self):
        for addr in [
            "http://example.com",
            "https://a:b@example.com",
            "https://example.com/?x=1",
            "https://127.0.0.1",
            "https://169.254.169.254",
            "https://[::1]",
            "https://10.0.0.1",
            "https://[::ffff:127.0.0.1]",
        ]:
            with (
                self.subTest(addr=addr),
                self.assertRaises((ValueError, PermissionError)),
            ):
                providers.endpoint("Compatible", addr)
        with (
            patch(
                "socket.getaddrinfo",
                return_value=[
                    (0, 0, 0, 0, ("8.8.8.8", 443)),
                    (0, 0, 0, 0, ("192.168.0.1", 443)),
                ],
            ),
            self.assertRaises(PermissionError),
        ):
            providers.endpoint("Compatible", "https://fixture.invalid")
        with self.assertRaises(ValueError):
            providers.endpoint("Local", "http://localhost.example.com:1234")

    def test_http_errors_never_save_key_or_echo_body(self):
        for code in (401, 403, 404, 429, 503, 302):
            with (
                self.subTest(code=code),
                patch.object(providers, "targets", return_value="8.8.8.8"),
                patch("http.client.HTTPSConnection") as transport,
            ):
                r = transport.return_value.getresponse.return_value
                r.status = code
                with self.assertRaisesRegex(ValueError, str(code)):
                    self.call("connect", "Groq", model="m", key="test-secret")
                r.read.assert_not_called()
                self.assertFalse(agents.provider())

    def test_gemini_catalog_and_unsupported_chat(self):
        with patch.object(
            providers,
            "fetch",
            return_value=(
                {
                    "models": [
                        dict(
                            name="models/alpha",
                            supportedGenerationMethods=["embedContent"],
                        )
                    ]
                },
                {},
            ),
        ) as fetch:
            result = self.call("test", "Gemini", key="private-fixture")
            self.assertEqual(
                fetch.call_args.args[3], {"x-goog-api-key": "private-fixture"}
            )
            self.assertFalse(result["models"][0]["chat"])
            self.assertEqual(result["models"][0]["id"], "alpha")

    def test_generated_invalid_operation_does_not_execute(self):
        assistant.configure("Local", "fixture", "http://127.0.0.1:11434/v1", "")
        with patch.object(
            assistant, "complete", return_value=json.dumps(doc(node("shell.open")))
        ):
            with self.assertRaises(ValueError):
                studio.generate(
                    "Local", "http://127.0.0.1:11434/v1", "fixture", "try a tool"
                )
        self.assertFalse(graph.inspect())
