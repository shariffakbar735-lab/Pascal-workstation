"""Existing local reports only. No remote services or project source inspection."""

import base64
import io
import json
import unittest
from unittest.mock import Mock, patch

import test_security
from pypdf import PdfReader

from pascal import engine, permissions, security_reports, store


class ReviewTests(unittest.TestCase):
    harness = test_security.SecurityTests
    setUp, manager, grant = harness.setUp, harness.manager, harness.grant
    register, switch = harness.register, harness.switch
    sec, approve, active = harness.sec, harness.approve, harness.active

    def sample(self):
        return self.sec(
            "auth",
            application="Confidential workspace marker",
            storage="Plaintext",
            mfa="Absent",
            session="Unprotected",
            rotation="No",
        )["report"]

    def select(self, r, fmt="JSON", level="All"):
        return dict(
            report=r["run"],
            revision=str(len(r["decisions"])),
            format=fmt,
            severity=level,
        )

    def finding(self, r):
        return dict(
            report=r["run"],
            finding=r["findings"][0]["id"],
            revision=str(r["findings"][0]["revision"]),
        )

    def test_review_and_remediation_are_independent(self):
        r = self.sample()
        old = self.finding(r)
        r = self.active("verify", **old, verification="Probable")
        self.assertEqual(r["findings"][0]["status"], "Open")
        with self.assertRaises(ValueError):
            self.sec("verify", **old, verification="Confirmed")
        r = self.active("status", **self.finding(r), status="Reassessment required")
        self.assertEqual(r["findings"][0]["verification"], "Probable")
        self.assertEqual(len(r["decisions"]), 2)
        self.assertTrue(all(row["approval"] for row in r["decisions"]))
        store.initialize()
        self.assertEqual(self.sec("report", report=r["run"]), r)

    def test_false_positive_not_marked_fixed(self):
        r = self.sample()
        r = self.active("verify", **self.finding(r), verification="False Positive")
        with self.assertRaises(ValueError):
            self.sec("status", **self.finding(r), status="Fixed")
        r = self.active("verify", **self.finding(r), verification="Needs Manual Review")
        self.assertEqual(r["findings"][0]["revision"], 2)

    def test_history_total_and_machine(self):
        self.sample()
        self.sample()
        self.assertEqual(self.sec("history")["total"], 2)
        with patch("pascal.security.socket.gethostname", return_value="elsewhere"):
            self.assertEqual(self.sec("history")["total"], 0)

    def test_approval_replay_and_filter_binding(self):
        request = self.approve("brief", **self.select(self.sample()))
        with self.assertRaises((ValueError, PermissionError)):
            self.app.dispatch(
                "run", {**request, "args": {**request["args"], "severity": "Low"}}
            )
        second = self.approve("brief", **self.select(self.sample()))
        self.app.dispatch("run", second)
        with self.assertRaises((ValueError, PermissionError)):
            self.app.dispatch("run", second)

    def test_stale_snapshot_denied(self):
        r = self.sample()
        request = self.approve("brief", **self.select(r))
        self.active("verify", **self.finding(r), verification="Confirmed")
        with self.assertRaises((ValueError, PermissionError)):
            self.app.dispatch("run", request)

    def test_redacted_json_with_filtered_decisions(self):
        r = self.sample()
        r = self.active("verify", **self.finding(r), verification="Confirmed")
        blob = self.active("brief", **self.select(r, "JSON", "High"))
        raw = base64.b64decode(blob["base64"])
        data = json.loads(raw)
        self.assertNotIn(b"Confidential workspace marker", raw)
        self.assertNotIn(b"Plaintext", raw)
        self.assertNotIn("machine", data)
        self.assertEqual(data["included"], 1)
        self.assertEqual(data["severity_counts"]["High"], 1)
        self.assertEqual(len(data["decisions"]), 1)
        self.assertEqual(data["findings"][0]["verification"], "Confirmed")
        self.assertEqual(len(data["findings"][0]["evidence_sha256"]), 64)

    def test_pdf_real_parser(self):
        r = self.sample()
        result = self.active("brief", **self.select(r, "PDF"))
        pdf = PdfReader(io.BytesIO(base64.b64decode(result["base64"])))
        self.assertGreaterEqual(len(pdf.pages), 2)
        text = " ".join(page.extract_text() for page in pdf.pages)
        self.assertIn("Executive summary", text)
        self.assertIn("The operator supplied these settings", text)
        self.assertIn("Awaiting manual review", text)
        self.assertIn("Recorded decisions in this selection", text)
        self.assertIn("No sandbox", text)
        self.assertNotIn(r["target"], text)
        for i in r["findings"]:
            self.assertIn(i["id"], text)

    def test_empty_filter_and_deduplicated_references(self):
        r = self.sample()
        data = security_reports.snapshot(r, "Critical")
        self.assertEqual(data["included"], 0)
        self.assertGreater(data["observations"], 0)
        self.assertIn("does not establish security", data["limitations"][0])
        r = self.sec("assess", package="requests", version="2.31.0")["report"]
        i = r["findings"][0]
        i["advisories"] += i["advisories"] + ["private marker"]
        brief = security_reports.snapshot(r, "All")["findings"][0]
        self.assertEqual(brief["advisories"].count("CVE-2024-35195"), 1)
        self.assertNotIn("private marker", str(brief))

    def test_project_and_operator_boundary(self):
        a, b = self.register(), self.register("Beta")
        self.switch(a)
        r = self.sample()
        self.switch(b)
        self.assertEqual(self.sec("history")["total"], 0)
        for key, params in [
            ("brief", self.select(r)),
            ("verify", dict(**self.finding(r), verification="Probable")),
        ]:
            with self.assertRaises(PermissionError):
                self.sec(key, **params)
        self.switch("")
        with self.assertRaises(PermissionError):
            self.sec("brief", **self.select(r))

    def test_denies_delegation_and_invalid_request(self):
        r = self.sample()
        with self.assertRaises((ValueError, PermissionError)):
            engine.execute("security.brief", self.select(r), "Workflow")
        for change in (
            {"format": "html"},
            {"report": "../any"},
            {"severity": "all"},
            {"revision": "-2"},
        ):
            with self.assertRaises((ValueError, PermissionError)):
                self.sec("brief", **{**self.select(r), **change})

    def test_native_save_approval_and_create_only(self):
        target = self.root / "review.pdf"
        self.app.window = Mock()
        self.app.window.create_file_dialog.return_value = str(target)
        req = {"name": "review.pdf", "brief": self.select(self.sample(), "PDF")}
        with self.assertRaises(permissions.PendingApproval) as event:
            self.app.dispatch("export", req)
        self.assertFalse(target.exists())
        aid = event.exception.approval_id
        view = self.app.dispatch("approval_inspect", {"approval_id": aid})
        self.assertEqual(view["tool_id"], "files.brief")
        self.app.dispatch(
            "approval_decide",
            dict(
                approval_id=aid, decision="approved", review_token=view["review_token"]
            ),
        )
        self.assertTrue(
            self.app.dispatch("export", dict(**req, approval_id=aid))["saved"]
        )
        original = target.read_bytes()
        self.assertTrue(original.startswith(b"%PDF"))
        with self.assertRaises((ValueError, PermissionError)):
            self.app.dispatch("export", req)
        self.assertEqual(target.read_bytes(), original)

    def test_cancelled_dialog_and_invalid_native_input(self):
        self.app.window = Mock()
        self.app.window.create_file_dialog.return_value = None
        req = {"name": "review.json", "brief": self.select(self.sample())}
        self.assertFalse(self.app.dispatch("export", req)["saved"])
        req["brief"]["destination"] = "extra"
        with self.assertRaises(ValueError):
            self.app.dispatch("export", req)

    def test_history_off_is_transient(self):
        self.app.dispatch("prefs", {"history": False})
        r = self.sample()
        self.assertFalse(r["saved"])
        with self.assertRaises(PermissionError):
            self.sec("brief", **self.select(r))
