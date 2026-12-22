"""Approval lifecycle tests use temporary data directories and local fixtures only."""

import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from pascal import assistant, automation, cli, permissions, store
from pascal.desktop import Desktop
from pascal.engine import HANDLERS, REGISTRY, ExecutionRequest, execute, execute_request


class ApprovalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        old = os.environ.get("PASCAL_DATA_DIR")
        os.environ["PASCAL_DATA_DIR"] = str(self.root / "workspace")
        if old is None:
            self.addCleanup(os.environ.pop, "PASCAL_DATA_DIR", None)
        else:
            self.addCleanup(os.environ.__setitem__, "PASCAL_DATA_DIR", old)
        self.app = Desktop()
        self.reviewer = self.app.reviewer
        self.source = self.root / "input.txt"
        self.source.write_text("fixture", encoding="utf-8")
        self.destination = self.root / "result.txt"
        self.args = {"path": str(self.source), "destination": str(self.destination)}

    def pending(self, action=None):
        with self.assertRaises(permissions.PendingApproval) as ctx:
            if action is None:
                execute("files.copy", self.args)
            else:
                action()
        return ctx.exception.approval_id

    def decide(self, approval_id, decision="approved"):
        view = self.reviewer.inspect(approval_id)
        return self.reviewer.decide(approval_id, decision, view["review_token"])

    def approved(self, action=None):
        identifier = self.pending(action)
        self.decide(identifier)
        return identifier

    def consume(self, identifier):
        return execute("files.copy", self.args, approval_id=identifier)

    def test_review_is_persistent_and_audited(self):
        identifier = self.pending()
        self.assertFalse(self.destination.exists())
        reviewer = Desktop().reviewer
        view = reviewer.inspect(identifier)
        self.assertEqual(view["status"], "pending")
        self.assertEqual(view["target"], str(self.destination.resolve()))
        self.assertIn("file.create", view["capabilities"])
        self.assertEqual(view["caller_type"], "CLI")
        self.assertEqual(view["caller_id"], permissions.local_identity())
        self.assertGreater(view["expires_at"], view["created_at"])
        self.assertEqual(view["arguments"]["path"], str(self.source.resolve()))
        approved = reviewer.decide(identifier, "approved", view["review_token"])
        self.assertEqual(approved["approved_by"], permissions.local_identity())
        self.assertFalse(self.destination.exists())
        result = execute_request(
            ExecutionRequest(
                "files.copy",
                dict(reversed(list(self.args.items()))),
                approval_id=identifier,
            )
        )
        self.assertEqual(self.destination.read_text(), "fixture")
        record = reviewer.inspect(identifier)
        self.assertEqual(record["status"], "consumed")
        self.assertEqual(record["outcome"], "succeeded")
        self.assertEqual(record["execution_run_id"], result.run_id)
        self.assertGreaterEqual(record["finished_at"], record["consumed_at"])
        self.assertEqual(result.approval_id, identifier)
        self.assertNotIn("arguments", record)
        done, pending = store.history()[:2]
        self.assertEqual(done["approval_id"], pending["approval_id"])
        self.assertEqual(pending["run_id"], record["run_id"])
        self.assertEqual(done["run_id"], result.run_id)
        self.assertEqual(pending["error_code"], "permission_denied")
        with self.assertRaisesRegex(PermissionError, "consumed"):
            self.consume(identifier)

    def test_invalid_ids_legacy_flags_and_unauthorized_review(self):
        identifier = self.pending(
            lambda: execute("files.copy", self.args, approved=True)
        )
        with self.assertRaises(permissions.PendingApproval):
            self.consume(identifier)
        for invalid in ("", "a" * 32, 17, []):
            with self.subTest(invalid=invalid), self.assertRaises(PermissionError):
                self.consume(invalid)
        for kind in ("Agent", "Workflow", "AI", "Plugin", "Terminal", "Schedule"):
            with self.subTest(kind=kind), self.assertRaises(PermissionError):
                permissions.Reviewer(kind)
        view = self.reviewer.inspect(identifier)
        with self.assertRaises(PermissionError):
            self.app.dispatch(
                "approval_decide",
                {"approval_id": identifier, "decision": "approved", "approved": True},
            )
        with self.assertRaises(PermissionError):
            Desktop().reviewer.decide(identifier, "approved", view["review_token"])
        with (
            patch.object(permissions, "local_identity", return_value="another-user"),
            self.assertRaises(PermissionError),
        ):
            self.reviewer.decide(identifier, "approved", view["review_token"])
        other = self.pending()
        with self.assertRaises(PermissionError):
            self.reviewer.decide(other, "approved", view["review_token"])
        self.assertFalse(self.destination.exists())
        self.assertEqual(self.reviewer.inspect(identifier)["status"], "pending")

    def test_rejected_cancelled_and_stale_review(self):
        for decision in ("rejected", "cancelled"):
            identifier = self.pending()
            token = self.reviewer.inspect(identifier)["review_token"]
            self.decide(identifier, decision)
            with self.assertRaises(PermissionError):
                self.reviewer.decide(identifier, "approved", token)
            with self.assertRaisesRegex(PermissionError, decision):
                self.consume(identifier)
        identifier = self.approved()
        self.decide(identifier, "cancelled")
        with self.assertRaisesRegex(PermissionError, "cancelled"):
            self.consume(identifier)

    def test_arguments_target_version_and_caller_are_bound(self):
        identifier = self.approved()
        attempts = [
            lambda: execute(
                "files.copy",
                {**self.args, "path": str(self.root / "changed")},
                approval_id=identifier,
            ),
            lambda: execute(
                "files.copy",
                {**self.args, "destination": str(self.root / "changed")},
                approval_id=identifier,
            ),
            lambda: execute("files.copy", self.args, "GUI", approval_id=identifier),
            lambda: execute(
                "sqlite.write",
                {"path": str(self.source), "statement": "select 1"},
                approval_id=identifier,
            ),
            lambda: execute("hash.text", {}, approval_id=identifier),
        ]
        for attempt in attempts:
            with self.assertRaises(PermissionError):
                attempt()
        with (
            patch.object(permissions, "local_identity", return_value="other-account"),
            self.assertRaises(PermissionError),
        ):
            self.consume(identifier)
        with (
            patch.object(REGISTRY["files.copy"], "version", "changed"),
            self.assertRaises(PermissionError),
        ):
            self.consume(identifier)
        with (
            patch.object(REGISTRY["files.copy"], "network", True),
            self.assertRaises(PermissionError),
        ):
            self.consume(identifier)
        self.assertFalse(self.destination.exists())
        self.consume(identifier)

    def test_expired_before_review_and_before_dispatch(self):
        for grant in (False, True):
            identifier = self.pending()
            if grant:
                self.decide(identifier)
            view = self.reviewer.inspect(identifier)
            with (
                patch.object(permissions.time, "time", return_value=view["expires_at"]),
                self.assertRaisesRegex(PermissionError, "expired"),
            ):
                if grant:
                    self.consume(identifier)
                else:
                    self.reviewer.decide(identifier, "approved", view["review_token"])
            self.assertEqual(self.reviewer.inspect(identifier)["status"], "expired")
        self.assertFalse(self.destination.exists())

    def test_permission_revocation_and_policy_revisions(self):
        identifier = self.approved()
        self.app.dispatch("prefs", {"modifications": False})
        with self.assertRaisesRegex(PermissionError, "disabled"):
            self.consume(identifier)
        self.app.dispatch("prefs", {"modifications": True})
        with self.assertRaisesRegex(PermissionError, "cancelled"):
            self.consume(identifier)
        identifier = self.approved()
        with (
            patch.object(permissions, "POLICY_VERSION", "future"),
            self.assertRaisesRegex(PermissionError, "cancelled"),
        ):
            self.consume(identifier)
        pending = self.pending()
        before = self.reviewer.inspect(pending)
        store.update_profile({"network": False})
        with self.assertRaises(PermissionError):
            self.reviewer.decide(pending, "approved", before["review_token"])
        with self.assertRaises(ValueError):
            store.update_profile({"modifications": "false"})
        self.assertFalse(self.destination.exists())
        unaffected = self.approved()
        store.update_profile({"theme": "Classic dark"})
        self.consume(unaffected)

    def test_concurrent_consume_dispatches_once(self):
        identifier = self.approved()
        barrier = threading.Barrier(8)

        def attempt(_):
            barrier.wait(timeout=20)
            try:
                self.consume(identifier)
                return True
            except PermissionError:
                return False

        with patch.dict(HANDLERS, {"files.copy": unittest.mock.Mock(return_value={})}):
            with ThreadPoolExecutor(max_workers=8) as pool:
                self.assertEqual(sum(pool.map(attempt, range(8))), 1)
            HANDLERS["files.copy"].assert_called_once()
        self.assertEqual(self.reviewer.inspect(identifier)["status"], "consumed")

    def test_replaced_resource_and_post_commit_revocation(self):
        identifier = self.approved()
        self.source.rename(self.root / "old.txt")
        self.source.write_text("replaced")
        with self.assertRaises(PermissionError):
            self.consume(identifier)
        self.assertFalse(self.destination.exists())
        identifier = self.approved()
        original = permissions.authorize

        def revoke_after_commit(*args):
            receipt = original(*args)
            store.update_profile({"modifications": False})
            return receipt

        with (
            patch.object(permissions, "authorize", side_effect=revoke_after_commit),
            self.assertRaises(PermissionError),
        ):
            self.consume(identifier)
        self.assertFalse(self.destination.exists())
        self.assertEqual(self.reviewer.inspect(identifier)["status"], "consumed")
        self.assertEqual(
            self.reviewer.inspect(identifier)["outcome"], "permission_denied"
        )
        store.update_profile({"modifications": True})
        with self.assertRaises(PermissionError):
            self.consume(identifier)

    def test_receipt_blocks_restored_signed_approval(self):
        identifier = self.approved()
        with store.db() as c:
            c.execute("CREATE TEMP TABLE snapshot AS SELECT * FROM approvals")
            snapshot = tuple(c.execute("SELECT * FROM snapshot").fetchone())
        self.consume(identifier)
        self.destination.unlink()
        with store.db() as c:
            c.execute(
                "INSERT OR REPLACE INTO approvals VALUES("
                + ",".join("?" for _ in snapshot)
                + ")",
                snapshot,
            )
        with self.assertRaisesRegex(PermissionError, "already been consumed"):
            self.consume(identifier)

    def test_review_cannot_be_performed_from_inside_a_tool(self):
        identifier = self.pending()
        token = self.reviewer.inspect(identifier)["review_token"]

        def bad_delegate(**_):
            self.reviewer.decide(identifier, "approved", token)

        with (
            patch.dict(HANDLERS, {"hash.text": bad_delegate}),
            self.assertRaises(PermissionError),
        ):
            execute("hash.text", {}, "AI")
        self.assertEqual(self.reviewer.inspect(identifier)["status"], "pending")
        with self.assertRaises(PermissionError):
            execute("system.info", {}, "Plugin")

    def test_overwrite_import_binds_old_and_new_document(self):
        path = self.root / "workflow.json"
        path.write_text('[{"tool":"hash.text"}]')
        command = ["workflow", "import", "local", str(path)]
        cli.invoke(command)
        path.write_text('[{"tool":"json.format"}]')
        identifier = self.approved(lambda: cli.invoke([*command, "--approve"]))
        path.write_text('[{"tool":"text.transform"}]')
        with self.assertRaises(PermissionError):
            cli.invoke([*command, "--approval-id", identifier])
        self.assertEqual(store.items("workflow")["local"][0]["tool"], "hash.text")
        path.write_text('[{"tool":"json.format"}]')
        cli.invoke([*command, "--approval-id", identifier])
        self.assertEqual(store.items("workflow")["local"][0]["tool"], "json.format")

    def test_ai_approval_is_bound_to_reviewed_workflow_definition(self):
        store.save("workflow", "example", [{"tool": "hash.text"}])
        self.app.plans["fixture"] = [
            {"tool": "workflow.run", "args": {"name": "example"}}
        ]
        payload = {"ticket": "fixture", "approved": True}
        identifier = self.approved(lambda: self.app.dispatch("ai_run", payload))
        store.save("workflow", "example", [{"tool": "system.info"}])
        with self.assertRaises(PermissionError):
            self.app.dispatch("ai_run", {**payload, "approval_id": identifier})

    def test_native_shell_requires_authenticated_decision_and_respects_revocation(self):
        with patch("pascal.desktop.NativeSession") as native:
            identifier = self.pending(
                lambda: self.app.dispatch("shell_open", {"approved": True})
            )
            native.assert_not_called()
            self.decide(identifier)
            self.app.dispatch("shell_open", {"approval_id": identifier})
            native.assert_called_once()
            store.update_profile({"modifications": False})
            with self.assertRaises(PermissionError):
                self.app.dispatch("shell_write", {"text": "echo example"})
            native.return_value.write.assert_not_called()

    def test_persistence_failure_blocks_handler(self):
        with store.db() as c:
            c.execute("""CREATE TRIGGER reject_insert BEFORE INSERT ON approvals
                BEGIN SELECT RAISE(ABORT,'fixture insertion failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            execute("files.copy", self.args)
        self.assertFalse(self.destination.exists())
        with store.db() as c:
            c.execute("DROP TRIGGER reject_insert")
        identifier = self.approved()
        with store.db() as c:
            c.execute("""CREATE TRIGGER reject_consume BEFORE UPDATE ON approvals WHEN NEW.status='consumed'
                BEGIN SELECT RAISE(ABORT,'fixture consumption failure'); END""")
        with self.assertRaises(sqlite3.IntegrityError):
            self.consume(identifier)
        self.assertFalse(self.destination.exists())
        self.assertEqual(self.reviewer.inspect(identifier)["status"], "approved")

    def test_corrupt_and_incomplete_ledger_entries_fail_closed(self):
        for column, value in (
            ("approved_by", None),
            ("status", "pending"),
            ("signature", "bogus"),
            ("policy_version", ""),
            ("expires_at", float("inf")),
            ("fingerprint", "0" * 64),
        ):
            identifier = self.approved()
            with store.db() as c:
                c.execute(
                    f"UPDATE approvals SET {column}=? WHERE approval_id=?",
                    (value, identifier),
                )
            with self.subTest(column=column), self.assertRaises(PermissionError):
                self.consume(identifier)
        self.assertFalse(self.destination.exists())

    def test_handler_failure_and_interruption_do_not_restore_grant(self):
        for exc, outcome in (
            (OSError("test"), "handler_error"),
            (KeyboardInterrupt(), "unknown"),
        ):
            identifier = self.approved()
            with (
                patch.dict(
                    HANDLERS, {"files.copy": unittest.mock.Mock(side_effect=exc)}
                ),
                self.assertRaises(type(exc)),
            ):
                self.consume(identifier)
            record = self.reviewer.inspect(identifier)
            self.assertEqual(record["status"], "consumed")
            self.assertEqual(record["outcome"], outcome)
            with self.assertRaises(PermissionError):
                self.consume(identifier)

    def test_outcome_write_failure_leaves_single_use_unknown(self):
        identifier = self.approved()
        with (
            patch.object(
                permissions, "finish", side_effect=sqlite3.OperationalError("locked")
            ),
            self.assertLogs("pascal.engine", level="WARNING"),
        ):
            self.consume(identifier)
        self.assertTrue(self.destination.exists())
        self.assertEqual(self.reviewer.inspect(identifier)["outcome"], "unknown")
        with self.assertRaises(PermissionError):
            self.consume(identifier)

    def test_http_redaction_and_exact_body_matching(self):
        args = {
            "method": "POST",
            "url": "https://example.test/path?token=urlsecret",
            "headers": "X-Test: headersecret",
            "query": "x=querysecret",
            "token": "bearersecret",
            "body": "bodysecret",
        }
        identifier = self.pending(lambda: execute("api.send", args))
        inspect = self.reviewer.inspect(identifier)
        with store.db() as c:
            raw = str(dict(c.execute("SELECT * FROM approvals").fetchone()))
        for secret in ("urlsecret", "headersecret", "querysecret", "bearersecret"):
            self.assertNotIn(secret, json.dumps(inspect))
            self.assertNotIn(secret, raw)
        self.assertNotIn("bodysecret", raw)
        self.assertEqual(inspect["arguments"]["body"], "bodysecret")
        self.decide(identifier)
        for key in ("body", "token", "query", "headers", "url"):
            with self.assertRaises(PermissionError):
                execute(
                    "api.send",
                    {**args, key: args[key] + "changed"},
                    approval_id=identifier,
                )
        store.update_profile({"network": False})
        with self.assertRaises(PermissionError):
            execute("api.send", args, approval_id=identifier)

    def test_desktop_terminal_and_automation_boundaries(self):
        payload = {
            "id": "files.copy",
            "args": self.args,
            "source": "CLI",
            "approved": True,
        }
        identifier = self.approved(lambda: self.app.dispatch("run", payload))
        with self.assertRaises(PermissionError):
            Desktop().dispatch("run", {**payload, "approval_id": identifier})
        for source in ("AI", "Workflow", "Plugin", "Script", "Schedule", "unknown"):
            with self.subTest(source=source), self.assertRaises(PermissionError):
                execute(
                    "files.copy",
                    self.args,
                    source,
                    approved=True,
                    approval_id=identifier,
                )
        self.app.dispatch("run", {**payload, "approval_id": identifier})
        self.assertTrue(self.destination.exists())
        terminal_dest = self.root / "terminal.txt"
        line = f'files.copy --path "{self.source}" --destination "{terminal_dest}" --approve'
        token = self.approved(lambda: self.app.dispatch("terminal", {"line": line}))
        with self.assertRaises(PermissionError):
            self.app.dispatch("terminal", {"line": "approvals review " + token})
        self.app.dispatch("terminal", {"line": line + " --approval-id " + token})
        self.assertTrue(terminal_dest.exists())
        store.update_profile({"network": False})
        for source in ("CLI", "Terminal", "GUI", "Workflow", "AI", "Schedule"):
            with self.assertRaisesRegex(PermissionError, "disabled"):
                execute("localapi.health", {}, source)
        with self.assertRaisesRegex(ValueError, "disabled"):
            automation.sequence([{"tool": "localapi.health"}])

    def test_protected_files_and_audit_when_history_disabled(self):
        store.update_profile({"history": False})
        identifier = self.approved()
        self.consume(identifier)
        self.assertEqual(store.history(), [])
        self.assertEqual(self.reviewer.history()[0]["outcome"], "succeeded")
        for filename in (permissions.KEY_NAME, "workstation.sqlite3"):
            path = str(store.data_dir() / filename)
            with self.assertRaises(PermissionError):
                execute("files.inspect", {"path": path})
            with self.assertRaises(PermissionError):
                execute("sqlite.write", {"path": path, "statement": "SELECT 1"})

    def test_clear_history_leaves_only_the_approval_audit(self):
        execute("hash.text", {"text": "fixture"})
        identifier = self.approved(lambda: self.app.dispatch("clear_history", {}))
        self.assertTrue(store.history())
        self.app.dispatch("clear_history", {"approval_id": identifier})
        self.assertEqual(store.history(), [])
        self.assertEqual(self.reviewer.inspect(identifier)["outcome"], "succeeded")

    def test_native_export_binds_dialog_selection_and_content(self):
        window = unittest.mock.Mock()
        self.app.window = window
        window.create_file_dialog.return_value = [str(self.destination)]
        payload = {"name": "summary.txt", "text": "reviewed"}
        identifier = self.approved(lambda: self.app.dispatch("export", payload))
        self.assertFalse(self.destination.exists())
        retry = {**payload, "approval_id": identifier}
        with self.assertRaises(PermissionError):
            self.app.dispatch("export", {**retry, "text": "changed"})
        result = self.app.dispatch("export", {**retry, "path": str(self.source)})
        self.assertTrue(result["saved"])
        window.create_file_dialog.assert_called_once()
        self.assertEqual(self.destination.read_text(), "reviewed")
        self.assertEqual(self.source.read_text(), "fixture")
        with self.assertRaises(PermissionError):
            self.app.dispatch("export", retry)
        store.update_profile({"modifications": False})
        with self.assertRaises(PermissionError):
            self.app.dispatch("export", payload)

    def test_installation_guide_obeys_network_policy(self):
        with patch("pascal.desktop.webbrowser.open") as launch:
            store.update_profile({"network": False})
            with self.assertRaises(PermissionError):
                self.app.dispatch("install_guide", {"binary": "git"})
            launch.assert_not_called()
            store.update_profile({"network": True})
            self.app.dispatch("install_guide", {"binary": "git"})
            launch.assert_called_once()

    def test_schedule_correlates_steps_and_cannot_elevate(self):
        store.save("workflow", "safe", [{"tool": "hash.text"}])
        store.save("workflow", "blocked", [{"tool": "files.copy", "args": self.args}])
        for name in ("safe", "blocked"):
            automation.schedule(name + "-job", name, 60)
        with store.db() as c:
            c.execute("UPDATE schedules SET due=0")
        automation.run_due()
        records = store.history()
        self.assertEqual(len(records), 3)
        self.assertTrue(all(row["source"] == "Schedule" for row in records))
        parents = [r for r in records if r["tool"] == "workflow.run"]
        self.assertEqual(sorted(r["ok"] for r in parents), [0, 1])
        step = next(r for r in records if r["tool"] == "hash.text")
        self.assertTrue(step["parent_run_id"])
        self.assertEqual(
            step["parent_run_id"], next(r["run_id"] for r in parents if r["ok"])
        )
        self.assertFalse(self.destination.exists())
        self.assertEqual(self.reviewer.history(), [])

    def test_restricted_child_cannot_switch_profile(self):
        def switch(**_):
            return execute("system.info", {}, "Workflow")

        with (
            patch.dict(HANDLERS, {"hash.text": switch}),
            self.assertRaisesRegex(PermissionError, "switch execution profiles"),
        ):
            execute("hash.text", {}, "Plugin")

    def test_cloud_request_obeys_network_policy_before_credential_access(self):
        assistant.configure("OpenAI", "fixture", "", "")
        store.update_profile({"network": False})
        with (
            patch.object(assistant.keyring, "get_password") as read_key,
            self.assertRaisesRegex(PermissionError, "disabled"),
        ):
            self.app.dispatch("ai", {"message": "fixture"})
        read_key.assert_not_called()

    def test_interactive_cli_review_requires_explicit_decision(self):
        identifier = self.pending()
        command = ["approvals", "review", identifier]
        with (
            patch.object(sys.stdin, "isatty", return_value=True),
            patch.object(sys.stdout, "isatty", return_value=True),
            patch("builtins.print") as display,
            patch("builtins.input", side_effect=["", "approve"]),
        ):
            self.assertEqual(cli.invoke(command)["status"], "pending")
            self.assertEqual(cli.invoke(command)["status"], "approved")
            view = json.loads(display.call_args.args[0])
            self.assertNotIn("review_token", view)
            self.assertEqual(view["target"], str(self.destination.resolve()))
        self.assertFalse(self.destination.exists())
        self.consume(identifier)
        self.assertTrue(self.destination.exists())

    def test_cli_noninteractive_pending_and_cross_process_retry(self):
        def launch(*args):
            return subprocess.run(
                [sys.executable, "-m", "pascal", *args],
                text=True,
                input="",
                capture_output=True,
                timeout=60,
                check=False,
            )

        args = [
            "run",
            "files.copy",
            "--path",
            str(self.source),
            "--destination",
            str(self.destination),
        ]
        pending = launch(*args, "--approve")
        self.assertEqual(pending.returncode, 3, pending.stderr)
        identifier = json.loads(pending.stderr)["approval_id"]
        self.assertEqual(launch("approvals", "review", identifier).returncode, 1)
        self.assertFalse(self.destination.exists())
        self.decide(identifier)
        result = launch(*args, "--approval-id", identifier)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.destination.exists())
        self.assertEqual(launch(*args, "--approval-id", identifier).returncode, 1)

    def test_upgrade_from_phase_one_and_rollback(self):
        legacy = self.root / "legacy"
        os.environ["PASCAL_DATA_DIR"] = str(legacy)
        with store.db() as c:
            store._create_core(c)
            c.execute(
                "INSERT INTO activity(tool,run_id) VALUES('hash.text','existing')"
            )
            c.execute("INSERT INTO docs VALUES('workflow','old','[]')")
            c.execute("INSERT INTO schedules VALUES('nightly','old',60,100,1,'input')")
            c.execute("CREATE TABLE approvals(conflict TEXT)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertNotIn(
                "approval_id",
                {r["name"] for r in c.execute("PRAGMA table_info(activity)")},
            )
            c.execute("DROP TABLE approvals")
        store.initialize()
        store.initialize()
        self.assertEqual(store.history()[0]["run_id"], "existing")
        self.assertEqual(store.items("workflow")["old"], [])
        self.assertEqual(automation.schedules()[0]["input"], "input")
        self.assertEqual(self.reviewer.history(), [])
