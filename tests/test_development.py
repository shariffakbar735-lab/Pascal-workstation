"""Development Workbench integration through genuine project sessions and reviewed actions."""

import json
import shutil
import sqlite3
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import legacy_schema
import test_laboratory
from test_laboratory import wait_until

from pascal import (
    dev_debug,
    dev_files,
    dev_process,
    dev_services,
    permissions,
    projects,
    store,
)


class DevelopmentTests(unittest.TestCase):
    base = test_laboratory.LabTests
    manager, op, grant, step = base.manager, base.op, base.grant, base.step
    switch, register, begin, wait, review, endpoint = (
        base.switch,
        base.register,
        base.begin,
        base.wait,
        base.review,
        base.endpoint,
    )

    def setUp(self):
        self.base.setUp(self)
        self.pid = self.register(
            network=True, modifications=True, github="example/sandbox"
        )
        self.p = self.root / "Alpha"
        self.switch(self.pid)

    def dispatch(self, op, **params):
        return self.app.dispatch(op, params)

    def allow(self, exc):
        aid = exc.approval_id
        self.preview = self.dispatch("approval_inspect", approval_id=aid)
        self.dispatch(
            "approval_decide",
            approval_id=aid,
            decision="approved",
            review_token=self.preview["review_token"],
        )
        return aid

    def call(self, op, **args):
        data = dict(id=op if "." in op else "dev." + op, args=args)
        try:
            return self.dispatch("run", **data)
        except permissions.PendingApproval as exc:
            aid = self.allow(exc)
        return self.dispatch("run", **data, approval_id=aid)

    def approved(self, op, **args):
        payload = dict(id="dev." + op, args=args)
        with self.assertRaises(permissions.PendingApproval) as hit:
            self.dispatch("run", **payload)
        return dict(**payload, approval_id=self.allow(hit.exception))

    def profile(self, kind, name, **values):
        return self.call("profile", kind=kind, name=name, data=json.dumps(values))

    def test_schema_nine_rollback_and_upgrade(self):
        with store.db() as c:
            legacy_schema.drop_development(c)
            c.execute("PRAGMA user_version=9")
            c.execute("CREATE TABLE dev_history(fault)")
        with self.assertRaises(sqlite3.Error):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 9)
            self.assertFalse(
                c.execute(
                    "SELECT name FROM sqlite_master WHERE name IN ('dev_profiles','dev_reports')"
                ).fetchall()
            )
            c.execute("DROP TABLE dev_history")
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
        self.assertEqual(self.call("home")["association"], "example/sandbox")

    def test_languages_diagnostics_tree_search(self):
        for lang, s in dev_files.LANG.items():
            path = "doc." + s.split()[0]
            (self.p / path).write_text("word")
            self.assertEqual(self.call("open", path=path)["language"], lang)
        (self.p / "package.json").write_text("{")
        (self.p / "pnpm-lock.yaml").write_text("x: []")
        (self.p / "yarn.lock").write_text("")
        self.assertIn(
            "Node scripts", {r["config"] for r in self.call("tree")["entries"]}
        )
        self.assertIn(
            "source.py",
            [
                r["path"]
                for r in self.call("search", query="print", mode="Content")["matches"]
            ],
        )
        self.assertEqual(
            self.call("search", query="source.py")["matches"][0]["path"], "source.py"
        )
        findings = self.call("diagnostics")["diagnostics"]
        self.assertTrue(any(r["source"] == "JSON" for r in findings))
        self.assertTrue(any(r["source"] == "Packages" for r in findings))

    def test_create_rename_delete_confirmed_only(self):
        self.call("file", action="New folder", path="src")
        self.call("file", action="New file", path="src/a.py")
        self.call("file", action="Rename", path="src/a.py", destination="src/b.py")
        with self.assertRaises(PermissionError):
            self.call("file", action="Delete", path="src")
        op = self.approved("file", action="Delete", path="src/b.py")
        self.assertTrue((self.p / "src/b.py").exists())
        self.dispatch("run", **op)
        self.call("file", action="Delete", path="src")
        self.assertFalse((self.p / "src").exists())

    def test_atomic_encoding_diff_and_stale_review(self):
        f = self.p / "file.py"
        f.write_bytes("x=1\r\n".encode("utf-16"))
        original = self.call("open", path=f.name)
        v = dict(path=f.name, sha256=original["sha256"], text="x=2\n")
        self.assertIn("+x=2", self.call("diff", **v)["diff"])
        edit = self.call("save", **v)
        self.assertEqual(f.read_bytes(), "x=2\r\n".encode("utf-16"))
        v.update(sha256=edit["sha256"], text="x=3\n")
        pending = self.approved("save", **v)
        f.write_bytes(b"outside\n")
        with self.assertRaises((ValueError, PermissionError)):
            self.dispatch("run", **pending)
        self.assertEqual(f.read_bytes(), b"outside\n")
        for content in (b"\xa3", b"line\nmixed\r\n"):
            f.write_bytes(content)
            self.assertTrue(self.call("open", path=f.name)["readonly"])

    def test_protected_nested_project_and_machine_boundary(self):
        (self.p / ".env").write_text("private")
        self.switch("")
        with self.assertRaisesRegex(ValueError, "overlaps"):
            self.register("Alpha/Nested")
        nested = self.register("Beta")
        self.switch(self.pid)
        for path in (
            ".env",
            "../state/workstation.sqlite3",
            "../Beta/source.py",
            ".git/HEAD",
        ):
            with self.assertRaises((PermissionError, ValueError)):
                self.call("open", path=path)
        self.call("open", path="source.py")
        rid = self.call("history")["rows"][0]["run"]
        self.profile("Editor", "selected", size="14", tab="2", wrap="On")
        with patch("pascal.dev_state.socket.gethostname", return_value="another"):
            self.assertEqual(self.call("home")["profiles"], {})
            with self.assertRaises(PermissionError):
                self.call("report", run=rid)
        self.switch(nested)
        self.assertEqual(self.call("home")["profiles"], {})
        with self.assertRaises(PermissionError):
            self.call("report", run=rid)
        with self.assertRaises(PermissionError):
            self.call("run", recipe="Python run", source="source.py")

    def test_toolchain_selection_version_and_stale_profile(self):
        python = next(r for r in self.call("tools")["rows"] if r["tool"] == "python")
        self.profile("Toolchain", "selected", python=python["selected"])
        v = self.call("verify", toolchain="python")["report"]
        self.assertTrue(v["usable"])
        self.assertIn("Python 3", v["version"])
        with self.assertRaises(PermissionError):
            self.profile("Toolchain", "selected", python=python["selected"])
        with self.assertRaises(ValueError):
            self.profile("Toolchain", "selected", python="invented")
        with self.assertRaises(ValueError):
            self.call("run", recipe="Custom", arguments='["--password=bad"]')

    def test_python_venv_real_offline_inspection_and_removal(self):
        with self.assertRaises(PermissionError):
            self.call("package", action="pip install", value="example")
        self.call("package", action="Create .venv")
        projects.configure(
            self.pid, dict(projects.get(self.pid)["profile"], environment_dir=".venv")
        )
        output = self.call("package", action="pip list")
        self.assertIn("pip", output["stdout"])
        self.assertEqual(self.call("package", action="pip check")["exit_code"], 0)
        self.assertIn(
            ".venv", self.call("verify", toolchain="python")["report"]["path"]
        )
        self.assertEqual(
            self.call("package", action="pip remove", value="pip")["exit_code"], 0
        )
        with self.assertRaises(dev_process.CommandFailure):
            self.call("package", action="pip list")

    def test_python_tests_success_failure_and_comparison(self):
        f = self.p / "test_local.py"
        f.write_text(
            "import unittest\nclass Cases(unittest.TestCase):\n def test_one(self): pass\n @unittest.skip('later')\n def test_two(self):pass\n"
        )
        result = self.call("run", recipe="unittest")["report"]
        self.assertEqual(
            result["counts"], dict(passed=1, failed=0, skipped=1, errored=0)
        )
        self.assertEqual(
            self.call(
                "run", recipe="unittest", arguments='["test_local.Cases.test_one"]'
            )["report"]["counts"]["skipped"],
            0,
        )
        with f.open("a") as stream:
            stream.write(
                " def test_bad(self):self.fail('designed failure')\n def test_err(self):raise ValueError('test')\n"
            )
        with self.assertRaises(dev_process.CommandFailure) as err:
            self.call("run", recipe="unittest")
        failure = err.exception.result["report"]
        self.assertEqual(failure["counts"]["errored"], 1)
        self.assertEqual(failure["comparison"]["delta"]["failed"], 1)
        self.assertIn("designed failure", err.exception.result["stderr"])
        self.assertEqual(self.call("report", run=failure["run"])["outcome"], "failed")

    def test_changed_build_input_invalidates_approval(self):
        cfg = self.p / "package.json"
        cfg.write_text("{}")
        payload = self.approved("run", recipe="Python run", source="source.py")
        cfg.write_text('{"changed":true}')
        with self.assertRaises(PermissionError):
            self.dispatch("run", **payload)

    @unittest.skipUnless(shutil.which("node"), "Node runtime unavailable")
    def test_actual_node_tap_and_pnpm_build(self):
        (self.p / "sample.test.cjs").write_text(
            "require('node:test')('sample',()=>{});"
        )
        self.assertEqual(
            self.call("run", recipe="Node tests")["report"]["counts"]["passed"], 1
        )
        (self.p / "package.json").write_text(
            '{"name":"local","version":"1.0.0","scripts":{"build":"node build.cjs"}}'
        )
        (self.p / "build.cjs").write_text(
            "const fs=require('fs');fs.mkdirSync('dist');fs.writeFileSync('dist/result.txt','ok');"
        )
        if not next(
            r["selected"] for r in self.call("tools")["rows"] if r["tool"] == "pnpm"
        ):
            self.skipTest("pnpm unavailable")
        result = self.call("run", recipe="pnpm build")["report"]
        self.assertTrue(result["artifacts"])
        self.assertEqual((self.p / "dist/result.txt").read_text(), "ok")

    def test_real_project_typescript_compilation(self):
        compiler = Path("build/editor9/node_modules/typescript")
        if not compiler.exists() or not shutil.which("node"):
            self.skipTest("Install pinned editor builder dependencies first")
        shutil.copytree(compiler.resolve(), self.p / "node_modules/typescript")
        (self.p / "tsconfig.json").write_text(
            '{"compilerOptions":{"outDir":"dist","skipLibCheck":true},"include":["main.ts"]}'
        )
        (self.p / "main.ts").write_text("let answer: number = 42; console.log(answer);")
        self.assertEqual(self.call("run", recipe="TypeScript")["exit_code"], 0)
        self.assertIn(
            "42", self.call("run", recipe="Node run", source="dist/main.js")["stdout"]
        )
        (self.p / "main.ts").write_text("let answer: number = 'wrong';")
        with self.assertRaises(dev_process.CommandFailure) as err:
            self.call("run", recipe="TypeScript")
        self.assertIn("TS2322", str(err.exception.result["report"]["diagnostics"]))

    def test_cancel_running_build_and_deadline(self):
        (self.p / "pause.py").write_text(
            "import time\nopen('started','w').close()\ntime.sleep(60)"
        )
        for cancel in (True, False):
            p = self.approved("run", recipe="Python run", source="pause.py")
            rid = self.dispatch("submit_run", **p, timeout=20 if cancel else 6)
            wait_until(lambda: (self.p / "started").exists())
            if cancel:
                self.dispatch("run_cancel", run_id=rid)
            wait_until(
                lambda: (
                    self.dispatch("run_show", run_id=rid)["state"]
                    not in {"running", "cancelling", "cancel_requested"}
                )
            )
            self.assertEqual(
                self.dispatch("run_show", run_id=rid)["state"], "recovery_required"
            )
            self.assertEqual(
                self.dispatch("run_show", run_id=rid)["error"],
                "cancelled" if cancel else "timeout",
            )
            with self.assertRaisesRegex(PermissionError, "reconciliation"):
                self.call("run", recipe="Python run", source="pause.py")
            self.assertTrue((self.p / "started").exists())
            self.dispatch("run_reconcile", run_id=rid, outcome="applied")
            (self.p / "started").unlink()

    def debugger(self, adapter, file, source):
        (self.p / file).write_text(source)
        rid = self.dispatch(
            "submit_run",
            **self.approved(
                "debug", adapter=adapter, path=file, breakpoints="2", watches="x"
            ),
        )

        def control(cmd="watch"):
            return self.dispatch("debug_control", run_id=rid, command=cmd)

        try:
            wait_until(lambda: control().get("line") == 1)
            with self.assertRaises(PermissionError):
                dev_debug.control("wrong", rid, "continue")
            with self.assertRaises(PermissionError):
                control("evaluate")
            control("over")
            wait_until(lambda: control().get("line") == 2)
            item = control()
            self.assertTrue(item["stack"])
            self.assertIn("1", str(item["watches"]["x"]))
            control("continue")
            wait_until(
                lambda: self.dispatch("run_show", run_id=rid)["state"] == "completed"
            )
            # The ledger is finalized before the Jobs future returns. Poll the
            # ready flag exactly like the desktop and collect the result once.
            result = {}

            def collect():
                result.update(self.dispatch("run_result", run_id=rid))
                return result["ready"]

            wait_until(collect)
            out = result["value"]
            self.assertIn("3", out["output"])
            self.assertGreaterEqual(out["report"]["stops"], 2)
        finally:
            if control()["state"] != "inactive":
                self.dispatch("run_cancel", run_id=rid)

    def test_debug_real_python(self):
        self.debugger("Python", "main.py", "x=1\ny=x+2\nprint(y)\n")

    @unittest.skipUnless(shutil.which("node"), "Node runtime unavailable")
    def test_debug_real_node(self):
        self.debugger("Node.js", "main.cjs", "let x=1;\nlet y=x+2;\nconsole.log(y);\n")

    def test_pause_watches_and_termination(self):
        (self.p / "loop.py").write_text("i=0\nwhile True:\n i+=1\n")
        with self.assertRaises(ValueError):
            self.call("debug", path="loop.py", watches="print(i)")
        rid = self.dispatch("submit_run", **self.approved("debug", path="loop.py"))

        def do(cmd):
            return self.dispatch("debug_control", run_id=rid, command=cmd)

        try:
            wait_until(lambda: do("watch")["state"] == "paused")
            do("continue")
            do("pause")
            wait_until(lambda: do("watch")["state"] == "paused")
        finally:
            self.dispatch("run_cancel", run_id=rid)
        wait_until(lambda: do("watch")["state"] == "inactive")

    def test_http_verbs_variables_history_and_headers(self):
        addr = self.endpoint()
        template = dict(
            url=addr + "/{{route}}",
            variables='{"route":"example"}',
            headers="Accept: application/json",
            query="lang=c++",
            method="POST",
            body="{}",
            token="",
        )
        self.profile("API", "Local", **template)
        for method in dev_services.METHODS:
            v = self.call(
                "request",
                **dict(
                    template,
                    method=method,
                    body="" if method in {"HEAD", "GET"} else "{}",
                ),
            )
            self.assertEqual(v["status"], 200)
            self.assertNotIn("secret-cookie", str(v))
            self.assertEqual(self.server.seen[-1], (method, "/example?lang=c%2B%2B"))
        reports = self.call("history")
        self.assertNotIn("response-private", str(reports))
        self.assertNotIn("example", str(reports))
        for bad in (
            dict(query="token=x"),
            dict(headers="Authorization: abc"),
            dict(token="raw"),
            dict(token="@project:bad"),
            dict(variables='{"password":"secret"}'),
        ):
            with self.assertRaises((ValueError, PermissionError)):
                self.call("request", **dict(template, **bad))

    def test_openapi_yaml_and_token_echo_scrub(self):
        (self.p / "doc.yaml").write_text(
            "openapi: 3.0.1\npaths:\n  /ping:\n    get:\n      summary: Hello\n"
        )
        self.assertEqual(
            self.call("openapi", path="doc.yaml")["paths"][0]["summary"], "Hello"
        )
        (self.p / "doc.yaml").write_text("paths: &x {}\nalias: *x")
        with self.assertRaises(ValueError):
            self.call("openapi", path="doc.yaml")
        fake = dict(
            status=200,
            elapsed_ms=10,
            reason="",
            body='{"value":"vault-secret-123","password":"other"}',
            headers=[("X-Test", "vault-secret-123")],
        )
        with (
            patch("pascal.projects.token_for", return_value="vault-secret-123"),
            patch("pascal.toolkit.send_request", return_value=fake),
        ):
            result = self.call(
                "request", url="https://example.org/", token="@project:local"
            )
        self.assertNotIn("vault-secret-123", str(result))
        self.assertNotIn("other", str(result))

    def test_sqlite_schema_write_read_only_and_redaction(self):
        self.profile(
            "Database", "app", driver="SQLite", path="demo.db", access="Read and write"
        )
        self.call(
            "write",
            profile="app",
            sql="CREATE TABLE notes (id INTEGER PRIMARY KEY, name TEXT UNIQUE)",
        )
        self.call("write", profile="app", sql="INSERT INTO notes VALUES (1,'test')")
        with self.assertRaises((ValueError, sqlite3.Error)):
            self.call("write", profile="app", sql="INSERT INTO notes VALUES (1,'bad')")
        for view in ["Tables", "Columns", "Indexes", "Rows"]:
            self.assertTrue(
                self.call("query", profile="app", table="notes", view=view)["rows"]
            )
        with sqlite3.connect(self.p / "demo.db") as c:
            c.execute("CREATE TABLE personal (password TEXT)")
            c.execute("INSERT INTO personal VALUES ('hidden-value')")
        c.close()
        self.profile(
            "Database", "ro", driver="SQLite", path="demo.db", access="Read only"
        )
        self.assertNotIn(
            "hidden-value",
            str(self.call("query", profile="ro", view="Rows", table="personal")),
        )
        with self.assertRaises(PermissionError):
            self.call("write", profile="ro", sql="DROP TABLE notes")
        for sql in [
            "DELETE FROM notes",
            "SELECT 1; DELETE FROM notes",
            "ATTACH 'outside.db' AS other",
            "PRAGMA user_version=5",
        ]:
            with self.assertRaises((ValueError, PermissionError)):
                self.call("query", profile="ro", view="SQL", sql=sql)
        self.assertNotIn("INSERT INTO", str(self.call("history")))

    def test_server_drivers_tls_transactions_and_vault_contracts(self):
        for engine, driver, port in [
            ("PostgreSQL", "pg8000.dbapi", "5432"),
            ("MySQL", "pymysql", "3306"),
        ]:
            self.profile(
                "Database",
                engine,
                driver=engine,
                host="localhost",
                port=port,
                user="test",
                database="sample",
                access="Read only",
            )
            with patch("pascal.dev_services.keyring.set_password") as put:
                self.call("credential", profile=engine, password="opaque-test")
                self.assertEqual(put.call_args.args[-1], "opaque-test")
                self.assertNotIn("opaque-test", str(self.preview))
            with (
                patch(driver + ".connect") as connect,
                patch(
                    "pascal.dev_services.keyring.get_password",
                    return_value="opaque-test",
                ),
            ):
                cx = connect.return_value
                cur = cx.cursor.return_value
                cur.description = [("n",)]
                cur.fetchone.side_effect = [(1,), None]
                self.assertEqual(
                    self.call("query", profile=engine, view="SQL", sql="SELECT 1")[
                        "rows"
                    ],
                    [["1"]],
                )
                self.assertIn("READ ONLY", str(cur.execute.call_args_list[0]))
                cx.rollback.assert_called_once()
                cx.close.assert_called_once()
                kwargs = connect.call_args.kwargs
                if engine == "MySQL":
                    self.assertTrue(
                        kwargs["ssl_verify_identity"] and kwargs["ssl_verify_cert"]
                    )
                else:
                    self.assertTrue(kwargs["ssl_context"].check_hostname)
            self.assertNotIn(
                b"opaque-test", (store.data_dir() / "workstation.sqlite3").read_bytes()
            )

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_actual_git_changes_branch_stash_and_history(self):
        self.call("git.change", action="Initialize", repo=".")
        for k, v in [
            ("user.name", "PASCAL Test"),
            ("user.email", "test@example.invalid"),
        ]:
            subprocess.run(
                ["git", "-C", str(self.p), "config", "--local", k, v], check=True
            )
        self.call("git.change", action="Stage", repo=".", value="source.py")
        self.call("git.change", action="Commit", repo=".", value="first local")
        self.call("git.change", action="Create branch", repo=".", value="sample")
        self.assertIn("first local", self.call("git.inspect", view="History", repo="."))
        (self.p / "source.py").write_text("print(42)\n")
        changes = self.call("changes")
        self.assertIn("+print(42)", changes["diff"])
        self.assertIn(
            "print(42)",
            self.call("context", kind="Git diff", sha256=changes["sha256"])["diff"],
        )
        self.call("git", action="Stash")
        self.assertNotIn("42", (self.p / "source.py").read_text())
        self.call("git", action="Apply stash")
        self.assertIn("42", (self.p / "source.py").read_text())
        self.assertTrue(
            self.call("run", recipe="Python run", source="source.py")["report"][
                "commit"
            ]
        )

    def test_github_account_and_reviews_fixture(self):
        with self.assertRaises(PermissionError):
            self.call("github", action="Issues", account="undefined")
        response = dict(
            status=200, truncated=False, body='[{"title":"Example","secret":"hidden"}]'
        )
        with (
            patch("pascal.toolkit.send_request", return_value=response) as send,
            patch("pascal.projects.token_for", return_value="token-value"),
        ):
            for action in dev_services.GITHUB + ["Review", "Comment"]:
                kwargs = dict(action=action, number="6", account="one")
                if action in ["Review", "Comment"]:
                    kwargs["message"] = "Reviewed"
                result = self.call(
                    "comment" if "message" in kwargs else "github", **kwargs
                )
                req = send.call_args.args[0]
                self.assertTrue(
                    req.full_url.startswith(
                        "https://api.github.com/repos/example/sandbox/"
                    )
                )
                self.assertEqual(req.get_header("Authorization"), "Bearer token-value")
                self.assertNotIn("hidden", str(result))
                self.assertNotIn("token-value", str(result))

    def test_agent_selection_explicit_grant_and_bounds(self):
        a = self.roles["coding"]
        sha = self.call("open", path="source.py")["sha256"]
        args = dict(
            kind="Selected lines", path="source.py", start="1", end="1", sha256=sha
        )
        with self.assertRaises(PermissionError):
            self.begin(self.step("dev.context", args, a))
        a = self.grant(a, "dev.context")
        oid = self.begin(self.step("dev.context", args, a))
        self.review(oid, "dev.context")
        self.assertEqual(self.wait(oid)["state"], "completed")
        with self.assertRaises(PermissionError):
            self.begin(self.step("dev.run", dict(recipe="unittest"), a))
        (self.p / "source.py").write_text("a" * 5000)
        with self.assertRaises(PermissionError):
            self.call("context", **args)
        args["sha256"] = self.call("open", path="source.py")["sha256"]
        with self.assertRaises(ValueError):
            self.call("context", **args)

    def test_dev_results_redact_known_credentials_and_no_raw_history(self):
        (self.p / "source.py").write_text(
            'print("token = internal-marker")\nprint("safe")'
        )
        data = self.call("run", recipe="Python run", source="source.py")
        self.assertNotIn("internal-marker", str(data))
        self.assertIn("safe", data["stdout"])
        self.assertNotIn("stdout", self.call("report", run=data["report"]["run"]))

    def test_runner_fixtures_and_compiler_diagnostics(self):
        for s, key in [
            ("tests/test_a.py::Test::method PASSED [100%]", "passed"),
            ("test parser ... FAILED", "failed"),
            ("--- SKIP: TestName", "skipped"),
            ("Tests run: 3, Failures: 1, Errors: 1, Skipped: 1", "errored"),
            (" Passed Sample.Test", "passed"),
        ]:
            self.assertEqual(dev_process.test_results(s)[0][key], 1)
        self.assertEqual(
            dev_process.diagnostics("file.c:72:9: error: invalid", "GCC")[0]["line"], 72
        )

    def test_task_profile_reload_and_removal(self):
        task = dict(
            recipe="Python syntax",
            source="source.py",
            directory=".",
            arguments="[]",
            toolchain="python",
        )
        self.profile("Task", "compile", **task)
        self.switch("")
        self.switch(self.pid)
        self.assertEqual(
            self.call("home")["profiles"]["Task"]["compile"]["value"], task
        )
        self.assertEqual(self.call("run", **task)["exit_code"], 0)
        self.assertTrue((self.p / "__pycache__").exists())
        self.call("profile", kind="Task", name="compile", revision="1", action="Remove")
        self.assertNotIn("compile", self.call("home")["profiles"].get("Task", {}))

    def test_long_line_filter_preserves_credential_detection(self):
        from pascal import dev_state, documents

        for value in (
            "ssh://me:pass@host",
            "1+git://a::@repo",
            "HTTP://user:pass@localhost/a",
            "custom://::x@server",
        ):
            self.assertTrue(documents.SENSITIVE.search(value))
        self.assertIsNone(documents.SENSITIVE.search("x" * 196608))
        self.assertEqual(dev_state.redact("x" * 196608), "[redacted]")

    def test_build_output_limits_and_project_environment(self):
        (self.p / "source.py").write_text(
            "import os,sys\nprint(os.environ.get('PASCAL_DATA_DIR','clean'))\nprint('x'*240000,file=sys.stderr)\n"
        )
        data = self.call("run", recipe="Python run", source="source.py")
        self.assertEqual(data["stdout"], "clean")
        self.assertTrue(data["truncated"])
        self.assertLessEqual(len(data["stderr"]), dev_process.LIMIT)

    def test_local_only_and_inactive_worker_boundary(self):
        from pascal import agents, engine, machines

        ids = {k for k in engine.REGISTRY if k.startswith("dev.")}
        self.assertEqual(ids & agents.TOOLS, {"dev.context"})
        self.assertFalse(ids & set(machines.OPS))
        self.assertEqual(len(machines.OPS), 4)
        self.switch("")
        with self.assertRaises(PermissionError):
            self.call("home")
        self.assertTrue(self.call("tools")["rows"])
        with self.assertRaises(PermissionError):
            engine.execute("dev.tools", {}, "Workflow")

    def test_reviewed_github_transfer_fixture_no_token_in_argv(self):
        from pascal import host

        with (
            patch("pascal.dev_services.repo", return_value=self.p),
            patch("pascal.projects.token_for", return_value="fixture-only") as lookup,
            patch.object(host, "git", return_value="ok") as git,
        ):
            self.call("sync", action="Fetch", account="one", branch="main")
            self.assertEqual(
                lookup.call_args.args,
                ("@project:one", "https://github.com/example/sandbox.git"),
            )
            self.assertNotIn("fixture-only", str(git.call_args.args))
            self.assertEqual(git.call_args.kwargs["https"][1], "fixture-only")
            with self.assertRaises(ValueError):
                self.call("sync", action="Push", branch="--force")
