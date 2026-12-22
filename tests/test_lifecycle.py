"""Integration checks for local execution, crash recovery and controls."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import psutil

from pascal import cli, host, permissions, store
from pascal import lifecycle as lc
from pascal.desktop import Desktop
from pascal.engine import HANDLERS, ExecutionRequest, execute, execute_request


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)
        # Restore only the test workspace. Clearing the Windows process
        # environment can erase empty inherited Git configuration values.
        old = os.environ.get("PASCAL_DATA_DIR")
        os.environ["PASCAL_DATA_DIR"] = folder.name
        if old is None:
            self.addCleanup(os.environ.pop, "PASCAL_DATA_DIR", None)
        else:
            self.addCleanup(os.environ.__setitem__, "PASCAL_DATA_DIR", old)
        self.app = Desktop()
        self.addCleanup(self.app.close)
        self.source = self.path / "source.txt"
        self.dest = self.path / "dest.txt"
        self.source.write_text("source")
        self.copy = {"path": str(self.source), "destination": str(self.dest)}
        self.args = {"text": "private value"}

    def configure(self, **kw):
        self.app.dispatch("execution_limits", kw)

    def wait_for(self, condition, timeout=12):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            result = condition()
            if result:
                return result
            time.sleep(0.03)
        self.fail("Timed out waiting for execution state.")

    def submit(self, tool="hash.text", fields=None, **kw):
        return self.app.dispatch(
            "submit_run",
            {"id": tool, "args": self.args if fields is None else fields, **kw},
        )

    def collect(self, rid):
        def probe():
            v = self.app.dispatch("run_result", {"run_id": rid})
            return v if v["ready"] else None

        return self.wait_for(probe)["value"]

    def review(self, action=None):
        with self.assertRaises(permissions.PendingApproval) as caught:
            if action:
                action()
            else:
                execute("files.copy", self.copy)
        return caught.exception

    def decide(self, pending, decision="approved"):
        reviewer = self.app.reviewer
        view = reviewer.inspect(pending.approval_id)
        reviewer.decide(pending.approval_id, decision, view["review_token"])

    def test_durable_state_machine_redaction_and_cursor(self):
        result = execute_request(ExecutionRequest("hash.text", self.args))
        rid = result.run_id
        store.initialize()
        row = lc.runs(rid)
        self.assertEqual(row["state"], "completed")
        self.assertEqual(row["result"], "text")
        self.assertLessEqual(row["created"], row["started"])
        self.assertLessEqual(row["started"], row["finished"])
        self.assertIsNotNone(row["cpu_ms"])
        events = lc.events(rid)
        self.assertEqual(
            [r["state"] for r in events],
            ["created", "queued", "validating", "running", "completed"],
        )
        self.assertEqual(lc.events(rid, events[1]["cursor"]), events[2:])
        self.assertNotIn("private value", json.dumps([row, events]))
        self.assertNotIn(result.value, json.dumps([row, events]))
        with store.db() as c, self.assertRaises(ValueError):
            lc.move(c, rid, "running")
        self.assertEqual(lc.runs(rid)["state"], "completed")

    def test_bounded_background_queue_cancel_and_failure_isolation(self):
        self.configure(workers=1, queue=1)
        entered, release = threading.Event(), threading.Event()
        calls = []

        def block(**fields):
            calls.append(fields)
            entered.set()
            release.wait(10)
            raise ValueError("isolated")

        with patch.dict(HANDLERS, {"hash.text": block}):
            first = self.submit()
            self.assertTrue(entered.wait(5))
            try:
                second = self.submit()
                self.assertEqual(lc.runs(second)["state"], "queued")
                self.assertFalse(
                    self.app.dispatch("run_result", {"run_id": first})["ready"]
                )
                with self.assertRaisesRegex(RuntimeError, "queue is full"):
                    self.submit()
                self.assertEqual(cli.invoke(["runs", "cancel", second]), "cancelled")
            finally:
                release.set()
            with self.assertRaisesRegex(ValueError, "isolated"):
                self.collect(first)
            with self.assertRaises(lc.Cancelled):
                self.collect(second)
        self.assertEqual(len(calls), 1)
        self.assertEqual(lc.runs(first)["state"], "failed")
        self.assertEqual(len(self.collect(self.submit())), 64)

    def test_no_more_than_two_concurrent_handlers(self):
        self.configure(workers=2, queue=8)
        lock = threading.Lock()
        release = threading.Event()
        active = peak = 0

        def job(**_):
            nonlocal active, peak
            with lock:
                active += 1
                peak = max(peak, active)
            release.wait(10)
            with lock:
                active -= 1
            return "ok"

        with patch.dict(HANDLERS, {"hash.text": job}):
            ids = [self.submit() for _ in range(5)]
            self.wait_for(lambda: active == 2)
            self.assertEqual(sum(r["state"] == "queued" for r in lc.runs()), 3)
            release.set()
            self.assertEqual([self.collect(r) for r in ids], ["ok"] * 5)
        self.assertEqual(peak, 2)

    def test_file_progress_and_partial_copy_cleanup(self):
        self.source.write_bytes(b"b" * 2200000)
        hashed = execute_request(
            ExecutionRequest("files.hash", {"path": str(self.source)})
        )
        row = lc.runs(hashed.run_id)
        self.assertEqual(
            (row["progress"], row["total"], row["unit"]), (2200000, 2200000, "bytes")
        )
        pending = self.review()
        self.decide(pending)
        saved = lc.progress

        def interrupt(done, total, unit):
            saved(done, total, unit)
            if done:
                lc.cancel(lc.current.get().id, internal=True)

        with (
            patch.object(lc, "progress", side_effect=interrupt),
            self.assertRaises(lc.Cancelled),
        ):
            execute("files.copy", self.copy, approval_id=pending.approval_id)
        self.assertFalse(self.dest.exists())
        self.assertEqual(lc.runs()[0]["state"], "cancelled")
        self.assertEqual(
            self.app.reviewer.inspect(pending.approval_id)["status"], "consumed"
        )
        with self.assertRaises(PermissionError):
            execute("files.copy", self.copy, approval_id=pending.approval_id)

    def test_one_slot_workflow_order_and_controls_parity(self):
        self.configure(workers=1, queue=0)
        store.save(
            "workflow",
            "two",
            [
                {"tool": "hash.text"},
                {"tool": "hash.text", "args": {"text": "$previous"}},
            ],
        )
        rid = self.submit("workflow.run", {"name": "two"})
        self.assertEqual(len(self.collect(rid)["steps"]), 2)
        rows = sorted(
            [r for r in lc.runs() if r["parent_run_id"] == rid], key=lambda r: r["step"]
        )
        self.assertEqual([r["step"] for r in rows], [1, 2])
        self.assertEqual(rows[1]["depends_on"], rows[0]["run_id"])
        self.assertEqual(lc.runs(rid)["progress"], 2)
        self.assertEqual(
            self.app.dispatch("run_events", {"run_id": rid}),
            cli.invoke(["runs", "events", rid]),
        )
        self.assertEqual(
            self.app.dispatch("terminal", {"line": "runs show " + rid})["state"],
            "completed",
        )
        self.assertEqual(
            {e["run_id"] for e in lc.events(rid)},
            {rid, rows[0]["run_id"], rows[1]["run_id"]},
        )

    def test_cancellation_propagates_despite_continue(self):
        store.save(
            "workflow",
            "steps",
            [{"tool": "hash.text", "on_error": "continue"}, {"tool": "hash.text"}],
        )
        entered = threading.Event()

        def job(**_):
            entered.set()
            for _ in range(200):
                lc.checkpoint()
                time.sleep(0.02)
            return "late"

        with patch.dict(HANDLERS, {"hash.text": job}):
            rid = self.submit("workflow.run", {"name": "steps"})
            self.assertTrue(entered.wait(5))
            self.assertEqual(
                self.app.dispatch("run_cancel", {"run_id": rid}), "cancelling"
            )
            with self.assertRaises(lc.Cancelled):
                self.collect(rid)
        self.assertEqual([r["state"] for r in lc.runs()], ["cancelled", "cancelled"])
        self.assertIn("cancellation_requested", [e["kind"] for e in lc.events(rid)])

    def test_timeout_terminates_owned_process_and_records_reason(self):
        pid_file = self.path / "child.pid"

        def job(**_):
            return host.command(
                [
                    sys.executable,
                    "-c",
                    f"import os,time,pathlib; pathlib.Path({str(pid_file)!r}).write_text(str(os.getpid())); time.sleep(45)",
                ]
            )

        with patch.dict(HANDLERS, {"hash.text": job}):
            rid = self.submit(timeout=2.5)
            self.wait_for(pid_file.exists)
            with self.assertRaises(lc.DeadlineExceeded):
                self.collect(rid)
        self.assertFalse(psutil.pid_exists(int(pid_file.read_text())))
        self.assertEqual(lc.runs(rid)["error"], "timeout")
        self.assertEqual(lc.runs(rid)["state"], "failed")

    def test_shutdown_stops_jobs_and_cancels_only_owned_review(self):
        own = self.review(
            lambda: self.app.dispatch("run", {"id": "files.copy", "args": self.copy})
        )
        other = self.review()
        entered = threading.Event()

        def job(**_):
            entered.set()
            for _ in range(200):
                lc.checkpoint()
                time.sleep(0.01)
            return "late"

        with patch.dict(HANDLERS, {"hash.text": job}):
            rid = self.submit()
            self.assertTrue(entered.wait(5))
            self.app.close()
        self.assertEqual(lc.runs(rid)["state"], "cancelled")
        self.assertEqual(lc.runs(own.run_id)["state"], "cancelled")
        self.assertEqual(
            self.app.reviewer.inspect(own.approval_id)["status"], "cancelled"
        )
        self.assertEqual(
            self.app.reviewer.inspect(other.approval_id)["status"], "pending"
        )
        with self.assertRaises(RuntimeError):
            self.submit()

    def test_approval_transitions_and_cancellation(self):
        p = self.review()
        self.assertEqual(lc.runs(p.run_id)["state"], "awaiting_approval")
        self.decide(p, "rejected")
        self.assertEqual(lc.runs(p.run_id)["error"], "approval_rejected")
        p = self.review()
        self.decide(p)
        self.assertEqual(lc.runs(p.run_id)["state"], "approved")
        lc.cancel(p.run_id)
        with self.assertRaises(PermissionError):
            execute("files.copy", self.copy, approval_id=p.approval_id)
        self.assertFalse(self.dest.exists())
        p = self.review()
        self.decide(p)
        result = execute_request(
            ExecutionRequest("files.copy", self.copy, approval_id=p.approval_id)
        )
        self.assertEqual(lc.runs(p.run_id)["execution_id"], result.run_id)
        self.assertEqual(lc.runs(result.run_id)["approval_status"], "consumed")
        self.assertIn(
            "approval_consumed", [e["kind"] for e in lc.events(result.run_id)]
        )

    def test_post_consumption_cancellation_does_not_restore_grant(self):
        pending = self.review()
        self.decide(pending)
        real = permissions.authorize

        def stop(*args):
            result = real(*args)
            lc.cancel(args[2], internal=True)
            return result

        with (
            patch.object(permissions, "authorize", side_effect=stop),
            self.assertRaises(lc.Cancelled),
        ):
            execute("files.copy", self.copy, approval_id=pending.approval_id)
        self.assertFalse(self.dest.exists())
        self.assertEqual(lc.runs()[0]["state"], "cancelled")
        self.assertEqual(
            self.app.reviewer.inspect(pending.approval_id)["status"], "consumed"
        )

    def test_key_is_durable_and_concurrent_duplicate_is_refused(self):
        request = ExecutionRequest(
            "hash.text", self.args, idempotency_key="integration-key"
        )

        def submit(_):
            try:
                return execute_request(request).run_id
            except lc.DuplicateRun:
                return None

        with ThreadPoolExecutor(max_workers=5) as pool:
            attempts = list(pool.map(submit, range(5)))
        self.assertEqual(sum(bool(r) for r in attempts), 1)
        store.initialize()
        with self.assertRaises(lc.DuplicateRun):
            execute_request(request)
        self.assertEqual(len(lc.runs()), 1)

    def test_retry_limit_backoff_and_manual_binding(self):
        self.configure(retries=1, backoff_ms=150)
        with patch.dict(
            HANDLERS,
            {"hash.text": unittest.mock.Mock(side_effect=[ConnectionError(), "ok"])},
        ):
            result = execute_request(ExecutionRequest("hash.text", self.args))
        current, prior = lc.runs()
        self.assertEqual(current["run_id"], result.run_id)
        self.assertEqual(current["retry_of"], prior["run_id"])
        self.assertGreaterEqual(current["started"] - prior["finished"], 0.13)
        with self.assertRaises(PermissionError):
            execute_request(
                ExecutionRequest("hash.text", self.args, retry_of=prior["run_id"])
            )
        with patch.dict(
            HANDLERS, {"hash.text": unittest.mock.Mock(side_effect=ConnectionError())}
        ):
            with self.assertRaises(ConnectionError):
                execute("hash.text", self.args)
            self.assertEqual(HANDLERS["hash.text"].call_count, 2)
        failed = lc.runs()[0]["run_id"]
        with self.assertRaises(PermissionError):
            execute_request(
                ExecutionRequest("hash.text", {"text": "different"}, retry_of=failed)
            )
        retried = cli.invoke(
            ["hash.text", "--text", "private value", "--retry-of", failed]
        )
        self.assertEqual(len(retried), 64)

    def test_real_crash_after_effect_requires_reconciliation(self):
        pending = self.review()
        self.decide(pending)
        script = """import sys,os,json
