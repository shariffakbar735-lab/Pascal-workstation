"""SDK, host and approval regressions. All data and private keys are disposable."""

import copy
import json
import sqlite3
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import test_agents
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import pascal_sdk as sdk
from pascal import (
    assistant,
    engine,
    market,
    permissions,
    projects,
    providers,
    store,
    studio,
)
from pascal import (
    extensions as ext,
)
from pascal_sdk.starters import starters


def custom(identifier="line-helper"):
    return (
        sdk.Plugin(
            identifier, "Line helper", "General", "Developer", config={"suffix": "!"}
        )
        .tool(
            "run",
            "Annotate",
            steps=[{"op": "trim"}, {"op": "suffix", "setting": "suffix"}],
        )
        .build()
    )


class Extensions(unittest.TestCase):
    setUp = test_agents.AgentTests.setUp
    manager = test_agents.AgentTests.manager
    grant = test_agents.AgentTests.grant
    register = test_agents.AgentTests.register
    op = test_agents.AgentTests.op
    begin = test_agents.AgentTests.begin
    step = test_agents.AgentTests.step
    wait = test_agents.AgentTests.wait

    def review(self, name, values):
        with self.assertRaises(permissions.PendingApproval) as caught:
            engine.execute(name, values)
        ident = caught.exception.approval_id
        reviewer = permissions.Reviewer("CLI")
        view = reviewer.inspect(ident)
        self.assertEqual(view["tool_id"], name)
        reviewer.decide(ident, "approved", view["review_token"])
        return ident

    def approved(self, name, values):
        return engine.execute(name, values, approval_id=self.review(name, values))

    def change(self, action, **data):
        return self.approved(
            "plugins.change",
            {
                "action": action,
                "revision": str(ext.read()["revision"]),
                "data": json.dumps(data),
            },
        )

    def install(self, m, grants=None, minutes=0):
        self.change("install", manifest=m)
        self.assertFalse(ext.read()["installed"][m["id"]]["grants"])
        self.change(
            "enable",
            id=m["id"],
            grants=m["permissions"] if grants is None else grants,
            minutes=minutes,
            acknowledge=True,
        )

    def test_upgrade_and_rollback_preserve_data(self):
        store.save("workflow", "survivor", [])
        with store.db() as c:
            for t in (
                "extension_schema",
                "extension_state",
                "extension_events",
                "extension_agents",
            ):
                c.execute("DROP TABLE " + t)
            c.execute("CREATE TABLE extension_events(fault)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertIsNone(
                c.execute(
                    "SELECT 1 FROM sqlite_master WHERE name IN ('extension_state','extension_schema')"
                ).fetchone()
            )
            c.execute("DROP TABLE extension_events")
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(
                c.execute("SELECT version FROM extension_schema").fetchone()[0], 1
            )
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())
        self.assertEqual(store.items("workflow")["survivor"], [])

    def test_bad_manifest_and_unauthorized_registration(self):
        for bad in [
            dict(entrypoint="os.system"),
            dict(runtime="python"),
            dict(permissions=[]),
            dict(permissions=["tool.register", "shell"]),
            dict(config={"api_key": "wrong"}),
            dict(tools=[{"handler": "shell.open", "id": "run", "name": "bad"}]),
            dict(id="../bad"),
            dict(version="latest"),
            dict(format="pascal.plugin/2"),
            dict(repository="https://host/path?x=token"),
        ]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                market.check({**custom(), **bad})
        self.assertFalse(ext.specs())

    def test_package_limits_and_references(self):
        for data in [
            b"PK\x03\x04",
            b'{"id":1,"id":2}',
            b'{"x":NaN}',
            b"[" * 1500 + b"]" * 1500,
            b" " * 1000001,
        ]:
            with self.assertRaises(ValueError):
                sdk.loads(data)
        m = custom()
        m["tools"][0]["steps"] = [{"op": "replace", "find": "x", "value": "a" * 250}]
        with self.assertRaises(ValueError):
            sdk.test(m, "run", "x" * 1000)
        with self.assertRaises(ValueError):
            market.unpack(sdk.registry(m, m), ext.read())
        with self.assertRaises(ValueError):
            market.source("http://insecure.test/index.json")

    def test_review_is_one_use_and_inventory_bound(self):
        data = {
            "action": "install",
            "data": json.dumps({"manifest": custom()}),
            "revision": "0",
        }
        aid = self.review("plugins.change", data)
        self.change("install", manifest=custom("other-one"))
        with self.assertRaises((PermissionError, ValueError)):
            engine.execute("plugins.change", data, approval_id=aid)
        with self.assertRaises(PermissionError):
            engine.execute("plugins.change", data, source="Plugin")
        self.assertNotIn("line-helper", ext.read()["installed"])

    def test_install_grants_log_revoke_and_retained_data(self):
        m = starters()["Basic"]
        k = m["id"]
        tool = sdk.package_id(m, "clean")
        self.change("install", manifest=m)
        self.assertNotIn(tool, engine.REGISTRY)
        with self.assertRaises((PermissionError, ValueError)):
            self.change("enable", id=k, grants=["network.access"], acknowledge=True)
        self.change("enable", id=k, grants=m["permissions"], acknowledge=True)
        req = engine.ExecutionRequest(tool, {"text": "a\na"})
        pending = engine.prepare(req)
        self.assertEqual(pending[0].plugin_id, k)
        self.assertEqual(engine.execute_request(req).value, "a")
        self.assertTrue(
            any(
                x["message"] == "Cleaned a document."
                for x in ext.inspect({"action": "list"})["logs"]
            )
        )
        self.change("revoke", id=k)
        with self.assertRaises(PermissionError):
            engine.execute_prepared(*pending)
        with self.assertRaises(PermissionError):
            engine.execute_request(req)
        self.change("uninstall", id=k)
        self.assertIn(k, ext.read()["retained"])

    def test_config_update_rollback_and_repair(self):
        m = custom()
        self.install(m)
        k = m["id"]
        self.change("configure", id=k, config={"suffix": "?"})
        self.assertEqual(
            engine.execute(sdk.package_id(m, "run"), {"text": " Hi "}), "Hi?"
        )
        new = copy.deepcopy(m)
        new.update(
            version="1.1.0",
            config_version=2,
            config={"mark": "."},
            migrate={"suffix": "mark"},
        )
        new["tools"][0]["steps"][-1]["setting"] = "mark"
        self.change("update", manifest=new)
        r = ext.read()["installed"][k]
        self.assertEqual(r["config"], {"mark": "?"})
        self.assertFalse(r["enabled"])
        self.change("rollback", id=k)
        self.assertEqual(ext.read()["installed"][k]["config"], {"suffix": "?"})
        self.change("repair", manifest=m)
        self.assertFalse(ext.read()["installed"][k]["enabled"])

    def test_dependency_bounds_missing_cycles_and_removal(self):
        m = custom()
        child = custom("needs-parent")
        child["dependencies"] = {"line-helper": {"min": "1.0.0", "max": "1.9.0"}}
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.change("install", manifest=child)
        self.install(m)
        self.install(child)
        for new, msg in [
            ({**m, "version": "2.0.0"}, "conflict"),
            (
                {
                    **m,
                    "version": "1.1.0",
                    "dependencies": {"needs-parent": {"min": "1.0.0"}},
                },
                "Circular",
            ),
        ]:
            with self.assertRaisesRegex(ValueError, msg):
                self.change("update", manifest=new)
        with self.assertRaisesRegex(ValueError, "Required by"):
            self.change("uninstall", id=m["id"])
        self.change("disable", id=m["id"])
        self.assertNotIn(sdk.package_id(child, "run"), engine.REGISTRY)

    def test_signature_pin_and_content_tampering(self):
        m = custom()
        signed = sdk.sign(m, Ed25519PrivateKey.generate())
        fp = sdk.verify(signed)
        self.assertEqual(market.label(m, ext.read()), "Unverified")
        self.assertEqual(market.label(signed, ext.read()), "Community")
        self.change("pin", fingerprint=fp, publisher=m["publisher"])
        self.assertEqual(market.label(signed, ext.read()), "Verified publisher")
        self.install(signed)
        with self.assertRaises(ValueError):
            market.check(dict(signed, description="changed"))
        self.change("unpin", fingerprint=fp)
        self.assertFalse(ext.specs())
        self.assertEqual(market.label(starters()["Basic"], ext.read()), "Official")

    def test_compatibility_and_expired_grants(self):
        invalid = {**custom(), "pascal": {"min": "99.0.0"}}
        with self.assertRaisesRegex(ValueError, "Incompatible"):
            self.change("install", manifest=invalid)
        self.install(custom(), minutes=1)
        self.assertTrue(ext.specs())
        with patch(
            "pascal.extensions.time.time",
            return_value=ext.read()["installed"]["line-helper"]["expires"] + 1,
        ):
            self.assertFalse(ext.specs())

    def test_local_repository_and_direct_import(self):
        folder = self.root / "market"
        folder.mkdir()
        path = folder / "plugin.json"
        path.write_bytes(sdk.canonical(custom()))
        for src in (path, folder):
            items = self.approved("plugins.discover", {"location": str(src)})[
                "packages"
            ]
            self.assertEqual(items[0]["manifest"], custom())
        self.install(items[0]["manifest"])
        self.assertEqual(
            engine.execute("plugins.list")["installed"][0]["id"], "line-helper"
        )

    def test_github_repository_route_and_network_denial(self):
        url = "github:example/team@main"
        with patch.object(
            providers, "fetch", return_value=(sdk.registry(custom()), {})
        ) as request:
            self.assertEqual(
                self.approved("plugins.discover", {"location": url})["packages"][0][
                    "manifest"
                ],
                custom(),
            )
            self.assertEqual(
                request.call_args.args[1:3],
                ("https://raw.githubusercontent.com", "/example/team/main/index.json"),
            )
            store.update_profile({"network": False})
            with self.assertRaises(PermissionError):
                engine.execute("plugins.discover", {"location": url})
            self.assertEqual(request.call_count, 1)

    def test_project_file_and_scope_enforcement(self):
        pid = self.register()
        m = (
            sdk.Plugin("project-hash", "Project hash", "Development", "Local")
            .tool("digest", "Hash project file", "files.hash")
            .build()
        )
        tid = sdk.package_id(m, "digest")
        with projects.use(pid):
            self.install(m, ["tool.register"])
            self.assertNotIn(tid, engine.REGISTRY)
            self.change("enable", id=m["id"], grants=m["permissions"], acknowledge=True)
            with self.assertRaises((PermissionError, ValueError)):
                engine.execute(tid, {"path": "../outside.txt"})
            self.assertTrue(self.approved(tid, {"path": "source.py"}))
        self.assertNotIn(tid, engine.REGISTRY)
        with projects.use(self.register("Beta")):
            self.assertFalse(ext.specs())

    def test_machine_permission_and_denied_remote_target(self):
        m = (
            sdk.Plugin("peer-test", "Peer", "Infrastructure", "Dev")
            .tool("peer", "Peer", "remote.run")
            .build()
        )
        self.install(m, ["tool.register", "network.access"])
        self.assertFalse(ext.specs())
        self.change("enable", id=m["id"], grants=m["permissions"], acknowledge=True)
        with self.assertRaises((PermissionError, ValueError)) as denied:
            engine.execute(
                sdk.package_id(m, "peer"),
                {"machine": "unknown", "operation": "system.info"},
            )
        self.assertNotIsInstance(denied.exception, permissions.PendingApproval)

    def test_vault_origin_and_no_secret_in_exports(self):
        token = uuid4().hex
        m = (
            sdk.Plugin("credential-test", "Read status", "General", "Dev")
            .tool(
                "lookup",
                "Read status",
                "api.get",
                url="https://service.example/status",
                credential="alias",
            )
            .build()
        )
        with (
            projects.use(self.register(network=True)),
            patch("keyring.set_password"),
            patch("keyring.get_password", return_value=token),
            patch.object(providers, "fetch", return_value=({"ok": True}, {})) as fetch,
        ):
            self.install(m)
            tid = sdk.package_id(m, "lookup")
            projects.secret("store", "alias", "https://other.example", token)
            with self.assertRaises(PermissionError):
                self.approved(tid, {})
            fetch.assert_not_called()
            projects.secret("store", "alias", "https://service.example", token)
            self.assertEqual(self.approved(tid, {}), {"ok": True})
            self.assertEqual(
                fetch.call_args.args[3]["Authorization"], "Bearer " + token
            )
            self.assertNotIn(token, json.dumps(ext.inspect({"action": "list"})))
            fetch.return_value = ({"reflected": token}, {})
            with self.assertRaises(ValueError):
                self.approved(tid, {})

    def test_adapter_discovery_chat_and_revoke(self):
        m = starters()["Provider"]
        self.install(m)
        name = next(iter(ext.available_providers()))
        self.assertIn(name, providers.manage({"action": "list"})["catalog"])
        with (
            patch.object(providers, "targets", return_value="203.0.113.1"),
            patch("keyring.set_password"),
            patch("keyring.get_password", return_value="fixture-token"),
            patch.object(providers, "fetch") as fetch,
        ):
            fetch.return_value = ({"data": [{"id": "example-chat"}]}, {})
            providers.manage(
                dict(
                    action="connect",
                    kind=name,
                    key="fixture-token",
                    model="example-chat",
                )
            )
            self.assertEqual(fetch.call_args.args[2], "/models")
            fetch.return_value = ({"choices": [{"message": {"content": "Hello"}}]}, {})
            self.assertEqual(assistant.respond("Hi")["reply"], "Hello")
            self.assertEqual(fetch.call_args.args[2], "/chat/completions")
            self.change("disable", id=m["id"])
            with self.assertRaises(PermissionError):
                assistant.respond("Hi")
            self.assertEqual(fetch.call_count, 2)

    def test_agent_grants_and_supervised_execution(self):
        m = starters()["Custom agent"]
        self.install(m)
        aid = ext.read()["installed"][m["id"]]["agents"][0]
        agent = next(a for a in self.manager("list")["agents"] if a["id"] == aid)
        self.assertEqual(agent["available"], [])
        tid = sdk.package_id(m, "sort")
        self.grant(agent, tid)
        result = self.wait(self.begin(self.step(tid, {"text": "z\na\nz"}, agent)))
        self.assertEqual(result["state"], "completed")
        self.assertEqual(
            result["tasks"][0]["result"]["evidence"]["observation"], "a\nz"
        )
        self.change("disable", id=m["id"])
        self.assertNotIn(aid, [a["id"] for a in self.manager("list")["agents"]])

    def test_studio_node_and_timer_withdrawal(self):
        m = starters()["Workflow node"]
        self.install(m)
        tid = sdk.package_id(m, "branch")
        doc = {
            "name": "Branch",
            "nodes": [{"id": "branch", "kind": tid, "args": {"text": "$input"}}],
        }
        ref = studio.save(doc)
        oid = self.app.dispatch(
            "studio", dict(action="start", **ref, text="My Task", nonce=uuid4().hex)
        )
        obj = self.wait(oid)
        self.assertEqual(obj["state"], "completed")
        self.assertEqual(
            obj["tasks"][0]["result"]["evidence"]["observation"], "feature/my-task"
        )
        timer = ext.catalog(ext.read())["triggers"][0]
        studio.schedule(dict(**ref, extension=timer["id"], seconds=timer["seconds"]))
        self.change("disable", id=m["id"])
        with self.assertRaisesRegex(ValueError, "Missing or incompatible"):
            studio.validate(doc)
        with store.db() as c:
            self.assertEqual(studio.load(c, **ref), doc)
            self.assertFalse(c.execute("SELECT 1 FROM studio_triggers").fetchone())

    def test_sdk_examples_and_workspace_panels(self):
        root = Path(__file__).resolve().parents[1] / "pascal_sdk/examples"
        samples = starters()
        self.assertGreaterEqual(len(samples), 10)
        for m in samples.values():
            self.assertEqual(
                sdk.loads((root / (m["id"] + ".pascal.json")).read_bytes()), m
            )
            market.check(m)
        self.install(samples["Development tool"])
        self.assertEqual(
            engine.execute(
                "ext.json-normalizer.normalize.v1", {"text": '{"z":0, "a":1}'}
            ),
            '{"a":1,"z":0}',
        )
        self.assertEqual(
            ext.catalog(ext.read())["panels"][0]["workspace"], "Development"
        )
        self.change("disable", id="json-normalizer")
        self.assertFalse(ext.catalog(ext.read())["panels"])

    def test_isolated_workbench_and_errors(self):
        m = custom()
        data = dict(action="test", text=json.dumps(m), tool="run", input="ok")
        self.assertEqual(self.app.dispatch("extensions", data), "ok!")
        with self.assertRaises(ValueError):
            self.app.dispatch("extensions", dict(data, tool="invalid"))
        self.assertEqual(ext.read()["revision"], 0)
        self.assertEqual(ext.specs(), [])

    def test_broker_requires_engine_and_current_approval(self):
        m = starters()["Infrastructure"]
        self.install(m)
        tool = sdk.package_id(m, "host")
        with self.assertRaises(PermissionError):
            ext.handler(engine.REGISTRY[tool])()
        with self.assertRaises(PermissionError):
            engine.execute_request(
                engine.ExecutionRequest("system.info", plugin_id=m["id"])
            )
        aid = self.review(tool, {})
        self.change("disable", id=m["id"])
        self.change("enable", id=m["id"], grants=m["permissions"], acknowledge=True)
        with self.assertRaises(PermissionError):
            engine.execute(tool, approval_id=aid)
        self.assertTrue(self.approved(tool, {}))

    def test_release_data_export_backup_restore(self):
        m = starters()["Custom tool"]
        self.install(m)
        tid = sdk.package_id(m, "label")
        self.assertEqual(
            self.approved(tid, {"text": "Security Patch"}), "release-security-patch"
        )
        self.change("uninstall", id=m["id"])
        data = ext.read()["retained"][m["id"]]
        self.assertEqual(data["data"]["executions"], 1)
        self.change("install", manifest=m)
        self.change("restore", **data)
        self.assertEqual(ext.read()["installed"][m["id"]]["data"], data["data"])

    def test_knowledge_search_and_system_boundary(self):
        m = starters()["Knowledge connector"]
        self.install(m)
        tid = sdk.package_id(m, "search")
        results = self.approved(tid, {"text": "absent"})
        self.assertEqual(results["count"], 0)
        self.change("revoke", id=m["id"])
        self.assertNotIn(tid, engine.REGISTRY)

    def test_development_and_infrastructure_grants(self):
        m = (
            sdk.Plugin("local-tools", "Host inventory", "Development", "Author")
            .tool("tools", "Find tools", "dev.tools")
            .build()
        )
        self.install(m)
        self.assertTrue(self.approved(sdk.package_id(m, "tools"), {}))
        n = (
            sdk.Plugin(
                "infra-tools", "Infrastructure inventory", "Infrastructure", "Author"
            )
            .tool("health", "Inspect", "infra.inspect")
            .build()
        )
        self.install(n)
        with self.assertRaises(PermissionError):
            engine.execute(sdk.package_id(n, "health"), {"action": "Health"})

    def test_workbench_trace_and_state_tamper(self):
        m = custom()
        trace = self.app.dispatch(
            "extensions",
            dict(action="debug", text=json.dumps(m), tool="run", input=" x "),
        )
        self.assertEqual([s["preview"] for s in trace], ["x", "x!"])
        self.install(m)
        with store.db() as c:
            c.execute("UPDATE extension_state SET state='invalid'")
        with self.assertRaises(Exception):
            engine.execute(sdk.package_id(m, "run"), {"text": "x"})
