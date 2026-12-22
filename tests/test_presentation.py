"""Phase 13 profile and dashboard tests use disposable local databases."""

import json
import os
import tempfile
import unittest
from pathlib import Path

from pascal import permissions, presentation, projects, store
from pascal.desktop import Desktop


class PresentationTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        # Restoring the full environment drops empty Git variables on Windows.
        old = os.environ.get("PASCAL_DATA_DIR")
        if old is None:
            self.addCleanup(os.environ.pop, "PASCAL_DATA_DIR", None)
        else:
            self.addCleanup(os.environ.__setitem__, "PASCAL_DATA_DIR", old)
        os.environ["PASCAL_DATA_DIR"] = str(self.root / "data")
        self.app = Desktop()
        self.addCleanup(self.app.close)
        self.call = self.app.dispatch

    def project(self):
        path = self.root / "fixture"
        path.mkdir()
        return projects.register("Fixture", str(path))["id"]

    def test_defaults_are_additive(self):
        self.assertEqual(presentation.preferences({})["experience"], "Simple")
        before = {
            "level": "Advanced",
            "theme": "Classic dark",
            "legacy": {"a": 1},
            "network": False,
        }
        store.update_profile(before)
        for _ in range(2):
            store.initialize()
            self.assertEqual(
                presentation.preferences(store.prefs())["experience"], "Advanced"
            )
        self.assertEqual(store.prefs(), before)
        new = self.call(
            "prefs", {"interface": "Modern Workstation", "experience": "Simple"}
        )
        self.assertEqual(new["theme"], "Classic dark")
        self.assertEqual(new["legacy"], before["legacy"])
        self.assertFalse(new["network"])
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertEqual(
                c.execute("SELECT version FROM extension_schema").fetchone()[0], 1
            )

    def test_invalid_change_is_atomic(self):
        self.call("prefs", {"fontSize": "15"})
        old = store.prefs()
        for key in presentation.CHOICES:
            with self.assertRaises(ValueError):
                self.call("prefs", {"theme": "Classic dark", key: "not-a-choice"})
            self.assertEqual(store.prefs(), old)

    def test_appearance_preserves_policy_and_session(self):
        pid = self.project()
        self.call("project_switch", {"id": pid})
        with projects.use(pid), store.db() as c:
            policy = permissions._policy(c)
        for style in presentation.CHOICES["interface"]:
            for level in presentation.CHOICES["experience"]:
                self.call("prefs", {"interface": style, "experience": level}, epoch=1)
                with projects.use(pid), store.db() as c:
                    self.assertEqual(permissions._policy(c), policy)
                self.assertEqual(self.app.epoch, 1)
                self.assertEqual(self.app.project_id, pid)
        with self.assertRaises(PermissionError):
            self.call("prefs", {"network": True})
        with self.assertRaises(PermissionError):
            self.call("pin_tool", {"tool": "hash.text", "pinned": True}, epoch=0)

    def test_pins_per_project_and_restart(self):
        pid = self.project()
        self.call("pin_tool", {"tool": "hash.text", "pinned": False})
        self.call("project_switch", {"id": pid})
        for _ in range(2):
            self.call("pin_tool", {"tool": "ip.calculate", "pinned": True})
        store.initialize()
        with projects.use(pid):
            self.assertEqual(presentation.pins().count("ip.calculate"), 1)
            self.assertIn("hash.text", presentation.pins())
        self.assertNotIn("ip.calculate", presentation.pins())
        self.assertNotIn("hash.text", presentation.pins())

    def test_pins_cannot_execute_or_inject_actions(self):
        for data in (
            {"tool": "unknown", "pinned": True},
            {"tool": "api.send", "pinned": "True"},
            {"tool": "api.send", "pinned": True, "args": {}},
        ):
            with self.assertRaises(ValueError):
                self.call("pin_tool", data)
        self.assertEqual(self.call("runs", {}), [])

    def test_scope_and_availability(self):
        pid = self.project()
        self.call("prefs", {"network": False})
        state = self.call("state", {})
        self.assertIn("dns.lookup", state["unavailable"])
        self.assertIn("dev.run", state["unavailable"])
        self.call("project_switch", {"id": pid})
        state = self.call("state", {})
        self.assertIn("system.processes", state["unavailable"])
        self.assertEqual(state["unavailable"]["dev.run"], "Modifications disabled")
        projects.configure(pid, {"modifications": True})
        state = self.call("state", {})
        self.assertNotIn("dev.run", state["unavailable"])
        self.assertNotIn("hash.text", state["unavailable"])

    def test_overview_obeys_scope_does_not_leak_inputs(self):
        pid = self.project()
        self.call(
            "run", {"id": "hash.text", "args": {"text": "private-fixture-string"}}
        )
        global_summary = self.call("overview", {})
        self.assertEqual(global_summary["history"][0]["tool"], "hash.text")
        self.assertNotIn("private-fixture-string", json.dumps(global_summary))
        self.call("project_switch", {"id": pid})
        result = self.call("overview", {})
        self.assertEqual(result["history"], [])
        self.assertEqual(result["executions"], 0)
        self.assertEqual(result["machines"], 0)
        self.assertIsNone(result["workflow"])

    def test_pending_review_indicator(self):
        src = self.root / "item.txt"
        src.write_text("test")
        with self.assertRaises(permissions.PendingApproval):
            self.call(
                "run",
                {
                    "id": "files.copy",
                    "args": {"path": str(src), "destination": str(self.root / "copy")},
                },
            )
        result = self.call("overview", {})
        self.assertEqual(result["pending"], 1)
        self.assertEqual(result["active"][0]["state"], "awaiting_approval")
        self.assertFalse((self.root / "copy").exists())

    def test_sdk_document(self):
        self.assertIn("pascal.plugin/1", self.call("sdk_manual", {}))
