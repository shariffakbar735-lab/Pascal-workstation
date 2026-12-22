"""Laboratory contracts. Real local dispatch, isolated storage and fixed protocol fixtures."""

import os
import socket
import sqlite3
import ssl
import struct
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from unittest.mock import patch

import dns.resolver
import test_agents

from pascal import (
    agents,
    cli,
    engine,
    knowledge,
    lifecycle,
    machines,
    netobserve,
    netprobe,
    packets,
    permissions,
    remote,
    store,
    trust,
    worker,
)


def wait_until(condition):
    limit = time.monotonic() + 15
    while time.monotonic() < limit:
        if condition():
            return
        time.sleep(0.05)
    raise AssertionError("Timeout waiting for execution")


class Endpoint(BaseHTTPRequestHandler):
    def respond(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.path == "/slow":
            time.sleep(1.4)
        self.server.seen.append((self.command, self.path))
        body = b'{"example":"response-private"}'
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Set-Cookie", "session=secret-cookie")
        self.send_header("X-Token", "secret-header")
        self.end_headers()
        if self.command != "HEAD":
            try:
                self.wfile.write(body)
            except OSError:
                pass

    do_POST = do_HEAD = do_GET = do_DELETE = do_PATCH = do_PUT = respond

    def log_message(self, *args):
        pass


class LabTests(unittest.TestCase):
    base = test_agents.AgentTests
    setUp = base.setUp
    manager, op, grant, step = base.manager, base.op, base.grant, base.step
    switch, register, begin, wait, review = (
        base.switch,
        base.register,
        base.begin,
        base.wait,
        base.review,
    )

    def endpoint(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), Endpoint)
        server.seen = []
        self.server = server
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return "http://127.0.0.1:" + str(server.server_port)

    def diagnostic(self, key, **args):
        return self.app.dispatch("run", dict(id="lab." + key, args=args))

    def approve(self, key, **args):
        payload = dict(id="lab." + key, args=args)
        with self.assertRaises(permissions.PendingApproval) as event:
            self.app.dispatch("run", payload)
        aid = event.exception.approval_id
        view = self.app.reviewer.inspect(aid)
        self.app.reviewer.decide(aid, "approved", view["review_token"])
        return {**payload, "approval_id": aid}

    def active(self, key, **args):
        return self.app.dispatch("run", self.approve(key, **args))

    def test_ip_ranges_and_live_interfaces(self):
        result = self.diagnostic("interfaces")["report"]
        self.assertGreater(len(result["measurements"]["rows"]), 0)
        self.assertEqual(lifecycle.runs(result["run"])["state"], "completed")
        for addr, count in (
            ("10.1.1.1/24", "254"),
            ("192.0.2.1/31", "2"),
            ("127.0.0.1/32", "1"),
            ("::/0", str(2**128 - 1)),
            ("::1/128", "1"),
            ("::/127", "2"),
        ):
            item = self.diagnostic("subnet", address=addr)["report"]["measurements"]
            self.assertEqual(item["usable_hosts"], count)
            self.assertEqual(item["broadcast"] is None, ":" in addr)
        self.assertTrue(
            self.diagnostic("subnet", address="127.0.0.1")["report"]["measurements"][
                "interfaces"
            ]
        )

    def test_interface_change_samples(self):
        def row(state):
            return [
                dict(interface="test", addresses=[], received=1, sent=2, state=state)
            ]

        with patch.object(netobserve, "adapters", side_effect=[row("Up"), row("Down")]):
            result = self.diagnostic("interfaces", samples="2")["report"][
                "measurements"
            ]
        self.assertEqual(len(result["samples"]), 2)
        self.assertEqual(result["changes"][0]["interface"], "test")

    def test_dns_comparison_ptr_and_failure(self):
        a = SimpleNamespace(
            rrset=SimpleNamespace(ttl=10),
            nameserver="127.0.0.1",
            response=SimpleNamespace(to_text=lambda: "private-response"),
        )

        class Answer(list):
            pass

        r = Answer([SimpleNamespace(to_text=lambda: "private-answer")])
        r.__dict__.update(vars(a))
        with patch.object(
            dns.resolver.Resolver,
            "resolve",
            side_effect=[r, dns.resolver.NXDOMAIN(), r],
        ) as resolve:
            response = self.diagnostic(
                "dns", host="fixture.test", record="TXT", servers="127.0.0.1,127.0.0.2"
            )
            self.assertFalse(response["report"]["measurements"]["agree"])
            self.assertNotIn("private-", str(response["report"]))
            self.assertIn("private-response", str(response["live"]))
            self.diagnostic("dns", host="192.0.2.25", record="PTR")
            self.assertEqual(resolve.call_args.args[0], "25.2.0.192.in-addr.arpa")

    def test_socket_monitor_local_listener_and_filter(self):
        self.endpoint()
        port = self.server.server_port
        entries = self.diagnostic("sockets", protocol="Listening", search=str(port))[
            "report"
        ]["measurements"]["rows"]
        self.assertTrue(
            any(r["port"] == port and r["state"] == "LISTEN" for r in entries)
        )
        with patch("psutil.net_connections", side_effect=PermissionError()):
            self.assertEqual(
                self.diagnostic("sockets")["report"]["outcome"], "unavailable"
            )

    def test_passive_neighbors_and_topology(self):
        nic = [
            dict(
                interface="Ethernet",
                addresses=[
                    dict(
                        address="192.168.10.10",
                        network="192.168.10.0/24",
                        family="IPv4",
                    )
                ],
            )
        ]
        opts = dict(interface="Ethernet", network="192.168.10.0/24")
        fixture = "192.168.10.2 00-11-22-33-44-55 dynamic\n192.168.11.2 00-11-22-33-44-56 dynamic"
        with (
            patch.object(netobserve, "adapters", return_value=nic),
            patch.object(netobserve, "native", return_value=fixture) as command,
        ):
            with self.assertRaises(ValueError):
                self.diagnostic(
                    "discovery", interface="Ethernet", network="10.0.0.0/24"
                )
            command.assert_not_called()
            r = self.active("discovery", **opts)["report"]["measurements"]
            self.assertEqual([d["address"] for d in r["rows"]], ["192.168.10.2"])
            self.assertIn(command.call_args.args[0], ("arp", "ip"))
            with (
                patch.object(
                    netobserve,
                    "sockets",
                    return_value={"rows": [{"peer": "192.168.10.3"}]},
                ),
                patch.object(
                    netobserve,
                    "routes",
                    return_value={
                        "rows": [
                            dict(
                                interface="192.168.10.10",
                                gateway="192.168.10.1",
                                type="Default",
                            )
                        ]
                    },
                ),
            ):
                graph = self.active("topology", **opts)["report"]["measurements"]
            self.assertEqual(len(graph["nodes"]), 4)
            self.assertEqual(
                {row[2] for row in graph["links"]},
                {"cached", "socket", "default route"},
            )
            self.assertTrue(all(row[0] == "Ethernet" for row in graph["links"]))

    def test_windows_route_and_wifi_parsers(self):
        entries = netobserve.parse_routes(
            "0.0.0.0 0.0.0.0 10.0.0.1 10.0.0.2 35\n 2 10 ::/0 fe80::1\n10.0.0.0 255.255.255.0 On-link 10.0.0.2 30"
        )
        self.assertEqual([r["type"] for r in entries], ["Default", "Default", "Direct"])
        raw = "Name : Wi-Fi\nSSID : Lab\nBSSID 1 : 11:22:33:44:55:66\nSignal : 50%\nChannel : 6\nKey Content : never-show"
        got = netobserve.wifi_fields(raw)
        self.assertEqual(got[0]["channel"], "6")
        self.assertNotIn("never-show", str(got))
        if os.name == "nt":
            with patch.object(netobserve, "native", return_value=raw) as cmd:
                self.diagnostic("wifi")
                self.assertTrue(
                    all(
                        c.args[2] == "show"
                        and c.args[3] in {"drivers", "networks", "interfaces"}
                        for c in cmd.call_args_list
                    )
                )
            with patch.object(netobserve, "native", side_effect=OSError()):
                self.assertEqual(
                    self.diagnostic("wifi")["report"]["outcome"], "unavailable"
                )
        self.assertIn("rows", self.diagnostic("routes")["report"]["measurements"])

    def test_headers_only_capture_and_pcap(self):
        data = (
            b"\x00" * 12
            + b"\x08\x00"
            + bytes.fromhex("450000300000000040060000c0000201c0000202")
            + struct.pack("!HH", 1234, 443)
            + b"private-payload"
        )
        row = packets.decode(data, 100.25, len(data))
        self.assertEqual(row["destination_port"], 443)
        self.assertEqual(row["source"], "192.0.2.1")
        self.assertIsNone(packets.decode(b"\x00" * 14, 0, 14))
        cap = packets.pcap([row])
        self.assertEqual(len(cap), 24 + 16 + 34)
        self.assertEqual(cap[40:], data[:34])
        self.assertNotIn(b"private", cap)
        self.assertEqual(
            struct.unpack_from("<IIII", cap, 24), (100, 250000, 34, len(data))
        )

    def test_capture_control_session_pause_stop_and_os_denial(self):
        args = dict(interface=netobserve.adapters()[0]["interface"], seconds="10")
        with patch.object(packets, "available", return_value=False):
            self.assertEqual(
                self.active("capture", **args)["report"]["outcome"], "unavailable"
            )
        with (
            patch.object(packets, "available", return_value=True),
            patch.object(packets, "Reader") as factory,
        ):
            factory.return_value.poll.return_value = None
            rid = self.app.dispatch("submit_run", self.approve("capture", **args))
            wait_until(lambda: rid in packets.active)
            with self.assertRaises(PermissionError):
                packets.control("wrong", rid, "stop")
            self.app.dispatch("capture_control", dict(run_id=rid, command="pause"))
            time.sleep(0.21)
            self.app.dispatch("capture_control", dict(run_id=rid, command="resume"))
            wait_until(lambda: factory.called)
            self.app.dispatch("capture_control", dict(run_id=rid, command="stop"))
            wait_until(lambda: lifecycle.runs(rid)["state"] == "completed")
            self.assertTrue(factory.return_value.close.called)

    def test_http_review_binding_replay_and_redaction(self):
        url = self.endpoint()
        args = dict(
            url=url + "/path-secret?token=private-query",
            headers="Authorization: Bearer private-auth",
            body="private-body",
            method="POST",
        )
        p = self.approve("http", **args)
        self.assertFalse(self.server.seen)
        view = self.app.reviewer.inspect(p["approval_id"])
        self.assertNotIn("private-", str(view))
        for change in (
            {"method": "DELETE"},
            {"body": "other"},
            {"url": url + "/another"},
        ):
            with self.assertRaises(PermissionError):
                self.app.dispatch("run", {**p, "args": {**args, **change}})
        result = self.app.dispatch("run", p)
        self.assertIn("response-private", str(result["live"]))
        self.assertNotIn("secret-cookie", str(result))
        self.assertNotIn("secret-header", str(result))
        report = result["report"]
        self.assertEqual(report, self.diagnostic("report", report=report["run"]))
        for marker in (
            "private-",
            "path-secret",
            "response-private",
            "secret-cookie",
            "secret-header",
        ):
            self.assertNotIn(
                marker, str(report) + str(store.history()) + str(lifecycle.runs())
            )
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", p)
        self.assertEqual(len(self.server.seen), 1)

    def test_http_methods_download_limit_and_timeout(self):
        url = self.endpoint()
        for method in ("HEAD", "GET", "PUT", "PATCH", "DELETE"):
            got = self.active(
                "http", method=method, url=url, query="one=two", limit="8"
            )
            self.assertEqual(
                got["report"]["measurements"]["truncated"], method != "HEAD"
            )
            self.assertEqual(self.server.seen[-1], (method, "/?one=two"))
        m = self.active("bandwidth", url=url, limit="12")["report"]["measurements"]
        self.assertEqual(m["bytes"], 12)
        self.assertGreater(m["download_Mbps"], 0)
        with self.assertRaises(TimeoutError):
            self.active("http", url=url + "/slow", timeout="1")

    def test_live_tls_loopback_and_untrusted_issuer(self):
        self.endpoint()
        port = self.server.server_port
        with store.db() as c:
            cfg = trust.controller(c, "127.0.0.1", port)
        self.server.socket = trust.server(cfg).wrap_socket(
            self.server.socket, server_side=True
        )
        invalid = self.diagnostic("tls", host="127.0.0.1", port=str(port))
        self.assertFalse(invalid["report"]["measurements"]["verified"])
        context = ssl.create_default_context(cadata=cfg["ca"])
        with patch.object(ssl, "create_default_context", return_value=context):
            verified = self.diagnostic("tls", host="127.0.0.1", port=str(port))
            self.assertTrue(verified["report"]["measurements"]["verified"])
            response = self.active("http", url=f"https://127.0.0.1:{port}/")
            self.assertTrue(response["report"]["measurements"]["tls"]["verified"])

    def test_live_interface_sample_visibility(self):
        rid = self.app.dispatch(
            "submit_run", dict(id="lab.interfaces", args={"samples": "3"})
        )
        wait_until(lambda: rid in netobserve.live_samples)
        row = self.app.dispatch("run_result", {"run_id": rid})
        self.assertTrue(row["run"]["sample"]["counters"])
        self.app.dispatch("run_cancel", {"run_id": rid})
        wait_until(lambda: rid not in netobserve.live_samples)

    def test_tls_negotiated_and_mismatch(self):
        with store.db() as c:
            cfg = trust.controller(c, "127.0.0.1", 8843)
        leaf = trust.load(cfg["leaf"])
        from cryptography.hazmat.primitives.serialization import Encoding

        sock = SimpleNamespace(
            getpeercert=lambda binary_form: leaf.public_bytes(Encoding.DER),
            cipher=lambda: ("TLS_TEST",),
            version=lambda: "TLSv1.3",
        )
        details = netprobe.negotiated(sock)
        self.assertEqual(len(details["certificate"]["sha256"]), 64)
        self.assertIn("127.0.0.1", details["certificate"]["SAN"])
        exc = ssl.SSLCertVerificationError("mismatch")
        exc.verify_code = 62
        exc.verify_message = "hostname mismatch"
        with patch.object(socket, "create_connection", side_effect=exc):
            data = self.diagnostic("tls", host="localhost")["report"]["measurements"]
        self.assertFalse(data["verified"])
        self.assertEqual(data["diagnosis"], "Hostname mismatch")

    def test_latency_bounds_and_loss(self):
        with patch.object(
            netobserve,
            "native",
            side_effect=["time=10ms", "time=16ms", "Request timed out."],
        ):
            m = self.active("ping", host="127.0.0.1", count="3")["report"][
                "measurements"
            ]
            self.assertEqual(
                (m["mean_ms"], m["jitter_ms"], m["loss_percent"]), (13, 6, 33.33)
            )

    def test_bad_input_and_resource_limits(self):
        for op, args in [
            ("dns", dict(host="bad/name")),
            ("dns", dict(host="x", servers="1.1.1.1," * 4)),
            ("ping", dict(host="-x")),
            ("ping", dict(host="224.0.0.1")),
            ("ping", dict(host="localhost", count="9")),
            ("capture", dict(seconds="21")),
            ("capture", dict(interface="")),
            ("interfaces", dict(samples="11")),
            ("bandwidth", dict(url="https://localhost/", limit="4194305")),
            ("http", dict(url="http://user:pw@host/")),
            ("http", dict(url="http://localhost/", body="a" * 65537)),
            ("tls", dict(host="localhost", port="0")),
            ("discovery", dict(interface="", network="0.0.0.0/0")),
            ("sockets", dict(machine="remote")),
        ]:
            with self.subTest(op=op), self.assertRaises(ValueError):
                self.diagnostic(op, **args)
        self.assertFalse(self.app.reviewer.history())

    def test_current_policy_and_automation_denials(self):
        reviewed = self.approve("ping", host="127.0.0.1")
        store.update_profile({"network": False})
        with self.assertRaises(PermissionError):
            self.app.dispatch("run", reviewed)
        with self.assertRaises(PermissionError):
            self.diagnostic("dns", host="fixture.test")
        for caller in ("Plugin", "Workflow", "Schedule", "AI", "Worker", "Agent"):
            with self.assertRaises(PermissionError):
                engine.execute("lab.subnet", {}, caller)
        self.assertNotIn("lab.capture", agents.TOOLS)
        self.assertFalse(any(x.startswith("lab.") for x in machines.OPS))
        with store.db() as c:
            self.assertFalse(
                any(x.startswith("lab.") for x in worker.rights(c)["tools"])
            )
        with self.assertRaises(PermissionError):
            remote.arguments("lab.dns", "host", "")

    def test_async_cancellation_and_deadline(self):
        rid = self.app.dispatch(
            "submit_run", dict(id="lab.interfaces", args={"samples": "10"})
        )
        wait_until(lambda: lifecycle.runs(rid)["state"] == "running")
        self.app.dispatch("run_cancel", {"run_id": rid})
        wait_until(lambda: lifecycle.runs(rid)["state"] == "cancelled")
        with self.assertRaises(lifecycle.DeadlineExceeded):
            engine.execute_request(
                engine.ExecutionRequest("lab.interfaces", {"samples": "5"}, timeout=0.4)
            )

    def test_scope_and_history_opt_out(self):
        rid = self.diagnostic("subnet")["report"]["run"]
        pid = self.register(network=True)
        self.switch(pid)
        self.assertEqual(self.diagnostic("history")["rows"], [])
        with self.assertRaises(PermissionError):
            self.diagnostic("report", report=rid)
        with self.assertRaises(PermissionError):
            self.diagnostic("sockets")
        project = self.diagnostic("subnet")["report"]
        self.assertEqual(project["project"], pid)
        self.switch("")
        with self.assertRaises(PermissionError):
            self.diagnostic("report", report=project["run"])
        store.update_profile({"history": False})
        cli.invoke(["lab.subnet", "--address", "10.1.2.3"])
        self.assertEqual(len(self.diagnostic("history")["rows"]), 1)

    def test_knowledge_snapshot_search_is_explicit(self):
        cid = knowledge.manage("collection", {"name": "Lab evidence"})
        rid = self.diagnostic("subnet", address="192.168.1.4/24")["report"]["run"]
        self.assertEqual(knowledge.manage("home", {})["sources"], [])
        result = self.active("publish", report=rid, collection=cid)
        self.assertTrue(knowledge.manage("check", {})["consistent"])
        self.assertGreater(
            cli.invoke(["knowledge.search", "--text", "netmask"])["count"], 0
        )
        with self.assertRaises(PermissionError):
            engine.execute("knowledge.sync", {"source": result["source"]})

    def test_supervised_network_agent(self):
        agent = self.manager(
            "create", config=dict(agents.template(), tools=["lab.interfaces"])
        )
        with self.assertRaises(PermissionError):
            self.begin(self.step("lab.interfaces", {}, agent))
        agent = self.grant(agent, "lab.interfaces")
        oid = self.begin(self.step("lab.interfaces", {}, agent))
        self.review(oid, "lab.interfaces")
        self.assertEqual(self.wait(oid)["state"], "completed")
        report = self.diagnostic(
            "report", report=self.diagnostic("history")["rows"][0]["run"]
        )
        self.assertEqual(report["agent"], agent["id"])
        self.assertTrue(report["task"])

    def test_migration_preserves_worker_and_rollback(self):
        with store.db() as c:
            import legacy_schema

            legacy_schema.drop_security(c)
            c.execute("DROP TABLE network_reports")
            c.execute("PRAGMA user_version=7")
            c.execute("INSERT INTO rm_worker VALUES('marker','fixture')")
            c.execute("CREATE TABLE network_scope(x)")
        with self.assertRaises(sqlite3.OperationalError):
            store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 7)
            self.assertFalse(
                c.execute(
                    "SELECT 1 FROM sqlite_master WHERE name='network_reports'"
                ).fetchone()
            )
            c.execute("DROP TABLE network_scope")
        store.initialize()
        store.initialize()
        with store.db() as c:
            self.assertEqual(c.execute("PRAGMA user_version").fetchone()[0], 12)
            self.assertEqual(
                c.execute("SELECT v FROM rm_worker WHERE k='marker'").fetchone()[0],
                "fixture",
            )
            self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertFalse(c.execute("PRAGMA foreign_key_check").fetchall())