from pathlib import Path
from pascal import store,cli
from pascal.engine import execute,HANDLERS
store.initialize()
def stop(path,destination):
    Path(destination).write_text("applied")
    os._exit(77)
HANDLERS['files.copy']=stop
execute('files.copy',json.loads(sys.argv[1]),approval_id=sys.argv[2])
"""
        proc = subprocess.run(
            [sys.executable, "-c", script, json.dumps(self.copy), pending.approval_id],
            capture_output=True,
            timeout=30,
        )
        self.assertEqual(proc.returncode, 77, proc.stderr)
        rid = lc.runs(pending.run_id)["execution_id"]
        self.assertEqual(lc.runs(rid)["state"], "running")
        store.initialize()
        sequence = lc.events(rid)
        self.assertEqual(
            [e["state"] for e in sequence[-3:]],
            ["interrupted", "unknown_outcome", "recovery_required"],
        )
        store.initialize()
        self.assertEqual(lc.events(rid), sequence)
        self.assertEqual(self.dest.read_text(), "applied")
        with self.assertRaises(PermissionError):
            execute_request(ExecutionRequest("files.copy", self.copy, retry_of=rid))
        p = self.review()
        self.decide(p)
        with self.assertRaisesRegex(PermissionError, "reconciliation"):
            execute("files.copy", self.copy, approval_id=p.approval_id)
        self.assertEqual(self.app.reviewer.inspect(p.approval_id)["status"], "approved")
        self.assertEqual(
            self.app.reviewer.inspect(pending.approval_id)["status"], "consumed"
        )
        self.app.dispatch("run_reconcile", {"run_id": rid, "outcome": "applied"})
        self.assertEqual(lc.runs(rid)["recovery"], "applied")
        with self.assertRaises(ValueError):
            lc.reconcile(rid, "not_applied")
        with self.assertRaises(PermissionError):
            execute("files.copy", self.copy, approval_id=pending.approval_id)

    def test_interrupted_read_is_not_automatically_retried(self):
        script = """from pascal import store,cli
