"""Project-scope integration tests with disposable folders and an in-memory vault."""

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from pascal import (
    assistant,
    automation,
    cli,
    host,
    lifecycle,
    permissions,
    projects,
    store,
)
from pascal.desktop import Desktop
from pascal.engine import HANDLERS, ExecutionRequest, execute, execute_request


class ProjectTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        old = os.environ.get("PASCAL_DATA_DIR")
        if old is None:
            self.addCleanup(os.environ.pop, "PASCAL_DATA_DIR", None)
        else:
            self.addCleanup(os.environ.__setitem__, "PASCAL_DATA_DIR", old)
        os.environ["PASCAL_DATA_DIR"] = str(self.folder / "state")
        self.app = Desktop()
        self.addCleanup(self.app.close)
        self.roots = [self.folder / "alpha", self.folder / "beta"]
        for path in self.roots:
            path.mkdir()
            (path / "note.txt").write_text(path.name, encoding="utf-8")
        self.a, self.b = [projects.register(p.name, str(p))["id"] for p in self.roots]
        self.inputs = {"path": "note.txt", "destination": "copy.txt"}

    def pending(self):
        with self.assertRaises(permissions.PendingApproval) as caught:
            execute("files.copy", self.inputs)
        return caught.exception

    def approve(self, p):
        reviewer = self.app.reviewer
        view = reviewer.inspect(p.approval_id)
        reviewer.decide(p.approval_id, "approved", view["review_token"])

    def test_discovery_is_bounded_and_read_only(self):
        base = self.folder / "search"
        src = base / "source"
        src.mkdir(parents=True)
        (src / "pyproject.toml").write_text("[project]")
        (src / "package.json").write_text('{"scripts":{"install":"unused"}}')
        hidden = src / "node_modules" / "sub"
        hidden.mkdir(parents=True)
        (hidden / "package.json").write_text("{}")

        def files():
            return {p: p.stat().st_mtime_ns for p in base.rglob("*")}

        before = files()
        with patch("subprocess.Popen", side_effect=AssertionError):
            found = cli.invoke(["projects", "discover", str(base)])
        self.assertEqual(files(), before)
        self.assertEqual(len(projects.recent()), 2)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["technologies"], ["Node.js", "Python"])
        registered = cli.invoke(["projects", "import", str(src)])
        self.assertEqual(registered["root"], str(src.resolve()))
        self.assertEqual(files(), before)
        self.assertFalse(registered["profile"]["network"])

    def test_recent_identity_and_independent_desktops(self):
        other = Desktop()
        self.addCleanup(other.close)
        self.app.dispatch("project_switch", {"id": self.a})
        self.assertEqual(projects.recent()[0]["id"], self.a)
        other.dispatch("project_switch", {"id": self.b})
        self.assertEqual(self.app.dispatch("state", {})["project"]["id"], self.a)
        self.assertEqual(other.dispatch("state", {})["project"]["id"], self.b)
        store.initialize()
        self.assertEqual(projects.get(self.a)["name"], "alpha")
        self.assertEqual(projects.recent()[0]["id"], self.b)
        self.assertEqual(projects.activity(self.a)[0]["event"], "opened")

    def test_projects_block_traversal_overlap_aliases_and_private_data(self):
        nested = self.roots[0] / "nested"
        nested.mkdir()
        for root in (nested, self.roots[0], self.folder, store.data_dir()):
            with self.assertRaises((ValueError, PermissionError)):
                projects.register("overlap", str(root))
        hard = self.roots[0] / "hard"
        os.link(self.roots[1] / "note.txt", hard)
        with projects.use(self.a):
            for path in (
                "../beta/note.txt",
                str(self.roots[1] / "note.txt"),
                "hard",
                "note.txt:stream",
                str(store.data_dir() / "workstation.sqlite3"),
            ):
                with self.subTest(path=path), self.assertRaises(PermissionError):
                    execute("files.inspect", {"path": path})
            self.assertNotIn("hard", [r["name"] for r in execute("files.list")])
            with self.assertRaises(PermissionError):
                execute("sqlite.query", {"path": str(self.roots[1] / "store.db")})
            with self.assertRaises(PermissionError):
                cli.invoke(
                    ["workflow", "import", "unsafe", str(self.roots[1] / "note.txt")]
                )
            with self.assertRaises(PermissionError):
                with projects.use(self.b):
                    self.fail("Scope escaped")
        self.assertEqual((self.roots[1] / "note.txt").read_text(), "beta")

    def test_link_or_junction_escape(self):
        link = self.roots[0] / "junction"
        if os.name == "nt":
            # The fixture uses an unprivileged local directory junction on Windows.
            subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    "New-Item -ItemType Junction -Path $env:PASCAL_TEST_LINK -Target $env:PASCAL_TEST_DEST | Out-Null",
                ],
                env={
                    **os.environ,
                    "PASCAL_TEST_LINK": str(link),
                    "PASCAL_TEST_DEST": str(self.roots[1]),
                },
                check=True,
                timeout=30,
                capture_output=True,
            )
        else:
            link.symlink_to(self.roots[1], target_is_directory=True)
        self.assertTrue(link.is_dir())
        with projects.use(self.a), self.assertRaises(PermissionError):
            execute("files.inspect", {"path": "junction/note.txt"})

    def test_root_replacement_rejected(self):
        first = self.roots[0]
        first.rename(first.with_name("previous"))
        first.mkdir()
        with projects.use(self.a), self.assertRaisesRegex(PermissionError, "root"):
            execute("files.list")

    def test_documents_workflows_and_history_are_scoped(self):
        store.save("snippet", "shared", "global")
        for pid, text in ((self.a, "alpha"), (self.b, "beta")):
            with projects.use(pid):
                store.save("snippet", "shared", text)
                store.save(
                    "workflow", "build", [{"tool": "hash.text", "args": {"text": text}}]
                )
                store.save("script", "build", "hash.text " + json.dumps({"text": text}))
                automation.schedule("build", "build", 60)
                self.assertEqual(
                    execute("script.run", {"name": "build"})["output"],
                    hashlib.sha256(text.encode()).hexdigest(),
                )
        with store.db() as c:
            c.execute("UPDATE schedules SET due=0")
        automation.run_due()
        for pid, text in ((self.a, "alpha"), (self.b, "beta")):
            with projects.use(pid):
                self.assertEqual(store.items("snippet")["shared"], text)
                self.assertEqual(len(automation.schedules()), 1)
                self.assertEqual(
                    sum(row["source"] == "Schedule" for row in store.history()), 2
                )
                self.assertEqual({r["project_id"] for r in lifecycle.runs()}, {pid})
                self.assertEqual(
                    cli.invoke(["workflow", "run", "build"])["output"],
                    hashlib.sha256(text.encode()).hexdigest(),
                )
        self.assertEqual(store.items("snippet")["shared"], "global")
        self.assertEqual(store.history(), [])
        self.assertEqual(automation.schedules(), [])

    def test_grants_do_not_cross_projects_or_override_global(self):
        for pid in (self.a, self.b):
            projects.configure(pid, {"modifications": True})
        with projects.use(self.a):
            p = self.pending()
            self.approve(p)
            self.assertEqual(
                self.app.reviewer.inspect(p.approval_id)["project_id"], self.a
            )
        with projects.use(self.b):
            self.assertEqual(self.app.reviewer.history(), [])
            with self.assertRaises(PermissionError):
                self.app.reviewer.inspect(p.approval_id)
            with self.assertRaises(PermissionError):
                execute("files.copy", self.inputs, approval_id=p.approval_id)
        with self.assertRaises(PermissionError):
            self.app.reviewer.inspect(p.approval_id)
        with projects.use(self.a):
            execute("files.copy", self.inputs, approval_id=p.approval_id)
        self.assertFalse((self.roots[1] / "copy.txt").exists())
        store.update_profile({"modifications": False})
        with projects.use(self.b), self.assertRaisesRegex(PermissionError, "disabled"):
            execute("files.copy", self.inputs)

    def test_policy_revision_invalidates_approval_and_stale_settings(self):
        with projects.use(self.a), self.assertRaisesRegex(PermissionError, "disabled"):
            execute("files.copy", self.inputs)
        projects.configure(self.a, {"modifications": True})
        with projects.use(self.a):
            p = self.pending()
            self.approve(p)
        projects.configure(self.a, {"modifications": False})
        projects.configure(self.a, {"modifications": True})
        with projects.use(self.a):
            self.assertEqual(
                self.app.reviewer.inspect(p.approval_id)["status"], "cancelled"
            )
            with self.assertRaises(PermissionError):
                execute("files.copy", self.inputs, approval_id=p.approval_id)
        with self.assertRaises(ValueError):
            projects.configure(self.a, {}, revision=1)

    def test_read_review_and_delegation_require_explicit_grants(self):
        projects.configure(self.a, {"review_reads": True})
        with projects.use(self.a):
            with self.assertRaises(permissions.PendingApproval):
                execute("files.list")
            with self.assertRaises(PermissionError):
                execute("hash.text", {}, "AI")
        projects.configure(
            self.a, {"agents": {"operator": ["hash.text", "workflow.run"]}}
        )
        with projects.use(self.a):
            self.assertEqual(len(execute("hash.text", {}, "AI")), 64)
            store.save("workflow", "w", [{"tool": "system.info"}])
            snap = automation.snapshot_plan(
                [{"tool": "workflow.run", "args": {"name": "w"}}]
            )
            with self.assertRaisesRegex(ValueError, "explicit grant"):
                automation.run_snapshot(json.dumps(snap), "fixture")
        with projects.use(self.b), self.assertRaises(PermissionError):
            execute("hash.text", {}, "AI")
        with self.assertRaises(ValueError):
            projects.configure(self.b, {"agents": {"operator": ["shell.open"]}})

    def test_private_run_controls_retry_keys_and_terminal(self):
        req = ExecutionRequest("hash.text", {"text": "one"}, idempotency_key="idem")
        with projects.use(self.a):
            rid = execute_request(req).run_id
        with projects.use(self.b):
            self.assertNotEqual(execute_request(req).run_id, rid)
            for fn in (lifecycle.runs, lifecycle.cancel, lifecycle.events):
                with self.assertRaises(PermissionError):
                    fn(rid)
        self.app.dispatch("project_switch", {"id": self.a})
        for cmd in ("--project " + self.b + " files.list", "projects show " + self.b):
            with self.assertRaises(PermissionError):
                self.app.dispatch("terminal", {"line": cmd})
        with self.assertRaises(PermissionError):
            self.app.dispatch("shell_open", {})
        with self.assertRaises(PermissionError):
            self.app.dispatch(
                "run", {"id": "environment.install", "args": {"binary": "git"}}
            )
        self.assertEqual(
            self.app.dispatch("terminal", {"line": "files.hash note.txt"}),
            hashlib.sha256(b"alpha").hexdigest(),
        )

    def test_background_context_survives_switch_and_stale_ui_cannot_write(self):
        self.app.dispatch("project_switch", {"id": self.a})
        ready, release = threading.Event(), threading.Event()

        def held(**_):
            ready.set()
            release.wait(12)
            return store.scope.get()

        with patch.dict(HANDLERS, {"hash.text": held}):
            rid = self.app.dispatch("submit_run", {"id": "hash.text"})
            try:
                self.assertTrue(ready.wait(5))
                with self.assertRaises(PermissionError):
                    projects.change_status(self.a, "archive")
                self.app.dispatch("project_switch", {"id": self.b})
                with self.assertRaises(ValueError):
                    self.app.dispatch("run_result", {"run_id": rid})
                with self.assertRaises(PermissionError):
                    self.app.dispatch(
                        "save",
                        {"kind": "snippet", "name": "x", "value": "old"},
                        epoch=1,
                    )
                self.assertEqual(store.items("snippet"), {})
            finally:
                release.set()
        self.app.dispatch("project_switch", {"id": self.a})
        for _ in range(200):
            result = self.app.dispatch("run_result", {"run_id": rid})
            if result["ready"]:
                break
            time.sleep(0.02)
        self.assertEqual(result["value"], self.a)

    def test_vault_aliases_are_bound_to_project_and_https_origin(self):
        vault = {}
        with (
            patch("keyring.get_password", side_effect=lambda s, k: vault.get((s, k))),
            patch(
                "keyring.set_password",
                side_effect=lambda s, k, v: vault.__setitem__((s, k), v),
            ),
            patch(
                "keyring.delete_password", side_effect=lambda s, k: vault.pop((s, k))
            ),
        ):
            for pid, value in ((self.a, "private-alpha"), (self.b, "private-beta")):
                with projects.use(pid):
                    projects.secret(
                        "store", "service", "https://api.example.test", value
                    )
                    self.assertEqual(
                        projects.token_for(
                            "@project:service", "https://api.example.test/a"
                        ),
                        value,
                    )
                    for url in (
                        "https://other.example.test",
                        "http://api.example.test",
                        "https://api.example.test:8443",
                    ):
                        with self.assertRaises(PermissionError):
                            projects.token_for("@project:service", url)
                    assistant.configure("OpenAI", "fixture", "", value)
                    self.assertNotIn(value, json.dumps(projects.export_profile(pid)))
                    self.assertNotIn(value, json.dumps(store.items("credentials")))
            self.assertEqual(len(vault), 4)
            with self.assertRaises(PermissionError):
                projects.token_for("@project:service", "https://api.example.test")
            projects.change_status(self.a, "archive")
            projects.change_status(self.a, "remove", self.a)
            self.assertEqual(set(vault.values()), {"private-beta"})
            with store.db() as c:
                for table in ("docs", "project_activity", "projects"):
                    self.assertNotIn(
                        "private-",
                        str([tuple(r) for r in c.execute("SELECT * FROM " + table)]),
                    )

    def test_cloud_credentials_and_context_do_not_fall_back(self):
        vault = {}
        with (
            patch("keyring.get_password", side_effect=lambda s, k: vault.get((s, k))),
            patch(
                "keyring.set_password",
                side_effect=lambda s, k, v: vault.__setitem__((s, k), v),
            ),
            patch.object(assistant, "build_opener") as opener,
        ):
            opener.return_value.open.return_value.__enter__.return_value.read.return_value = b'{"choices":[{"message":{"content":"ok"}}]}'
            assistant.configure("OpenAI", "fixture", "", "global-key")
            for pid, label in ((self.a, "apple"), (self.b, "berry")):
                projects.configure(pid, {"ai_context": label, "network": True})
                with projects.use(pid):
                    assistant.configure("OpenAI", "fixture", "", "")
                    with self.assertRaisesRegex(ValueError, "API key"):
                        assistant.respond("hello")
                    assistant.configure("OpenAI", "fixture", "", label + "-key")
                    assistant.respond("hello")
                    req = opener.return_value.open.call_args.args[0]
                    self.assertEqual(
                        req.headers["Authorization"], "Bearer " + label + "-key"
                    )
                    self.assertIn(label, req.data.decode())
                    self.assertNotIn(
                        "berry" if label == "apple" else "apple", req.data.decode()
                    )

    def test_archive_export_import_and_removal_retain_source(self):
        profile = {
            "ai_context": "hidden context",
            "description": "private note",
            "agents": {"operator": ["hash.text"]},
            "github": "example/alpha",
            "github_account": "example",
            "network": True,
            "modifications": True,
            "references": ["note.txt"],
            "dependencies": ["requests>=2"],
            "environment": "Python 3.11",
        }
        projects.configure(self.a, profile)
        with projects.use(self.a):
            store.save("workflow", "w", [{"tool": "hash.text"}])
            automation.schedule("nightly", "w", 60)
            p = self.pending()
        portable = projects.export_profile(self.a)
        encoded = json.dumps(portable)
        for private in (
            "hidden context",
            "private note",
            str(self.roots[0]),
            "agents",
            "modifications",
            "network",
        ):
            self.assertNotIn(private, encoded)
        with self.assertRaises(PermissionError):
            projects.change_status(self.a, "remove", self.a)
        projects.change_status(self.a, "archive")
        with self.assertRaises(PermissionError):
            cli.invoke(["--project", self.a, "files.list"])
        with store.db() as c:
            c.execute("UPDATE schedules SET due=0")
        automation.run_due()
        projects.change_status(self.a, "restore")
        with projects.use(self.a):
            self.assertEqual(
                self.app.reviewer.inspect(p.approval_id)["status"], "cancelled"
            )
            self.assertEqual(automation.schedules()[0]["due"], 0)
        projects.change_status(self.a, "archive")
        with self.assertRaises(PermissionError):
            projects.change_status(self.a, "remove", self.b)
        projects.change_status(self.a, "remove", self.a)
        self.assertEqual((self.roots[0] / "note.txt").read_text(), "alpha")
        new = projects.management(
            "import", {"manifest": portable, "root": str(self.roots[0])}
        )
        self.assertNotEqual(new["id"], self.a)
        self.assertFalse(new["profile"]["modifications"])
        self.assertEqual(new["profile"]["github"], "example/alpha")
        with projects.use(new["id"]):
            self.assertEqual(store.items("workflow"), {})
            self.assertEqual(self.app.reviewer.history(), [])

    def test_engineering_tools_use_registry_and_report_diagnostics(self):
        path = self.roots[0]
        (path / ".venv" / "Lib" / "site-packages" / "sample-1.5.dist-info").mkdir(
            parents=True
        )
        (path / ".venv" / "pyvenv.cfg").write_text("version = 3.11.9")
        projects.configure(self.a, {"environment_dir": ".venv"})
        (path / "app.py").write_text("def broken(:\n")
        (path / "package.json").write_text('{"dependencies":{"example":"1.0.0"}}')
        (path / "pascal-tests.json").write_text(
            json.dumps(
                [
                    {
                        "tool": "hash.text",
                        "args": {"text": "x"},
                        "expected": hashlib.sha256(b"x").hexdigest(),
                    },
                    {"tool": "hash.text", "args": {"text": "y"}, "expected": "other"},
                ]
            )
        )
        with projects.use(self.a):
            self.assertEqual(execute("project.debug", {"path": "app.py"})["line"], 1)
            inventory = execute("project.dependencies")
            self.assertEqual(inventory["packages"], ["example"])
            self.assertEqual(inventory["runtime"]["packages"], ["sample-1.5"])
            self.assertEqual(inventory["runtime"]["python"], "3.11.9")
            result = execute("project.tests")
            self.assertEqual((result["passed"], result["total"]), (1, 2))
            self.assertEqual(sum(bool(r["parent_run_id"]) for r in lifecycle.runs()), 2)
            (path / "pascal-tests.json").write_text(
                '[{"tool":"files.copy","args":{},"expected":null}]'
            )
            with self.assertRaises(ValueError):
                execute("project.tests")

    def test_git_is_bound_to_associated_repository(self):
        repo = self.roots[0] / "repo"
        repo.mkdir()
        host.git(repo, ["init"])
        (repo / "inside.txt").write_text("marker")
        expected = host.git(repo, ["status", "--short", "--branch"])
        projects.configure(self.a, {"repository": "repo", "modifications": True})
        with projects.use(self.a):
            self.assertEqual(execute("git.status"), expected)
            self.assertIn("inside.txt", expected)
            with self.assertRaises(PermissionError):
                execute("git.status", {"repo": str(self.roots[1])})
            with self.assertRaises(PermissionError):
                execute("git.change", {"action": "Stage", "value": "../note.txt"})
            with (repo / ".git" / "config").open("a") as cfg:
                cfg.write("\n[include]\n    path = somewhere\n")
            with self.assertRaises(PermissionError):
                execute("git.status")

    def test_real_cli_and_gui_share_scoped_files(self):
        def launch(*args):
            return subprocess.run(
                [sys.executable, "-m", "pascal", *args],
                capture_output=True,
                text=True,
                timeout=30,
            )

        read = launch("--project", self.a, "files.hash", "note.txt")
        self.assertEqual(read.returncode, 0, read.stderr)
        self.app.dispatch("project_switch", {"id": self.a})
        self.assertEqual(
            self.app.dispatch(
                "run", {"id": "files.hash", "args": {"path": "note.txt"}}
            ),
            read.stdout.strip(),
        )
        self.assertEqual(
            {r["caller_type"] for r in self.app.dispatch("runs", {})}, {"CLI", "GUI"}
        )
        deny = launch(
            "--project", self.a, "files.hash", str(self.roots[1] / "note.txt")
        )
        self.assertEqual(deny.returncode, 1)
        self.assertIn("outside", deny.stderr)

    def test_schema_three_rollback_and_global_legacy_approval(self):
        source, dest = self.roots[0] / "note.txt", self.folder / "legacy-copy"
        args = {"path": str(source), "destination": str(dest)}
        with self.assertRaises(permissions.PendingApproval) as caught:
            execute("files.copy", args)
        self.approve(caught.exception)
        store.save("workflow", "legacy", [{"tool": "hash.text"}])
        automation.schedule("legacy", "legacy", 60)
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
            ):
                c.execute("DROP TABLE " + table)
            old_signature = c.execute("SELECT signature FROM approvals").fetchone()[0]
            for table in ("runs", "activity", "approvals"):
                c.execute(f"DROP INDEX {table}_scope")
                c.execute(f"ALTER TABLE {table} DROP COLUMN project_id")
            c.execute("DROP TABLE projects")
            c.execute("DROP TABLE project_activity")
            c.execute("ALTER TABLE docs RENAME TO fixture_docs")
            c.execute("ALTER TABLE schedules RENAME TO fixture_schedules")
            c.execute(
                "CREATE TABLE docs(kind TEXT,name TEXT,value TEXT NOT NULL,PRIMARY KEY(kind,name))"
            )
            c.execute("INSERT INTO docs SELECT kind,name,value FROM fixture_docs")
            c.execute(
                "CREATE TABLE schedules(name TEXT PRIMARY KEY,recipe TEXT,seconds INTEGER,due REAL,enabled INTEGER,input TEXT)"
            )
            c.execute(
                "INSERT INTO schedules SELECT name,recipe,seconds,due,enabled,input FROM fixture_schedules"
            )
            c.execute("PRAGMA user_version=3")
            c.execute("CREATE TABLE previous_schedules(conflict INTEGER)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 3)
            self.assertNotIn(
                "project_id",
                [r["name"] for r in c.execute("PRAGMA table_info(approvals)")],
            )
            c.execute("DROP TABLE previous_schedules")
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertEqual(
                c.execute("SELECT signature FROM approvals").fetchone()[0],
                old_signature,
            )
        self.assertIn("legacy", store.items("workflow"))
        self.assertEqual(automation.schedules()[0]["name"], "legacy")
        execute("files.copy", args, approval_id=caught.exception.approval_id)
        self.assertEqual(dest.read_text(), "alpha")

    def test_signed_scope_tampering_is_rejected(self):
        projects.configure(self.a, {"modifications": True})
        projects.configure(self.b, {"modifications": True})
        with projects.use(self.a):
            p = self.pending()
            self.approve(p)
        with store.db() as c:
            c.execute(
                "UPDATE approvals SET project_id=? WHERE approval_id=?",
                (self.b, p.approval_id),
            )
        with projects.use(self.b):
            with self.assertRaisesRegex(PermissionError, "integrity"):
                self.app.reviewer.inspect(p.approval_id)
            with self.assertRaisesRegex(PermissionError, "integrity"):
                execute("files.copy", self.inputs, approval_id=p.approval_id)
        self.assertFalse((self.roots[1] / "copy.txt").exists())

    def test_revoke_before_queued_dispatch(self):
        store.update_profile({"execution": {"workers": 1}})
        projects.configure(self.a, {"modifications": True})
        self.app.dispatch("project_switch", {"id": self.a})
        original = {"id": "files.copy", "args": self.inputs}
        with self.assertRaises(permissions.PendingApproval) as caught:
            self.app.dispatch("run", original)
        p = caught.exception
        with projects.use(self.a):
            self.approve(p)
        entered = threading.Event()
        release = threading.Event()

        def hold(**_):
            entered.set()
            release.wait(10)
            return "done"

        with patch.dict(HANDLERS, {"hash.text": hold}):
            self.app.dispatch("submit_run", {"id": "hash.text"})
            try:
                self.assertTrue(entered.wait(5))
                rid = self.app.dispatch(
                    "submit_run", {**original, "approval_id": p.approval_id}
                )
                self.assertEqual(
                    self.app.dispatch("run_show", {"run_id": rid})["state"], "queued"
                )
                projects.configure(self.a, {"modifications": False})
            finally:
                release.set()
            with self.assertRaises(PermissionError):
                for _ in range(200):
                    result = self.app.dispatch("run_result", {"run_id": rid})
                    if result["ready"]:
                        self.fail("Revoked job dispatched")
                    time.sleep(0.02)
        self.assertFalse((self.roots[0] / "copy.txt").exists())
        self.assertEqual(
            self.app.dispatch("approval_inspect", {"approval_id": p.approval_id})[
                "status"
            ],
            "cancelled",
        )

    def test_project_activity_clear_and_saved_items_do_not_cross_scopes(self):
        for pid in (self.a, self.b):
            self.app.dispatch("project_switch", {"id": pid})
            self.app.dispatch("save", {"kind": "snippet", "name": "same", "value": pid})
            self.app.dispatch("run", {"id": "hash.text", "args": {"text": pid}})
        with self.assertRaises(permissions.PendingApproval) as caught:
            self.app.dispatch("clear_history", {})
        with projects.use(self.b):
            self.approve(caught.exception)
        self.app.dispatch(
            "clear_history", {"approval_id": caught.exception.approval_id}
        )
        self.assertEqual(self.app.dispatch("history", {}), [])
        self.app.dispatch("project_switch", {"id": self.a})
        self.assertEqual(len(self.app.dispatch("history", {})), 1)
        self.assertEqual(
            self.app.dispatch("state", {})["docs"]["snippet"]["same"], self.a
        )
        with self.assertRaises(PermissionError):
            self.app.dispatch("project", {"action": "export", "id": self.b})
