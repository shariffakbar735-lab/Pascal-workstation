import base64
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from pascal import assistant, automation, cli, host, permissions, store
from pascal.desktop import Desktop, serve
from pascal.engine import REGISTRY, execute


class TestWorkstation(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        old = os.environ.get("PASCAL_DATA_DIR")
        os.environ["PASCAL_DATA_DIR"] = str(self.folder / "data")
        if old is None:
            self.addCleanup(os.environ.pop, "PASCAL_DATA_DIR", None)
        else:
            self.addCleanup(os.environ.__setitem__, "PASCAL_DATA_DIR", old)
        self.app = Desktop()

    def reviewed(self, operation):
        with self.assertRaises(permissions.PendingApproval) as pending:
            operation(None)
        identifier = pending.exception.approval_id
        review = self.app.reviewer.inspect(identifier)
        self.assertEqual(review["status"], "pending")
        self.app.reviewer.decide(identifier, "approved", review["review_token"])
        return operation(identifier)

    def run_approved(self, tool, args):
        return self.reviewed(
            lambda identifier: execute(tool, args, approval_id=identifier)
        )

    def test_initial_tools_and_encodings(self):
        value = "PASCAL 🌏"
        for fmt in ["Base64", "URL", "HTML", "Hex", "Binary"]:
            with self.subTest(fmt=fmt):
                encoded = execute("encoding.convert", {"format": fmt, "text": value})
                self.assertEqual(
                    execute(
                        "encoding.convert",
                        {"format": fmt, "mode": "Decode", "text": encoded},
                    ),
                    value,
                )
        self.assertEqual(
            execute("hash.text", {"text": "abc"}), hashlib.sha256(b"abc").hexdigest()
        )
        self.assertEqual(
            execute("json.format", {"text": '{"b":1}', "mode": "Compact"}), '{"b":1}'
        )
        with self.assertRaises(ValueError):
            execute("json.format", {"text": "invalid"})
        self.assertEqual(
            execute("regex.test", {"pattern": r"\d+", "text": "a12b"})[0]["match"], "12"
        )
        self.assertEqual(
            execute("ip.calculate", {"address": "2001:db8::1/64"})["network"],
            "2001:db8::/64",
        )
        self.assertEqual(execute("python.syntax", {"text": "x = 1"})["statements"], 1)
        self.assertEqual(
            execute("text.transform", {"mode": "Uppercase", "text": "pascal"}), "PASCAL"
        )
        self.assertTrue(
            execute("headers.inspect", {"text": "X-Content-Type-Options: nosniff"})
        )
        self.assertEqual(
            execute("cookie.inspect", {"text": "id=test; Secure; HttpOnly"})[0][
                "secure"
            ],
            True,
        )
        self.assertEqual(
            execute("url.inspect", {"url": "https://example.org/a?q=1"})["host"],
            "example.org",
        )
        self.assertEqual(len(execute("random.generate", {"length": "8"})), 16)
        self.assertEqual(
            len(execute("hmac.sign", {"key": "secret", "text": "abc"})), 64
        )
        self.assertTrue(
            execute("password.inspect", {"password": "password"})["observations"]
        )
        token = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0In0.signature"
        self.assertEqual(
            execute("jwt.decode", {"text": token})["payload"]["sub"], "test"
        )

    def test_files_and_sql_permissions(self):
        src = self.folder / "hello.txt"
        src.write_bytes(b"hello")
        dst = self.folder / "copy.txt"
        args = {"path": str(src), "destination": str(dst)}
        with self.assertRaises(PermissionError):
            execute("files.copy", args)
        self.run_approved("files.copy", args)
        with self.assertRaises(FileExistsError):
            self.run_approved("files.copy", args)
        self.assertEqual(
            execute("files.inspect", {"path": str(dst)})["preview"], "hello"
        )
        self.assertTrue(execute("files.list", {"path": str(self.folder)}))
        self.assertEqual(
            execute("files.hash", {"path": str(src)}),
            hashlib.sha256(b"hello").hexdigest(),
        )
        path = str(self.folder / "table.db")
        for statement in [
            "CREATE TABLE t (label TEXT)",
            "INSERT INTO t VALUES ('sample')",
        ]:
            self.run_approved("sqlite.write", dict(path=path, statement=statement))
        out = execute("sqlite.query", dict(path=path, sql="SELECT * FROM t"))
        self.assertEqual(out["rows"], [["sample"]])
        with self.assertRaises(sqlite3.Error):
            execute("sqlite.query", dict(path=path, sql="DELETE FROM t"))
        self.assertEqual(
            execute("sqlite.query", dict(path=path, sql="SELECT count(*) FROM t"))[
                "rows"
            ],
            [[1]],
        )

    def test_git_on_disposable_repository(self):
        if not host.shutil.which("git"):
            self.skipTest("Git unavailable")
        repo = str(self.folder)

        def change(action, value=""):
            return self.run_approved(
                "git.change", dict(repo=repo, action=action, value=value)
            )

        change("Initialize")
        host.git(repo, ["config", "user.name", "PASCAL Test"])
        host.git(repo, ["config", "user.email", "test@localhost"])
        (self.folder / "file.txt").write_text("first\n")
        change("Stage", "file.txt")
        change("Commit", "Fixture")
        change("Create branch", "work")
        change("Switch branch", "work")
        self.assertIn("work", execute("git.status", {"repo": repo}))
        self.assertIn(
            "Fixture", execute("git.inspect", {"repo": repo, "view": "History"})
        )

    def test_history_excludes_payloads(self):
        execute("hash.text", {"text": "sensitive payload"})
        self.assertNotIn("sensitive payload", json.dumps(store.history()))
        self.app.dispatch("prefs", {"history": False})
        execute("hash.text", {"text": "more"})
        self.assertEqual(len(store.history()), 1)
        self.reviewed(
            lambda identifier: self.app.dispatch(
                "clear_history", {"approval_id": identifier}
            )
        )
        self.assertEqual(store.history(), [])

    def test_registry_cli_pipeline_and_workflow(self):
        text = "hello"
        expected = execute("hash.text", {"text": text})
        self.assertEqual(cli.invoke(["hash.text", "--text", text]), expected)
        self.assertEqual(
            self.app.dispatch("run", {"id": "hash.text", "args": {"text": text}}),
            expected,
        )
        steps = [
            {"tool": "encoding.convert", "args": {"text": "$input"}},
            {"tool": "hash.text", "args": {"text": "$previous"}},
        ]
        self.app.dispatch(
            "save", {"kind": "workflow", "name": "pipeline", "value": steps}
        )
        expected = hashlib.sha256(base64.b64encode(text.encode())).hexdigest()
        self.assertEqual(
            cli.invoke(["workflow", "run", "pipeline", "hello"])["output"], expected
        )
        self.assertEqual(
            cli.console_line("encoding.convert --text hello | hash.text"), expected
        )
        self.app.dispatch(
            "save",
            {"kind": "script", "name": "one", "value": 'hash.text {"text":"$input"}'},
        )
        self.assertEqual(
            execute("script.run", {"name": "one", "text": text})["output"],
            hashlib.sha256(text.encode()).hexdigest(),
        )
        self.assertTrue(cli.invoke(["tools", "describe", "hash.text"])["automated"])
        for id in REGISTRY:
            self.assertIn(REGISTRY[id].output, ("text", "array", "object"))
        with self.assertRaises(ValueError):
            automation.validate_steps(
                [{"tool": "api.send", "args": {"url": "http://localhost"}}]
            )

    def test_scheduler_claim_and_delete(self):
        store.save(
            "workflow", "daily", [{"tool": "hash.text", "args": {"text": "daily"}}]
        )
        automation.schedule("job", "daily", 60)
        with store.db() as c:
            c.execute("UPDATE schedules SET due=0")
        automation.run_due()
        automation.run_due()
        self.assertEqual(sum(r["tool"] == "hash.text" for r in store.history()), 1)
        store.remove("workflow", "daily")
        self.assertEqual(automation.schedules(), [])

    def test_plugin_capability_contract(self):
        plugin = {
            "id": "test.hash",
            "name": "Checksum",
            "author": "Test",
            "version": "1",
            "permissions": ["transform"],
            "steps": [{"tool": "hash.text", "args": {"text": "$input"}}],
        }
        self.app.dispatch(
            "save", {"kind": "plugin", "name": "test.hash", "value": plugin}
        )
        with self.assertRaises(ValueError):
            execute("extension.run", {"name": "test.hash"})
        self.app.dispatch(
            "save",
            {
                "kind": "plugin",
                "name": "test.hash",
                "value": {**plugin, "enabled": True},
            },
        )
        self.assertEqual(
            execute("extension.run", {"name": "test.hash", "text": "abc"})["output"],
            hashlib.sha256(b"abc").hexdigest(),
        )
        with self.assertRaises(PermissionError):
            automation.validate_plugin({**plugin, "steps": [{"tool": "system.info"}]})

    def test_docker_kubernetes_dependency_adapters(self):
        with patch.object(host, "command", return_value='{"ID":"123"}') as cmd:
            self.assertEqual(execute("docker.list", {})[0]["ID"], "123")
            self.assertEqual(cmd.call_args.args[0][:3], ["docker", "ps", "-a"])
            execute("docker.inspect", {"container": "fixture"})
            self.assertIn("inspect", cmd.call_args.args[0])
            self.run_approved("docker.control", {"container": "fixture"})
            self.assertEqual(cmd.call_args.args[0], ["docker", "start", "fixture"])
            execute("kube.contexts", {})
            execute("kube.resources", {"context": "local"})
            self.assertIn("--context=local", cmd.call_args.args[0])
        with (
            patch.object(host.shutil, "which", return_value=None),
            self.assertRaises(FileNotFoundError),
        ):
            execute("docker.list", {})

    def test_host_readers(self):
        self.assertIn("hostname", execute("system.info", {}))
        self.assertTrue(execute("system.processes", {}))
        self.assertTrue(execute("network.interfaces", {}))
        self.assertIn("path", execute("env.inspect", {}))
        self.assertEqual(len(execute("environment.detect", {})), 4)
        with patch.object(host, "command", return_value="mock route"):
            self.assertEqual(execute("network.routes", {}), "mock route")
        with patch.object(host.psutil, "net_connections", return_value=[]):
            self.assertEqual(execute("network.listeners", {}), [])

    def test_dependency_install_requires_consent(self):
        with self.assertRaises(PermissionError):
            execute("environment.install", {"binary": "docker"})
        if os.name == "nt":
            with (
                patch.object(host.shutil, "which", return_value="winget.exe"),
                patch.object(host.subprocess, "run") as run,
                patch.object(
                    host,
                    "dependencies",
                    return_value=[
                        {"binary": "docker", "status": "Ready", "version": "fixture"}
                    ],
                ),
            ):
                run.return_value.returncode = 0
                self.assertEqual(
                    self.run_approved("environment.install", {"binary": "docker"})[
                        "status"
                    ],
                    "Ready",
                )
                self.assertIn("Docker.DockerDesktop", run.call_args.args[0])

    def test_dns_tls_using_fixtures(self):
        from unittest.mock import MagicMock

        answer = MagicMock()
        answer.rrset.ttl = 100
        record = MagicMock()
        record.to_text.return_value = "127.0.0.1"
        answer.__iter__.return_value = iter([record])
        with patch("pascal.toolkit.dns.resolver.resolve", return_value=answer):
            self.assertEqual(
                execute("dns.lookup", {"host": "example.test"})["answers"],
                ["127.0.0.1"],
            )
        with (
            patch("pascal.toolkit.socket.create_connection"),
            patch("pascal.toolkit.ssl.create_default_context") as ctx,
        ):
            tls = ctx.return_value.wrap_socket.return_value.__enter__.return_value
            tls.version.return_value = "TLSv1.3"
            tls.cipher.return_value = ["test"]
            tls.getpeercert.return_value = {"serialNumber": "00"}
            self.assertEqual(
                execute("tls.inspect", {"host": "example.test"})["protocol"], "TLSv1.3"
            )

    def test_http_and_model_against_local_service(self):
        class Fixture(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(self.path.encode())

            def do_HEAD(self):
                self.send_response(204)
                self.end_headers()

            def do_POST(self):
                self.rfile.read(int(self.headers["Content-Length"]))
                self.send_response(200)
                self.end_headers()
                reply = json.dumps(
                    {"steps": [{"tool": "hash.text", "args": {"text": "abc"}}]}
                )
                self.wfile.write(
                    json.dumps({"choices": [{"message": {"content": reply}}]}).encode()
                )

        server = HTTPServer(("127.0.0.1", 0), Fixture)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        self.assertEqual(
            execute("api.send", {"url": url, "query": "x=a b"})["body"], "/?x=a+b"
        )
        self.assertEqual(
            execute(
                "localapi.health", {"port": str(server.server_port), "path": "/health"}
            )["status"],
            204,
        )
        with self.assertRaises(PermissionError):
            execute("api.send", {"url": url, "method": "DELETE"})
        assistant.configure("Local", "fixture", url, "")
        plan = self.app.dispatch("ai", {"message": "hash abc", "operator": True})
        with self.assertRaises(PermissionError):
            self.app.dispatch("ai_run", {"ticket": plan["ticket"]})
        out = self.reviewed(
            lambda identifier: self.app.dispatch(
                "ai_run", {"ticket": plan["ticket"], "approval_id": identifier}
            )
        )
        self.assertEqual(out["output"], hashlib.sha256(b"abc").hexdigest())
        with self.assertRaises(ValueError):
            self.app.dispatch("ai_run", {"ticket": plan["ticket"], "approved": True})
        self.app.dispatch("prefs", {"network": False})
        with self.assertRaises(PermissionError):
            execute("api.send", {"url": url})

    def test_ai_saved_workflow_and_recursion_boundary(self):
        store.save(
            "workflow", "digest", [{"tool": "hash.text", "args": {"text": "$input"}}]
        )
        plan = [{"tool": "workflow.run", "args": {"name": "digest", "text": "abc"}}]
        expected = hashlib.sha256(b"abc").hexdigest()
        self.assertEqual(
            automation.sequence(plan, source="AI")["output"]["output"], expected
        )
        with self.assertRaises(ValueError):
            automation.validate_steps(plan)

    def test_cloud_provider_payloads_with_fixtures(self):

        for kind, reply in [
            ("OpenAI", {"choices": [{"message": {"content": "ok"}}]}),
            ("Anthropic", {"content": [{"type": "text", "text": "ok"}]}),
            ("Gemini", {"candidates": [{"content": {"parts": [{"text": "ok"}]}}]}),
        ]:
            with (
                self.subTest(kind=kind),
                patch.object(assistant.keyring, "set_password") as save,
                patch.object(
                    assistant.keyring, "get_password", return_value="fixture-key"
                ),
                patch.object(assistant, "build_opener") as opener,
            ):
                assistant.configure(kind, "fixture-model", "", "fixture-key")
                save.assert_called_once()
                self.assertNotIn("fixture-key", json.dumps(store.items("ai")))
                opener.return_value.open.return_value.__enter__.return_value.read.return_value = json.dumps(
                    reply
                ).encode()
                self.assertEqual(assistant.respond("test message"), {"reply": "ok"})
                request = opener.return_value.open.call_args.args[0]
                self.assertIn(b"test message", request.data)
                self.assertNotIn("fixture-key", request.full_url)

    def test_session_isolation(self):
        server, _ = serve(self.app)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.addCleanup(self.app.close)
        url = f"http://127.0.0.1:{server.server_port}/api"
        body = json.dumps({"op": "history"}).encode()
        for headers in [
            {},
            {"X-Pascal-Session": self.app.token, "Origin": "https://outside.test"},
            {"Host": "outside.test", "X-Pascal-Session": self.app.token},
        ]:
            with self.assertRaises(HTTPError) as ctx:
                urlopen(Request(url, data=body, headers=headers))
            self.assertEqual(ctx.exception.code, 403)
        res = json.load(
            urlopen(
                Request(url, data=body, headers={"X-Pascal-Session": self.app.token})
            )
        )
        self.assertTrue(res["ok"])

    def test_shell_exit_codes(self):
        root = Path(__file__).resolve().parents[1]
        for args, expected in [(["--help"], 0), (["run", "unknown"], 1)]:
            r = subprocess.run(
                [sys.executable, "-m", "pascal", *args], cwd=root, capture_output=True
            )
            self.assertEqual(r.returncode, expected)


if __name__ == "__main__":
    unittest.main()