from pascal.engine import execute,HANDLERS
import os
store.initialize()
HANDLERS['hash.text']=lambda **kw: os._exit(67)
execute('hash.text',{'text':'private value'})
"""
        proc = subprocess.run(
            [sys.executable, "-c", script], capture_output=True, timeout=30
        )
        self.assertEqual(proc.returncode, 67, proc.stderr)
        store.initialize()
        self.assertEqual(len(lc.runs()), 1)
        failed = lc.runs()[0]
        self.assertEqual(failed["state"], "interrupted")
        retried = execute_request(
            ExecutionRequest("hash.text", self.args, retry_of=failed["run_id"])
        )
        self.assertEqual(lc.runs(retried.run_id)["attempt"], 2)

    def test_policy_revoked_while_queued_and_live_owner_not_stolen(self):
        self.configure(workers=1)
        entered, release = threading.Event(), threading.Event()

        def block(**_):
            entered.set()
            release.wait(12)
            return "ok"

        with patch.dict(HANDLERS, {"hash.text": block}):
            first = self.submit()
            self.assertTrue(entered.wait(5))
            try:
                second = self.submit("files.copy", self.copy)
                store.initialize()
                self.assertEqual(lc.runs(first)["state"], "running")
                store.update_profile({"modifications": False})
            finally:
                release.set()
            with self.assertRaisesRegex(PermissionError, "disabled"):
                self.collect(second)
        self.assertFalse(self.dest.exists())
        self.assertEqual(self.app.reviewer.history(), [])

    def test_indeterminate_external_failure_never_auto_retries(self):
        self.configure(retries=3)
        args = {"action": "Start", "container": "fixture"}
        # Use the registry's default action.
        args.pop("action")
        p = self.review(lambda: execute("docker.control", args))
        self.decide(p)
        with patch.object(
            host, "command", side_effect=ConnectionError("private failure")
        ) as mock:
            with self.assertRaises(ConnectionError):
                execute("docker.control", args, approval_id=p.approval_id)
            mock.assert_called_once()
        row = lc.runs()[0]
        self.assertEqual(row["state"], "recovery_required")
        self.assertNotIn("private failure", json.dumps(row))
        self.assertEqual(self.app.reviewer.inspect(p.approval_id)["outcome"], "unknown")

    def test_retention_does_not_erase_pending_or_keys(self):
        self.configure(retention=10)
        p = self.review()
        req = ExecutionRequest("hash.text", self.args, idempotency_key="once")
        execute_request(req)
        for i in range(13):
            execute("hash.text", {"text": str(i)})
        self.assertLessEqual(len(lc.runs()), 12)
        self.assertEqual(lc.runs(p.run_id)["state"], "awaiting_approval")
        with self.assertRaises(lc.DuplicateRun):
            execute_request(req)

    def test_untrusted_controls_and_invalid_limits(self):
        rid = execute_request(ExecutionRequest("hash.text")).run_id
        with patch.object(permissions, "local_identity", return_value="another user"):
            self.assertEqual(lc.runs(), [])
            for op in (lc.cancel, lc.events, lc.runs):
                with self.assertRaises(PermissionError):
                    op(rid)
        for settings in (
            {"queue": -1},
            {"workers": 0},
            {"retries": True},
            {"backoff_ms": 1},
        ):
            with self.assertRaises(ValueError):
                self.configure(**settings)
        self.assertEqual(lc.limits()["workers"], 4)

    def test_v2_migration_rolls_back_and_preserves_signed_receipts(self):
        pending = self.review()
        self.decide(pending)
        execute("files.copy", self.copy, approval_id=pending.approval_id)
        with store.db() as c:
            from legacy_schema import drop_knowledge

            drop_knowledge(c)
            for table in (
                "agent_runs",
                "delegations",
                "agent_events",
                "agent_edges",
                "agent_tasks",
                "objectives",
                "agent_grants",
                "agent_versions",
                "agents",
                "runs",
                "run_events",
                "run_keys",
                "projects",
                "project_activity",
            ):
                c.execute("DROP TABLE " + table)
            before = [tuple(r) for r in c.execute("SELECT * FROM approvals")]
            for table in ("activity", "approvals"):
                c.execute(f"DROP INDEX {table}_scope")
                c.execute(f"ALTER TABLE {table} DROP COLUMN project_id")
            c.execute("PRAGMA user_version=2")
            c.execute("CREATE TABLE run_events(conflict TEXT)")
            receipts = [tuple(r) for r in c.execute("SELECT * FROM approval_receipts")]
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 2)
            self.assertFalse(c.execute("PRAGMA table_info(runs)").fetchall())
            c.execute("DROP TABLE run_events")
        store.initialize()
        with store.db() as c:
            self.assertEqual(
                [tuple(r) for r in c.execute("SELECT * FROM approvals")], before
            )
            self.assertEqual(
                [tuple(r) for r in c.execute("SELECT * FROM approval_receipts")],
                receipts,
            )
        self.assertEqual(
            self.app.reviewer.inspect(pending.approval_id)["status"], "consumed"
        )
        with self.assertRaises(PermissionError):
            execute("files.copy", self.copy, approval_id=pending.approval_id)

    def test_idempotent_approval_handoff_and_replay(self):
        inputs = [
            "files.copy",
            "--path",
            str(self.source),
            "--destination",
            str(self.dest),
            "--idempotency-key",
            "intent",
        ]
        p = self.review(lambda: cli.invoke(inputs))
        self.decide(p)
        command = [*inputs, "--approval-id", p.approval_id]
        self.assertEqual(cli.invoke(command)["saved"], str(self.dest.resolve()))
        with self.assertRaises(lc.DuplicateRun):
            cli.invoke(command)
        self.assertEqual(self.dest.read_text(), "source")

    def test_async_retry_and_result_delivery_are_session_bound(self):
        other = Desktop()
        self.addCleanup(other.close)
        with patch.dict(
            HANDLERS, {"hash.text": unittest.mock.Mock(side_effect=ConnectionError())}
        ):
            rid = self.submit()
            with self.assertRaises(ValueError):
                other.dispatch("run_result", {"run_id": rid})
            with self.assertRaises(ConnectionError):
                self.collect(rid)
        self.wait_for(lambda: self.app.dispatch("runs", {})[0]["can_retry"])
        with self.assertRaises(ValueError):
            other.dispatch("run_retry", {"run_id": rid})
        retry = self.app.dispatch("run_retry", {"run_id": rid})
        self.assertEqual(len(self.collect(retry)), 64)
        self.assertEqual(lc.runs(retry)["retry_of"], rid)
        with self.assertRaises(ValueError):
            self.collect(retry)

    def test_cancellation_during_backoff_prevents_retry(self):
        self.configure(retries=2, backoff_ms=3000)
        with patch.dict(
            HANDLERS, {"hash.text": unittest.mock.Mock(side_effect=ConnectionError())}
        ):
            first = self.submit()
            self.wait_for(lambda: len(lc.runs()) == 2)
            lc.cancel(first)
            with self.assertRaises(lc.Cancelled):
                self.collect(first)
            HANDLERS["hash.text"].assert_called_once()
        self.assertEqual(lc.runs()[0]["state"], "cancelled")

    def test_cli_control_of_running_desktop_job_from_separate_process(self):
        entered = threading.Event()

        def block(**_):
            entered.set()
            for _ in range(500):
                lc.checkpoint()
                time.sleep(0.03)
            return "done"

        with patch.dict(HANDLERS, {"hash.text": block}):
            rid = self.submit()
            self.assertTrue(entered.wait(5))
            result = subprocess.run(
                [sys.executable, "-m", "pascal", "runs", "cancel", rid],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), "cancelling")
            with self.assertRaises(lc.Cancelled):
                self.collect(rid)
        self.assertEqual(lc.runs(rid)["state"], "cancelled")
