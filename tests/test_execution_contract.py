import os
import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from pascal import cli, store
from pascal.desktop import Desktop
from pascal.engine import ExecutionRequest, execute_request


class ExecutionContractTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "workstation.sqlite3"
        old = os.environ.get("PASCAL_DATA_DIR")
        os.environ["PASCAL_DATA_DIR"] = folder.name
        if old is None:
            self.addCleanup(os.environ.pop, "PASCAL_DATA_DIR", None)
        else:
            self.addCleanup(os.environ.__setitem__, "PASCAL_DATA_DIR", old)

    def test_legacy_migration_is_concurrent_and_preserves_records(self):
        for has_input in (False, True):
            with self.subTest(has_input=has_input):
                with store.db() as c:
                    c.executescript("""
                        CREATE TABLE docs(kind TEXT, name TEXT, value TEXT NOT NULL, PRIMARY KEY(kind,name));
                        CREATE TABLE activity(id INTEGER PRIMARY KEY, time REAL, tool TEXT, source TEXT, ok INTEGER, ms INTEGER, detail TEXT);
                        CREATE TABLE schedules(name TEXT PRIMARY KEY, recipe TEXT, seconds INTEGER, due REAL, enabled INTEGER);
                        INSERT INTO docs VALUES('settings','profile','{"theme":"classic"}');
                        INSERT INTO activity VALUES(5,10,'hash.text','CLI',1,4,'');
                        INSERT INTO schedules VALUES('nightly','recipe',60,100,1);
                    """)
                    if has_input:
                        c.execute(
                            "ALTER TABLE schedules ADD COLUMN input TEXT DEFAULT ''"
                        )
                        c.execute("UPDATE schedules SET input='saved input'")
                with ThreadPoolExecutor(max_workers=4) as executor:
                    list(executor.map(lambda _: store.initialize(), range(8)))
                store.initialize()
                self.assertEqual(store.prefs()["theme"], "classic")
                record = store.history()[0]
                self.assertEqual(record["id"], 5)
                self.assertIsNone(record["run_id"])
                self.assertIsNone(record["error_code"])
                with store.db() as c:
                    self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
                    self.assertIsNone(record["approval_id"])
                    self.assertEqual(
                        c.execute("SELECT count(*) FROM approvals").fetchone()[0], 0
                    )
                    self.assertEqual(
                        c.execute("SELECT input FROM schedules").fetchone()[0],
                        "saved input" if has_input else "",
                    )
                self.path.unlink()

    def test_future_schema_is_rejected(self):
        with store.db() as c:
            c.execute("PRAGMA user_version=13")
        with self.assertRaisesRegex(RuntimeError, "Unsupported"):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 13)

    def test_entry_point_parity_and_workflow_correlation(self):
        desktop = Desktop()
        args = {"text": "PASCAL"}
        typed = execute_request(ExecutionRequest("hash.text", args))
        self.assertEqual(
            typed.value, cli.invoke(["run", "hash.text", "--text", "PASCAL"])
        )
        self.assertEqual(
            typed.value, desktop.dispatch("run", {"id": "hash.text", "args": args})
        )
        store.save("workflow", "parity", [{"tool": "hash.text", "args": args}])
        result = execute_request(ExecutionRequest("workflow.run", {"name": "parity"}))
        self.assertEqual(result.value["output"], typed.value)
        workflow, step = store.history()[:2]
        self.assertEqual(workflow["run_id"], result.run_id)
        self.assertEqual(step["parent_run_id"], result.run_id)
        self.assertNotEqual(step["run_id"], result.run_id)
        self.assertIsNone(
            execute_request(ExecutionRequest("hash.text", args)).parent_run_id
        )

    def test_stable_errors_and_payload_redaction(self):
        store.initialize()
        for request, cls, code in [
            (ExecutionRequest("absent"), ValueError, "unknown_tool"),
            (
                ExecutionRequest("hash.text", {"bad": "secret"}),
                ValueError,
                "invalid_input",
            ),
            (
                ExecutionRequest(
                    "docker.control", {"container": "fixture"}, approved=1
                ),
                PermissionError,
                "permission_denied",
            ),
            (
                ExecutionRequest("json.format", {"text": "secret"}),
                ValueError,
                "handler_error",
            ),
        ]:
            with self.subTest(code=code), self.assertRaises(cls):
                execute_request(request)
            record = store.history()[0]
            self.assertEqual(record["error_code"], code)
            self.assertTrue(record["run_id"])
            self.assertNotIn("secret", str(record))
        with (
            patch.dict("pascal.engine.HANDLERS", {"hash.text": lambda **_: []}),
            self.assertRaisesRegex(ValueError, "unexpected result type"),
        ):
            execute_request(ExecutionRequest("hash.text"))
        self.assertEqual(store.history()[0]["error_code"], "invalid_output")

    def test_history_failure_preserves_result_and_primary_error(self):
        store.initialize()
        with (
            patch.object(
                store, "record", side_effect=sqlite3.OperationalError("locked")
            ),
            self.assertLogs("pascal.engine", level="WARNING"),
        ):
            self.assertEqual(
                len(execute_request(ExecutionRequest("hash.text")).value), 64
            )
            with self.assertRaises(ValueError):
                execute_request(ExecutionRequest("absent"))
