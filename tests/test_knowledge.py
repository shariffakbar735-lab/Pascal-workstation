"""Phase 5 integration contracts with disposable databases and deterministic providers."""

import io
import json
import sqlite3
import threading
import time
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import test_agents
from legacy_schema import drop_knowledge
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from pascal import (
    agents,
    assistant,
    cli,
    documents,
    engine,
    knowledge,
    knowledge_schema,
    lifecycle,
    permissions,
    store,
)
from pascal.desktop import Desktop


def pdf():
    out = io.BytesIO()
    writer = PdfWriter()
    for text in ("Overview", "Appendices"):
        page = writer.add_blank_page(width=400, height=300)
        name = NameObject
        font = DictionaryObject(
            {
                name("/Type"): name("/Font"),
                name("/Subtype"): name("/Type1"),
                name("/BaseFont"): name("/Helvetica"),
            }
        )
        page[name("/Resources")] = DictionaryObject(
            {name("/Font"): DictionaryObject({name("/F1"): font})}
        )
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 12 Tf 20 40 Td ({text}) Tj ET".encode())
        page[name("/Contents")] = writer._add_object(stream)
    writer.write(out)
    return out.getvalue()


class KnowledgeTests(unittest.TestCase):
    # Reuse actual Phase 4 coordinator and approval test adapters.
    harness = test_agents.AgentTests
    manager, op, grant, step = harness.manager, harness.op, harness.grant, harness.step
    begin, wait, review = harness.begin, harness.wait, harness.review
    model_agent, register, switch = (
        harness.model_agent,
        harness.register,
        harness.switch,
    )

    def setUp(self):
        self.harness.setUp(self)
        self.base = self.root / "guide"
        self.base.mkdir()
        self.kid = self.kb("collection", name="Reference")
        self.file = self.base / "notes.md"
        self.file.write_text(
            "# Architecture\nCobalt migration procedure\n\nRebuild from a copy."
        )

    def kb(self, action, **data):
        return self.app.dispatch("knowledge", dict(action=action, **data))

    def call(self, tool, approval=None, **args):
        return self.app.dispatch(
            "run", dict(id="knowledge." + tool, args=args, approval_id=approval)
        )

    def approved(self, tool, **args):
        with self.assertRaises(permissions.PendingApproval) as pending:
            self.call(tool, **args)
        aid = pending.exception.approval_id
        view = self.app.dispatch("approval_inspect", dict(approval_id=aid))
        self.app.dispatch(
            "approval_decide",
            dict(
                approval_id=aid, decision="approved", review_token=view["review_token"]
            ),
        )
        return self.call(tool, aid, **args)

    def source(self, kind="Directory", path=None, kid=None, **kw):
        return self.kb(
            "register",
            collection=kid or self.kid,
            kind=kind,
            location=str(path or self.base),
            **kw,
        )

    def index(self, **kw):
        sid = self.source(**kw)
        self.call("sync", source=sid)
        return sid

    def find(self, text="cobalt", **kw):
        return self.call("search", text=text, **kw)["results"]

    def note(self, content="Cobalt review", **kw):
        return self.kb(
            "remember",
            **dict(
                {
                    "scope": "Global",
                    "subject": "Client",
                    "category": "Decision",
                    "content": content,
                },
                **kw,
            ),
        )

    def test_persist_rename_and_delete(self):
        sid = self.index()
        self.kb(
            "collection", name="Guides", id=self.kid, revision=1, description="operator"
        )
        with self.assertRaises(ValueError):
            self.kb("collection", name="stale", id=self.kid, revision=1)
        self.app.close()
        self.app = Desktop()
        self.addCleanup(self.app.close)
        self.assertEqual(self.kb("home")["collections"][0]["name"], "Guides")
        self.assertEqual(self.kb("export", id=self.kid)["sources"][0]["id"], sid)
        self.assertEqual(self.find()[0]["collection"], "Guides")
        self.kb("remove", id=sid, revision=1)
        self.assertEqual(self.find(), [])
        self.assertTrue(self.file.exists())
        self.assertTrue(self.kb("check")["consistent"])

    def test_discovery_formats_and_anchors(self):
        (self.base / "report.pdf").write_bytes(pdf())
        with zipfile.ZipFile(self.base / "guide.docx", "w") as z:
            z.writestr(
                "word/document.xml",
                '<w:document xmlns:w="urn:word"><w:p><w:r><w:t>wordprocessing</w:t></w:r></w:p></w:document>',
            )
        for name, text in {
            "a.csv": "Team,State\nAlpha,Approved\n",
            "b.html": "<h1>Browser</h1><p>chromium</p><script>untrusted</script>",
            "c.py": "def one():\n return 1\nclass Two:\n pass",
            "d.json": '{"detail":"structure"}',
            "e.ini": "[client]\nformat=condensed",
            "f.txt": "ordinary text",
        }.items():
            (self.base / name).write_text(text)
        sid = self.index()
        self.assertEqual(len(self.kb("inspect", id=sid)["documents"]), 9)
        self.assertEqual(self.find("Appendices")[0]["reference"]["page"], 2)
        self.assertEqual(
            self.find("Two", format="py")[0]["reference"]["section"], "Two"
        )
        self.assertIn("Team=Alpha", self.find("Approved")[0]["excerpt"])
        self.assertFalse(self.find("untrusted"))
        for word, ext in [
            ("wordprocessing", "docx"),
            ("chromium", "html"),
            ("structure", "json"),
            ("ordinary", "txt"),
            ("condensed", "ini"),
        ]:
            self.assertEqual(self.find(word)[0]["format"], ext)

    def test_bounded_chunks_exact_phrase_filters_and_audit(self):
        (self.base / "large.txt").write_text("text " * 1400)
        sid = self.index(options={"size": 360, "overlap": 60})
        self.assertGreater(self.kb("home")["stats"]["chunks"], 10)
        self.assertFalse(self.find('"migration cobalt"'))
        self.assertFalse(self.find(path="absent"))
        hits = self.find(
            '"cobalt migration"',
            collection=self.kid,
            source=sid,
            path="notes",
            section="architecture",
        )
        self.assertEqual(hits[0]["reference"]["path"], "notes.md")
        self.assertEqual(len(self.find("text", budget="128")[0]["excerpt"]), 128)
        self.assertNotIn("cobalt", str(self.kb("home")["history"]).lower())
        self.assertEqual(
            cli.invoke(["knowledge.search", "--text", "cobalt"])["results"], self.find()
        )
        self.assertTrue(cli.invoke(["knowledge", "check"])["consistent"])

    def test_duplicate_detection_and_incremental_changes(self):
        copy = self.base / "second.md"
        copy.write_bytes(self.file.read_bytes())
        sid = self.source()
        self.assertEqual(self.call("sync", source=sid)["issues"], 1)
        self.assertEqual(self.call("sync", source=sid)["retained"], 1)
        copy.write_text("separate content")
        self.assertEqual(self.call("sync", source=sid)["changed"], 1)
        copy.unlink()
        self.file.write_text("Changed chapter")
        self.assertEqual(self.call("sync", source=sid)["removed"], 1)
        self.assertFalse(self.find())
        self.assertEqual(self.call("sync", source=sid, force="yes")["changed"], 1)
        self.assertEqual(len(self.kb("inspect", id=sid)["sync"]), 5)

    def test_failure_outdated_and_retry(self):
        self.file.write_text("")
        (self.base / "corrupt.docx").write_bytes(b"broken")
        sid = self.source()
        with self.assertRaises(ValueError):
            self.call("sync", source=sid)
        self.assertEqual(len(self.kb("inspect", id=sid)["errors"]), 2)
        self.file.write_text("Cobalt again")
        self.assertEqual(self.call("sync", source=sid)["status"], "partially indexed")
        self.kb("configure", id=sid, revision=1, options={"extensions": ["md"]})
        self.assertFalse(self.find())
        self.assertEqual(self.call("sync", source=sid)["status"], "indexed")
        self.assertTrue(self.find())

    def test_git_boundary_hidden_and_exclusions(self):
        pid = self.register(repository=".")
        repo = self.root / "Alpha"
        (repo / ".git").mkdir()
        (repo / ".gitignore").write_text("artifacts/\nignored.txt\n")
        for path in (
            "ignored.txt",
            "artifacts/output.txt",
            ".private/hidden.txt",
            "manual.txt",
            "credentials.txt",
            "nested/src.txt",
        ):
            item = repo / path
            item.parent.mkdir(exist_ok=True)
            item.write_text("invisible " + path)
        (repo / "nested" / ".git").mkdir()
        with self.assertRaises(PermissionError):
            self.source(path=repo)
        self.switch(pid)
        kid = self.kb("collection", name="Repo")
        sid = self.index(
            kind="Git",
            path=".",
            kid=kid,
            options={"extensions": ["txt"], "exclude": ["manual*"]},
        )
        self.assertEqual(
            [r["path"] for r in self.kb("inspect", id=sid)["documents"]], ["readme.txt"]
        )
        self.assertFalse(self.find("invisible"))

    def test_credentials_never_reach_index_or_history(self):
        marker = "CobaltSecretFixture1234"
        for idx, text in enumerate(
            [
                "password=" + marker,
                '{"api_key":"' + marker + '"}',
                "Bearer " + marker,
                "sk-" + marker,
                "-----BEGIN PRIVATE KEY-----\n" + marker,
                "postgres://" + marker,
                "AWS_SECRET_ACCESS_KEY=" + marker,
            ]
        ):
            (self.base / f"document{idx}.txt").write_text(text)
            with self.assertRaises(ValueError):
                self.note(text)
        sid = self.index()
        errors = self.kb("inspect", id=sid)["errors"]
        self.assertEqual(len(errors), 7)
        self.assertIn("line 1", errors[0]["reason"])
        with store.db() as c:
            for table in (
                "kb_errors",
                "kb_chunks",
                "kb_fts",
                "kb_memory",
                "kb_history",
                "runs",
            ):
                self.assertNotIn(
                    marker, str([tuple(r) for r in c.execute("SELECT * FROM " + table)])
                )
        for p in (store.data_dir(), self.root):
            with self.assertRaises(PermissionError):
                self.source(path=p)

    def test_web_robots_no_redirect_no_private_host(self):
        for url in [
            "http://example.invalid",
            "https://a:b@example.invalid",
            "https://example.invalid/?key=test",
        ]:
            with self.assertRaises(ValueError):
                self.source("URL", url)
        with self.assertRaises(documents.Excluded):
            documents._fetch("127.0.0.1", "/", 100)
        sid = self.source("URL", "https://example.invalid/manual")
        with patch.object(
            documents,
            "_fetch",
            return_value=(b"User-agent: *\nDisallow: /", "text/plain"),
        ) as request:
            with self.assertRaises(ValueError):
                self.approved("sync", source=sid)
            self.assertEqual(request.call_count, 1)
        for tag in (
            b'<meta name="robots" content="noindex">',
            b'<meta name="robots" content="nosnippet">',
        ):
            with self.assertRaises(documents.Excluded):
                documents.chunks(tag, "html", documents.DEFAULTS)
        with self.assertRaises(ValueError):
            self.kb("configure", id=sid, revision=1, interval=3600)

    def test_web_review_approved_single_page(self):
        sid = self.source("URL", "https://example.invalid/guide")
        with patch.object(
            documents,
            "_fetch",
            side_effect=[(b"", "text/plain"), (b"<p>cobalt</p>", "text/html")],
        ) as fetch:
            self.approved("sync", source=sid)
            self.assertEqual(fetch.call_count, 2)
        self.assertEqual(
            self.find()[0]["reference"]["path"], "https://example.invalid/guide"
        )

    def test_scheduled_pause_resume_and_manual_only(self):
        sid = self.source()
        with self.assertRaises(PermissionError):
            engine.execute("knowledge.sync", {"source": sid}, "Schedule")
        self.kb("configure", id=sid, revision=1, interval=300, paused=True)
        with self.assertRaises(PermissionError):
            self.call("sync", source=sid)
        self.kb("configure", id=sid, revision=2, paused=False)
        with store.db() as c:
            c.execute("UPDATE kb_sources SET due=0")
        knowledge.run_due(None)
        knowledge.run_due(None)
        self.assertEqual(len(self.kb("inspect", id=sid)["sync"]), 1)
        self.assertTrue(self.find())

    def test_cancellation_does_not_publish(self):
        sid = self.source()
        started = threading.Event()

        def waiting(*a):
            started.set()
            for _ in range(300):
                lifecycle.checkpoint()
                time.sleep(0.02)
            raise AssertionError("Cancellation not received")

        with patch.object(documents, "chunks", waiting):
            rid = self.app.dispatch(
                "submit_run", {"id": "knowledge.sync", "args": {"source": sid}}
            )
            self.assertTrue(started.wait(8))
            self.app.dispatch("run_cancel", dict(run_id=rid))
            for _ in range(150):
                if lifecycle.runs(rid)["state"] == "cancelled":
                    break
                time.sleep(0.05)
            self.assertEqual(lifecycle.runs(rid)["state"], "cancelled")
        self.assertFalse(self.find())
        self.assertEqual(self.kb("inspect", id=sid)["status"], "outdated")

    def test_interrupted_publish_recovery(self):
        sid = self.index()
        with store.db() as c:
            c.execute("UPDATE kb_sources SET run='interrupted',status='processing'")
            c.execute(
                "INSERT INTO kb_sync(run,source,started,status) VALUES('interrupted',?,1,'processing')",
                (sid,),
            )
        lifecycle.recover()
        s = self.kb("inspect", id=sid)
        self.assertEqual((s["status"], s["paused"]), ("outdated", 1))
        self.assertFalse(self.find())

    def test_project_boundaries_global_sharing_and_revocation(self):
        alpha = self.register()
        beta = self.register("Beta")
        sid = self.index()
        self.note(projects=[alpha])
        self.kb(
            "collection", id=self.kid, name="Reference", revision=1, projects=[alpha]
        )
        self.switch(alpha)
        self.assertEqual(len(self.find()), 2)
        with self.assertRaises(PermissionError):
            self.kb("inspect", id=sid)
        k = self.kb("collection", name="Engineering")
        local = self.index(kind="Project", kid=k, path=".")
        self.note("internal approval", scope="Project")
        self.assertTrue(self.find("private"))
        with self.assertRaises(PermissionError):
            self.source("File", self.file, k)
        with self.assertRaises(PermissionError):
            self.note()
        self.switch(beta)
        self.assertFalse(self.find("cobalt approval private"))
        for f in (
            {"collection": k},
            {"collection": self.kid},
            {"source": local},
            {"source": sid},
        ):
            with self.assertRaises(PermissionError):
                self.find(**f)
        self.assertNotIn("private-file-marker", str(self.kb("home")))
        self.switch("")
        self.kb("collection", id=self.kid, name="Reference", revision=2)
        self.switch(alpha)
        self.assertEqual(len(self.find()), 1)
        self.assertFalse(self.find()[0]["reference"]["source"])

    def test_memory_history_edit_conflict_disable_forget(self):
        mid = self.note(importance=5)
        with self.assertRaises(ValueError):
            self.note()
        with self.assertRaises(ValueError):
            self.note("Contradictory")
        with self.assertRaises(ValueError):
            self.note("Change", id=mid, version=1)
        self.note("Changed decision", id=mid, version=1, confirm=True)
        self.assertEqual(len(self.kb("versions", id=mid)), 2)
        self.assertFalse(self.find())
        self.kb("toggle", id=mid, version=2)
        self.assertFalse(self.find("changed"))
        self.kb("toggle", id=mid, version=3)
        self.assertEqual(self.find("changed")[0]["reference"]["version"], 4)
        self.kb("forget", id=mid, version=4)
        self.assertFalse(self.find("changed"))
        with self.assertRaises(PermissionError):
            self.kb("versions", id=mid)
        with store.db() as c:
            for table in ("kb_memory", "kb_memory_versions", "kb_chunks", "kb_fts"):
                self.assertEqual(
                    c.execute("SELECT count(*) FROM " + table).fetchone()[0], 0
                )

    def test_expiry_and_persistent_memory(self):
        with self.assertRaises(ValueError):
            self.note(reliability="Temporary")
        self.note(reliability="Temporary", expires=time.time() + 120)
        store.initialize()
        self.assertTrue(self.find())
        with store.db() as c:
            c.execute("UPDATE kb_memory SET expires=1")
        self.assertFalse(self.find())
        self.assertTrue(self.kb("memories")[0]["expired"])

    def worker(self):
        profile = dict(agents.template(), tools=["knowledge.search", "hash.text"])
        return self.grant(self.manager("create", config=profile), *profile["tools"])

    def test_agent_grants_project_agent_memory_and_private_collection(self):
        pid = self.register()
        self.switch(pid)
        first, other = self.worker(), self.worker()
        mid = self.note("cobalt migration", scope="Agent", agent=first["id"])
        k = self.kb(
            "collection", kind="Agent", name="Private notes", agents=[first["id"]]
        )
        self.index(kind="Project", kid=k, path=".")

        def task(a):
            return self.step("knowledge.search", {"text": "cobalt private"}, a=a)

        obj = self.wait(self.begin(task(first), task(other)))
        self.assertEqual(obj["state"], "completed", obj)
        authorized, denied = [t["result"] for t in obj["tasks"]]
        self.assertEqual(len(authorized["sources"]), 2)
        self.assertIn(mid, str(authorized["sources"]))
        self.assertEqual(denied["sources"], [])
        self.assertNotIn("cobalt migration", str(obj))
        self.grant(first, "hash.text")
        with self.assertRaises(PermissionError):
            self.begin(task(first))

    def test_model_context_revocation_during_review(self):
        a = self.model_agent(["knowledge.search", "hash.text"])
        self.index()
        self.kb(
            "collection", id=self.kid, name="Reference", revision=1, agents=[a["id"]]
        )
        with patch.object(assistant, "complete") as fn:
            oid = self.begin(self.step(a=a, knowledge_query="cobalt"))
            view = self.review(oid, "agent.model", None)
            self.assertIn("migration procedure", view["arguments"]["context"])
            self.kb("collection", id=self.kid, name="Reference", revision=2)
            self.review(oid, "agent.model")
            self.assertNotEqual(self.wait(oid)["state"], "completed")
            fn.assert_not_called()

    def test_context_lesson_approval_and_dependency_boundary(self):
        a = self.model_agent(["knowledge.search", "hash.text"])
        self.note(agents=[a["id"]])
        b = self.model_agent()
        reply = json.dumps(
            dict(
                finding="private-finding",
                verdict="pass",
                memory=dict(
                    subject="Practice",
                    content="Lesson for next time",
                    reason="Reusable",
                ),
            )
        )
        with patch.object(
            assistant,
            "complete",
            side_effect=[reply, json.dumps(dict(finding="done", verdict="pass"))],
        ) as fn:
            oid = self.begin(
                self.step(a=a, knowledge_query="cobalt"), self.step(a=b, depends=[1])
            )
            self.review(oid, "agent.model")
            self.review(oid, "agent.model")
            obj = self.wait(oid)
            self.assertEqual(obj["state"], "completed", obj)
            self.assertIn("Cobalt review", fn.call_args_list[0].args[-1])
            self.assertNotIn("private-finding", fn.call_args_list[1].args[-1])
        row = next(x for x in self.kb("memories") if x["status"] == "pending")
        self.assertIn(oid, row["provenance"])
        self.assertIn(obj["tasks"][0]["id"], row["provenance"])
        self.assertFalse(self.find("Lesson"))
        with self.assertRaises(PermissionError):
            self.kb("toggle", id=row["id"], version=1)
        args = {k: row[k] for k in ("subject", "content", "reason", "provenance")}
        self.approved("accept", memory=row["id"], version="1", **args)
        self.assertTrue(self.find("Lesson"))
        with self.assertRaises(PermissionError):
            self.call("accept", memory=row["id"], version="1", **args)

    def test_primary_no_results_no_provider_request(self):
        a = self.model_agent(["knowledge.search"])
        with patch.object(assistant, "complete") as fn:
            obj = self.wait(
                self.begin(self.step("knowledge.search", {"text": "missing"}, a=a))
            )
            self.assertEqual(obj["tasks"][0]["result"]["sources"], [])
            self.assertIn("No relevant", str(obj))
            fn.assert_not_called()

    def test_delegation_and_unconfigured_semantic(self):
        self.index()
        with self.assertRaises(ValueError):
            self.call("semantic", text="cobalt")
        for caller in ("Plugin", "AI", "Workflow", "Schedule"):
            with self.assertRaises(PermissionError):
                engine.execute("knowledge.search", {"text": "cobalt"}, caller)
        self.assertTrue(self.find())

    def service(self):
        class Provider(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                payload = json.loads(
                    self.rfile.read(int(self.headers["Content-Length"]))
                )
                self.server.sent.append((self.path, payload))
                self.send_response(self.server.code)
                self.end_headers()
                data = [
                    {
                        "index": i,
                        "embedding": ([0, 1] if "other" in t else [1, 0])
                        + self.server.extra,
                    }
                    for i, t in enumerate(payload["input"])
                ]
                self.wfile.write(
                    json.dumps({"model": payload["model"], "data": data}).encode()
                )

        server = ThreadingHTTPServer(("127.0.0.1", 0), Provider)
        server.sent = []
        server.extra = []
        server.code = 200
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.cfg = dict(
            kind="Local",
            model="fixture",
            version="1",
            endpoint=f"http://127.0.0.1:{server.server_port}/v1",
        )
        self.kb("provider", **self.cfg)
        return server

    def test_embedding_transport_hybrid_ranking_and_cascade(self):
        sid = self.index()
        mid = self.note("other cobalt")
        self.note("other cobalt duplicate", subject="Reminder")
        server = self.service()
        self.assertFalse(server.sent)
        self.assertEqual(self.approved("embed")["indexed"], 3)
        self.assertEqual(server.sent[0][0], "/v1/embeddings")
        hits = self.approved("semantic", text="synonym", mode="Semantic")["results"]
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["reference"]["source"], sid)
        self.assertEqual(
            self.approved("semantic", text="cobalt")["results"][0]["reason"],
            "Keyword and semantic",
        )
        self.kb("remove", id=sid, revision=1)
        self.kb("forget", id=mid, version=1)
        self.assertEqual(self.kb("home")["embedding"][0]["vectors"], 1)
        self.assertEqual(
            self.approved("semantic", text="synonym", mode="Semantic")["count"], 0
        )
        self.kb("disconnect")
        self.assertTrue(self.find())

    def test_embedding_failure_keeps_old_space_usable(self):
        self.note()
        server = self.service()
        self.approved("embed")
        server.extra = [0]
        with self.assertRaises(ValueError):
            self.approved("semantic", text="cobalt")
        server.extra = []
        self.kb("provider", **{**self.cfg, "version": "next"})
        server.code = 429
        with self.assertRaisesRegex(ValueError, "429"):
            self.approved("embed")
        server.code = 200
        self.assertTrue(self.approved("semantic", text="cobalt")["results"])
        self.assertEqual(
            next(p["version"] for p in self.kb("home")["embedding"] if p["active"]), "1"
        )
        self.approved("embed")
        self.assertEqual(self.kb("home")["embedding"][0]["version"], "next")

    def test_revocation_before_collecting_desktop_results(self):
        sid = self.index()
        rid = self.app.dispatch(
            "submit_run", dict(id="knowledge.search", args={"text": "cobalt"})
        )
        self.app.jobs.tasks[rid][0].result(timeout=20)
        self.kb("remove", id=sid, revision=1)
        with self.assertRaises(PermissionError):
            self.app.dispatch("run_result", dict(run_id=rid))

    def test_vacuum_preserves_full_text_mapping(self):
        first = self.note()
        self.note("another entry", subject="Another")
        self.kb("forget", id=first, version=1)
        with store.db() as c:
            c.execute("VACUUM")
        self.assertTrue(self.find("another"))
        self.assertTrue(self.kb("check")["consistent"])

    def test_schema_5_atomic_rollback_and_replay(self):
        self.register()
        with store.db() as c:
            drop_knowledge(c)
            c.execute("PRAGMA user_version=5")
            prior = {
                r[0]: [tuple(v) for v in c.execute("SELECT * FROM " + r[0])]
                for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
        migrate = knowledge_schema.migrate

        def fail(c):
            migrate(c)
            raise sqlite3.OperationalError("injected")

        with (
            patch.object(knowledge_schema, "migrate", fail),
            self.assertRaises(sqlite3.OperationalError),
        ):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertFalse(
                c.execute(
                    "SELECT 1 FROM sqlite_master WHERE name LIKE 'kb_%'"
                ).fetchone()
            )
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())
            for table, rows in prior.items():
                self.assertEqual(
                    [tuple(v) for v in c.execute("SELECT * FROM " + table)], rows
                )
