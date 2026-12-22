"""Phase 8 contracts, disposable profiles, reviewed loopback and deterministic evidence."""

import base64
import hashlib
import hmac
import io
import json
import sqlite3
import struct
import time
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import legacy_schema
import test_laboratory
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ed25519, padding, rsa

from pascal import (
    agents,
    cli,
    engine,
    knowledge,
    lifecycle,
    machines,
    permissions,
    security,
    store,
)
from pascal import security_checks as checks
from pascal import security_dependencies as deps
from pascal import security_files as files


def pem(key):
    return key.public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode()


class SecurityTests(unittest.TestCase):
    base = test_laboratory.LabTests
    setUp = base.setUp
    endpoint = base.endpoint
    manager, op, grant, step = base.manager, base.op, base.grant, base.step
    switch, register, begin, wait, review = (
        base.switch,
        base.register,
        base.begin,
        base.wait,
        base.review,
    )
    diagnostic = base.diagnostic

    def sec(self, operation, **args):
        return self.app.dispatch("run", dict(id="security." + operation, args=args))

    def approve(self, key, **args):
        data = dict(id="security." + key, args=args)
        with self.assertRaises(permissions.PendingApproval) as event:
            self.app.dispatch("run", data)
        aid = event.exception.approval_id
        view = self.app.dispatch("approval_inspect", dict(approval_id=aid))
        self.app.dispatch(
            "approval_decide",
            dict(
                approval_id=aid, decision="approved", review_token=view["review_token"]
            ),
        )
        return {**data, "approval_id": aid}

    def active(self, key, **args):
        return self.app.dispatch("run", self.approve(key, **args))

    def test_offline_cve_provenance_and_severity(self):
        r = self.sec("assess", package="requests", version="2.31.0", latest="2.32.3")[
            "report"
        ]
        self.assertEqual([x["severity"] for x in r["findings"]], ["Medium", "Low"])
        item = r["findings"][0]
        self.assertEqual(item["evidence"]["cvss_v3_1"], 5.6)
        self.assertIn("CVE-2024-35195", item["advisories"])
        self.assertEqual(item["confidence"], "Moderate")
        self.assertEqual(item["assessment"], r["run"])
        self.assertIsNone(r["interpretation"])
        self.assertEqual(self.sec("report", report=r["run"]), r)
        r = cli.invoke(
            ["security.assess", "--package", "requests", "--version", "2.32.0"]
        )["report"]
        self.assertEqual(r["findings"][0]["severity"], "Informational")
        with self.assertRaises(ValueError):
            self.sec("assess", package="https://invalid/", version="1")

    def test_osv_minimum_disclosure_fixture(self):
        fixture = dict(
            vulns=[
                dict(
                    id="GHSA-aaaa-bbbb-cccc",
                    aliases=["CVE-2021-23337"],
                    database_specific={"severity": "HIGH"},
                    severity=[{"score": "CVSS:3.1/AV:N"}],
                ),
                {"id": "OLD", "withdrawn": "date"},
            ],
            next_page_token="private",
        )
        with patch.object(deps, "query", return_value=fixture) as request:
            p = self.approve(
                "osv", ecosystem="npm", package="lodash", version="4.17.20"
            )
            request.assert_not_called()
            report = self.app.dispatch("run", p)["report"]
            request.assert_called_once_with(
                dict(package=dict(name="lodash", ecosystem="npm"), version="4.17.20")
            )
            self.assertTrue(report["evidence"]["partial"])
            self.assertNotIn("private", str(report))
            self.assertEqual(report["findings"][0]["severity"], "High")

    def test_scoped_web_head_and_approval_replay(self):
        url = self.endpoint()
        data = self.approve("web", url=url + "/fixture")
        self.assertFalse(self.server.seen)
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", {**data, "args": {"url": url + "/other"}})
        result = self.app.dispatch("run", data)
        self.assertEqual(self.server.seen, [("HEAD", "/fixture")])
        self.assertFalse(result["report"]["evidence"]["cookies"][0]["secure"])
        for marker in ("secret-header", "secret-cookie", "response-private"):
            self.assertNotIn(marker, str(result) + str(store.history()))
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", data)
        for value in (
            url + "?token=secret",
            "http://user@localhost",
            "file:///tmp",
            url + "/%2e",
        ):
            with self.assertRaises(ValueError):
                self.sec("web", url=value)

    def test_web_tls_redirect_cors_fixture(self):
        def respond(*args, inspect_head):
            return inspect_head(
                302,
                [
                    ("Location", "http://other.invalid/"),
                    ("Access-Control-Allow-Origin", "*"),
                    ("Set-Cookie", "session=private; Secure; HttpOnly; SameSite=Lax"),
                    ("Strict-Transport-Security", "max-age=0"),
                ],
                {"verified": True, "protocol": "TLSv1.3"},
            )

        with patch.object(checks.netprobe, "request", side_effect=respond) as call:
            r = self.active("web", url="https://fixture.invalid")["report"]
            self.assertFalse(r["evidence"]["redirect"]["followed"])
            self.assertEqual(call.call_count, 1)
            self.assertTrue(
                {"cors", "downgrade", "strict-transport-security"}
                <= {x["rule"] for x in r["findings"]}
            )
            self.assertNotIn("session=", str(r))

    def test_network_evidence_only_and_machine_boundary(self):
        rows = [dict(local="0.0.0.0", port=4321, state="LISTEN", protocol="TCP")]
        with patch("pascal.netobserve.psutil.net_connections", return_value=[]):
            rid = self.diagnostic("sockets")["report"]["run"]
        with store.db() as c:
            source = security.lab.read(c, rid)
            source["measurements"]["rows"] = rows
            c.execute(
                "UPDATE network_reports SET sealed=? WHERE run=?",
                (agents.seal(c, rid + "/network/", source), rid),
            )
        with patch("socket.create_connection", side_effect=AssertionError):
            r = self.active("network", reports=rid)["report"]
        self.assertEqual(r["findings"][0]["rule"], "bind")
        self.assertEqual(r["evidence"]["sources"][0]["source"], rid)
        with patch("socket.gethostname", return_value="other"):
            with self.assertRaises(PermissionError):
                self.sec("network", reports=rid)
            self.assertFalse(self.sec("history")["rows"])
            with self.assertRaises(PermissionError):
                self.sec("report", report=r["run"])

    def test_static_batch_hashes_signatures_no_execution(self):
        path = self.root / "samples"
        path.mkdir()
        data = b"\x7fELF\x02\x01" + bytes(80) + b"https://private-fixture"
        (path / "doc.txt").write_bytes(data)
        (path / "image.bin").write_bytes(b"MZ")
        digest = hashlib.sha256(data).hexdigest()
        with patch("subprocess.Popen", side_effect=AssertionError):
            r = self.active("files", path=str(path), indicators=digest)["report"]
        item = r["evidence"]["manifest"][0]
        self.assertEqual(item["format"], "ELF")
        self.assertEqual(item["sha512"], hashlib.sha512(data).hexdigest())
        self.assertEqual(item["recognized_strings"], ["https"])
        self.assertNotIn("private-fixture", str(r))
        self.assertEqual(
            {x["rule"] for x in r["findings"]}, {"type", "header", "intel"}
        )
        self.assertEqual((path / "doc.txt").read_bytes(), data)

    def test_pe_import_directory_bounds(self):
        b = bytearray(768)
        b[:2] = b"MZ"
        struct.pack_into("<I", b, 60, 64)
        b[64:68] = b"PE\0\0"
        for i, val in ((70, 1), (84, 224), (88, 267)):
            struct.pack_into("<H", b, i, val)
        for i, val in ((192, 4096), (324, 4096), (328, 200), (332, 400), (412, 4160)):
            struct.pack_into("<I", b, i, val)
        b[464:477] = b"KERNEL32.dll\0"
        self.assertEqual(
            files.executable(bytes(b))["import_libraries"], ["KERNEL32.dll"]
        )
        self.assertTrue(files.executable(bytes(b[:100]))["incomplete"])

    def test_approved_selection_replacement_and_limits(self):
        p = self.root / "sample"
        p.write_bytes(b"first")
        data = self.approve("files", path=str(p))
        p.write_bytes(b"second")
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", data)
        with self.assertRaises(PermissionError):
            self.sec("files", path=str(store.data_dir() / "workstation.sqlite3"))
        with self.assertRaises(PermissionError):
            self.sec("files", path=r"\\server\volume\file")
        with patch.object(files, "FILE_LIMIT", 1), self.assertRaises(ValueError):
            self.sec("files", path=str(p))

    def test_forensics_timeline_integrity_and_compare(self):
        p = self.root / "example.log"
        text = b"2024-02-03T01:02:03 failed password=very-private\n2024-01-03 04:05:06 login"
        p.write_bytes(text)
        r = self.active("forensics", path=str(p), expected="0" * 64)["report"]
        self.assertEqual(r["findings"][0]["rule"], "integrity")
        self.assertNotIn("very-private", str(r))
        self.assertEqual(r["evidence"]["manifest"][0]["events"][0]["category"], "login")
        self.assertEqual(p.read_bytes(), text)
        p.write_bytes(b"new snapshot")
        n = self.active("forensics", path=str(p))["report"]
        diff = self.sec("compare", before=r["run"], after=n["run"])
        self.assertEqual(
            diff["differences"][0]["before"], hashlib.sha256(text).hexdigest()
        )
        self.assertFalse(diff["changes_applied"])
        with self.assertRaises(ValueError):
            self.sec("compare", before=n["run"], after=r["run"])

    def test_jwt_local_signature_claims_and_redaction(self):
        private = ed25519.Ed25519PrivateKey.generate()

        def encode(b):
            return base64.urlsafe_b64encode(b).rstrip(b"=")

        signed = (
            encode(b'{"alg":"EdDSA"}')
            + b"."
            + encode(b'{"iss":"fixture-private","aud":"internal","exp":1,"iat":2}')
        )
        token = (signed + b"." + encode(private.sign(signed))).decode()
        result = self.sec(
            "jwt", token=token, mode="EdDSA", public_key=pem(private.public_key())
        )
        self.assertTrue(result["report"]["evidence"]["signature_verified"])
        self.assertEqual(result["live"]["claims"]["iss"], "fixture-private")
        self.assertEqual(
            {x["rule"] for x in result["report"]["findings"]}, {"expired", "times"}
        )
        data = self.sec("report", report=result["report"]["run"])
        self.assertNotIn("fixture-private", str(data) + str(store.history()))
        self.assertNotIn(token, str(lifecycle.runs()) + str(data))
        self.assertFalse(
            self.sec("jwt", token=token, mode="RS256")["report"]["evidence"][
                "signature_verified"
            ]
        )
        with self.assertRaises(ValueError):
            cli.invoke(["security.jwt", "--token", token])
        with patch("sys.stdin", io.StringIO(token + "\n")):
            self.assertIn(
                "fixture-private",
                str(cli.invoke(["security.jwt", "--stdin", "token"])["live"]),
            )
        with self.assertRaises(ValueError):
            self.sec("jwt", token="bad.invalid.parts")

    def test_auth_posture(self):
        r = self.sec(
            "auth",
            application="Payroll",
            storage="Plaintext",
            mfa="Absent",
            session="Unprotected",
            rotation="No",
        )["report"]
        self.assertEqual(len(r["findings"]), 4)
        self.assertIn("Argon2id", r["findings"][0]["remediation"])
        self.assertEqual(r["findings"][0]["confidence"], "Moderate")

    def test_crypto_mac_checksum_random_encoding(self):
        args = dict(key="private-test-value", text="sample")
        expected = hmac.digest(args["key"].encode(), b"sample", "sha256").hex()
        result = self.sec("crypto", action="HMAC generate", **args)
        self.assertEqual(result["live"]["HMAC-SHA256"], expected)
        self.assertNotIn(expected, str(result["report"]))
        self.assertNotIn(args["key"], str(result) + str(store.history()))
        self.assertTrue(
            self.sec("crypto", action="HMAC verify", expected=expected, **args)[
                "report"
            ]["evidence"]["matches"]
        )
        self.assertEqual(
            self.sec("crypto", text="abc")["live"]["hex"],
            hashlib.sha256(b"abc").hexdigest(),
        )
        self.assertEqual(
            len(self.sec("crypto", action="Secure random")["live"]["hex"]), 64
        )
        self.assertEqual(
            self.sec("crypto", action="Base64 decode", text="YWJj")["live"]["UTF-8"],
            "abc",
        )
        self.assertEqual(
            self.sec("crypto", action="Review algorithm", algorithm="MD5")["report"][
                "findings"
            ][0]["rule"],
            "legacy",
        )
        with self.assertRaises(ValueError):
            self.sec(
                "crypto",
                action="Inspect public key",
                public_key="-----BEGIN PRIVATE KEY-----",
            )

    def test_public_key_certificate_and_signature(self):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        name = x509.Name(
            [x509.NameAttribute(x509.NameOID.COMMON_NAME, "fixture.invalid")]
        )
        now = datetime.now(timezone.utc)
        cert = (
            x509.CertificateBuilder()
            .subject_name(name)
            .issuer_name(name)
            .public_key(key.public_key())
            .serial_number(111)
            .not_valid_before(now - timedelta(days=3))
            .not_valid_after(now - timedelta(days=1))
            .sign(key, hashes.SHA256())
        )
        result = self.sec(
            "crypto",
            action="Inspect certificate",
            public_key=cert.public_bytes(serialization.Encoding.PEM).decode(),
        )
        self.assertEqual(result["report"]["findings"][0]["rule"], "validity")
        signature = base64.b64encode(
            key.sign(b"abc", padding.PKCS1v15(), hashes.SHA256())
        ).decode()
        for message, ok in (("abc", True), ("abcd", False)):
            r = self.sec(
                "crypto",
                action="Verify RS256",
                text=message,
                public_key=pem(key.public_key()),
                expected=signature,
            )
            self.assertEqual(r["report"]["evidence"]["verified"], ok)

    def test_audit_fixture_hardening_verification(self):
        with patch.object(
            checks,
            "windows",
            side_effect=[
                dict(
                    firewall=[dict(profile="Private", enabled="False")],
                    uac=0,
                    no_requirement_count=1,
                    public_write=1,
                ),
                dict(firewall=[dict(profile="Private", enabled="True")], uac=1),
            ],
        ):
            a = self.active("audit")["report"]
            b = self.active("audit")["report"]
        result = self.sec("compare", before=a["run"], after=b["run"])
        self.assertIn("firewall", result["no_longer_observed"])
        self.assertFalse(result["changes_applied"])
        self.assertIn("unavailable", a["evidence"])
        self.assertEqual(
            self.sec("report", report=a["run"])["findings"][0]["status"], "Open"
        )

    def test_dependency_lock_inventory_and_relationships(self):
        pid = self.register(github="org/example")
        self.switch(pid)
        p = self.root / "Alpha"
        (p / "requirements.txt").write_text(
            "requests==2.31.0\nprivate @ https://example.invalid/?token=secret"
        )
        lock = p / "package-lock.json"
        lock.write_text(
            json.dumps(
                {
                    "packages": {
                        "node_modules/lodash": {
                            "version": "4.17.20",
                            "license": "MIT",
                            "dependencies": {"foo": "^1.0.0"},
                        }
                    }
                }
            )
        )
        r = self.active("dependencies", path=".", baseline="PyPI requests 2.32.3")[
            "report"
        ]
        self.assertIn("outdated", {i["rule"] for i in r["findings"]})
        self.assertEqual(r["project"], pid)
        self.assertEqual(r["evidence"]["project_metadata"]["github"], "org/example")
        self.assertNotIn("secret", str(r))
        self.assertEqual(r["findings"][0]["severity"], "High")
        self.assertIn("MIT", str(r["evidence"]))
        self.assertTrue(
            any(i["parent"] == "lodash" for i in r["evidence"]["dependencies"])
        )
        lock.write_text("{}")
        b = self.active("dependencies", path=".")["report"]
        self.assertIn(
            "lodash", str(self.sec("compare", before=r["run"], after=b["run"]))
        )
        with self.assertRaises(PermissionError):
            self.sec("dependencies", path=str(self.root))
        with self.assertRaises(PermissionError):
            self.sec("audit")

    def test_manifest_formats_and_malformed_input(self):
        for filename, text in [
            ("pyproject.toml", '[project]\ndependencies=["hello>=1"]'),
            ("poetry.lock", '[[package]]\nname="hello"\nversion="1"'),
            ("Pipfile.lock", '{"default":{"hello":{"version":"==1"}}}'),
            ("package.json", '{"dependencies":{"hello":"^1"}}'),
            ("Cargo.toml", '[dependencies]\nhello="1"'),
            ("Cargo.lock", '[[package]]\nname="hello"\nversion="1"'),
            (
                "pom.xml",
                "<project><dependency><groupId>org</groupId><artifactId>hello</artifactId><version>1</version></dependency></project>",
            ),
            ("vcpkg.json", '{"dependencies":["hello"]}'),
            ("conanfile.txt", "[requires]\nhello/1"),
        ]:
            with self.subTest(filename=filename):
                self.assertIn("hello", deps.parse(filename, text)[0]["name"])
        with self.assertRaises(ValueError):
            deps.parse("pom.xml", "<!DOCTYPE test><project/>")
        with self.assertRaises(ValueError):
            deps.parse("package.json", "{")

    def test_decision_compare_and_swap_and_replay(self):
        r = self.sec("auth", application="app", session="Unprotected")["report"]
        args = dict(
            report=r["run"],
            finding=r["findings"][0]["id"],
            revision="0",
            status="In progress",
        )
        p, q = self.approve("status", **args), self.approve("status", **args)
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", {**p, "args": {**args, "status": "Resolved"}})
        new = self.app.dispatch("run", p)
        self.assertEqual(new["findings"][0]["revision"], 1)
        self.assertEqual(new["decisions"][0]["approval"], p["approval_id"])
        for request in (p, q):
            with self.assertRaises((PermissionError, ValueError)):
                self.app.dispatch("run", request)
        self.assertEqual(len(self.sec("report", report=r["run"])["decisions"]), 1)

    def test_machine_project_isolation_knowledge_and_history(self):
        r = self.sec("assess", package="requests", version="2.31.0")["report"]
        cid = knowledge.manage("collection", {"name": "Findings"})
        self.assertFalse(knowledge.manage("home", {})["sources"])
        snapshot = self.active("publish", report=r["run"], collection=cid)
        with patch("socket.gethostname", return_value="unrelated"):
            self.assertFalse(knowledge.manage("home", {})["sources"])
            self.assertFalse(
                cli.invoke(["knowledge.search", "--text", "requests"])["count"]
            )
            with self.assertRaises(PermissionError):
                knowledge.manage("inspect", {"id": snapshot["source"]})
        self.assertTrue(cli.invoke(["knowledge.search", "--text", "requests"])["count"])
        pid = self.register()
        knowledge.manage(
            "collection", dict(id=cid, revision=1, name="Findings", projects=[pid])
        )
        with self.assertRaises(PermissionError):
            self.sec("files", path=str(self.root / "Alpha" / "source.py"))
        self.switch(pid)
        self.assertFalse(self.sec("history")["rows"])
        self.assertFalse(
            cli.invoke(["--project", pid, "knowledge.search", "--text", "requests"])[
                "count"
            ]
        )
        with self.assertRaises(PermissionError):
            self.sec("report", report=r["run"])
        self.switch("")
        store.update_profile({"history": False})
        self.assertFalse(self.sec("crypto", text="test")["report"]["saved"])
        self.assertEqual(len(self.sec("history")["rows"]), 1)

    def test_agent_grant_and_action_scope(self):
        a = self.manager(
            "create", config=dict(agents.template(), tools=["security.assess"])
        )
        args = dict(package="requests", version="2.30.0")
        with self.assertRaises(PermissionError):
            self.begin(self.step("security.assess", args, a))
        a = self.grant(a, "security.assess")
        oid = self.begin(self.step("security.assess", args, a))
        self.review(oid, "security.assess")
        self.assertEqual(self.wait(oid)["state"], "completed")
        r = self.sec("report", report=self.sec("history")["rows"][0]["run"])
        self.assertEqual(r["agent"], a["id"])
        for op in (
            "security.status",
            "security.jwt",
            "security.web",
            "security.osv",
            "security.audit",
            "security.publish",
        ):
            self.assertNotIn(op, agents.TOOLS)
        self.assertFalse(set(machines.OPS) & agents.SECURITY)
        with self.assertRaises(PermissionError):
            engine.execute("security.assess", args, "Workflow")

    def test_cancel_deadline_and_concurrent_history(self):
        def delay(*args, **kwargs):
            for i in range(300):
                lifecycle.checkpoint()
                time.sleep(0.02)

        with patch.object(security, "perform", side_effect=delay):
            rid = self.app.dispatch(
                "submit_run", dict(id="security.crypto", args={"text": "x"})
            )
            test_laboratory.wait_until(
                lambda: lifecycle.runs(rid)["state"] == "running"
            )
            self.assertFalse(self.sec("history")["rows"])
            self.app.dispatch("run_cancel", {"run_id": rid})
            test_laboratory.wait_until(
                lambda: lifecycle.runs(rid)["state"] == "cancelled"
            )
            with self.assertRaises(lifecycle.DeadlineExceeded):
                engine.execute_request(
                    engine.ExecutionRequest(
                        "security.crypto", {"text": "x"}, timeout=0.3
                    )
                )
        self.assertFalse(self.sec("history")["rows"])

    def test_web_per_process_limit_and_network_policy(self):
        url = self.endpoint()
        with checks.WEB_SLOT:
            with self.assertRaises(ValueError):
                self.active("web", url=url)
        store.update_profile({"network": False})
        with self.assertRaises(PermissionError):
            self.sec("web", url=url)
        self.assertFalse(self.server.seen)

    def test_filters_and_missing_evidence_cannot_establish_resolution(self):
        with patch("pascal.netobserve.psutil.net_connections", return_value=[]):
            a = self.diagnostic("sockets", protocol="TCP")["report"]["run"]
            b = self.diagnostic("sockets", protocol="UDP")["report"]["run"]
        first = self.active("network", reports=a)["report"]
        second = self.active("network", reports=b)["report"]
        with self.assertRaises(ValueError):
            self.sec("compare", before=first["run"], after=second["run"])
        with patch.object(checks, "windows", return_value={}):
            result = self.active("audit")["report"]
        self.assertIn("firewall", result["evidence"]["unavailable"])
        self.assertEqual(result["findings"][0]["severity"], "Informational")

    def test_history_clear_scoped_with_preserved_publication_and_removal(self):
        r = self.sec("assess", package="requests", version="2.30")["report"]
        cid = knowledge.manage("collection", dict(name="Snapshot"))
        sid = self.active("publish", report=r["run"], collection=cid)["source"]
        with self.assertRaises(permissions.PendingApproval) as error:
            self.app.dispatch("clear_history", {})
        aid = error.exception.approval_id
        view = self.app.reviewer.inspect(aid)
        self.app.reviewer.decide(aid, "approved", view["review_token"])
        self.app.dispatch("clear_history", dict(approval_id=aid))
        self.assertFalse(self.sec("history")["rows"])
        self.assertTrue(cli.invoke(["knowledge.search", "--text", "requests"])["count"])
        knowledge.manage("remove", dict(id=sid, revision=1))
        self.assertFalse(
            cli.invoke(["knowledge.search", "--text", "requests"])["count"]
        )
        self.assertTrue(self.app.reviewer.history())

    def test_manifest_indeterminate_and_baseline_validation(self):
        self.assertFalse(
            deps.parse("package.json", '{"dependencies":{"lodash":"^4.17.10"}}')[0][
                "version"
            ]
        )
        self.assertFalse(
            deps.parse("Cargo.toml", '[dependencies]\nexample="1.0.0"')[0]["version"]
        )
        for baseline in (
            "PyPI requests one",
            "invalid",
            "PyPI requests 1\nPyPI requests 2",
        ):
            with self.assertRaises(ValueError):
                deps.baselines(baseline)

    def test_report_integrity_and_ordering(self):
        r = self.sec("assess", package="requests", version="2.1")["report"]
        s = self.sec("assess", package="requests", version="2.2")["report"]
        with store.db() as c:
            c.execute(
                "UPDATE security_assessments SET sealed=(SELECT sealed FROM security_assessments WHERE run=?) WHERE run=?",
                (s["run"], r["run"]),
            )
        from cryptography.exceptions import InvalidTag

        with self.assertRaises((InvalidTag, PermissionError, ValueError)):
            self.sec("report", report=r["run"])

    def test_migration_8_rollback_preserves_network_and_worker(self):
        rid = self.diagnostic("subnet")["report"]["run"]
        with store.db() as c:
            legacy_schema.drop_security(c)
            c.execute("PRAGMA user_version=8")
            c.execute("INSERT INTO rm_worker VALUES('marker','fixture')")
            c.execute("CREATE TABLE security_scope(x)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 8)
            self.assertFalse(
                c.execute(
                    "SELECT name FROM sqlite_master WHERE name='security_assessments'"
                ).fetchone()
            )
            c.execute("DROP TABLE security_scope")
        store.initialize()
        store.initialize()
        self.assertEqual(self.diagnostic("report", report=rid)["run"], rid)
        with store.db() as c:
            self.assertEqual(c.execute("pragma user_version").fetchone()[0], 12)
            self.assertEqual(
                c.execute("SELECT v FROM rm_worker WHERE k='marker'").fetchone()[0],
                "fixture",
            )
            self.assertFalse(c.execute("pragma foreign_key_check").fetchall())
            self.assertEqual(c.execute("pragma integrity_check").fetchone()[0], "ok")
