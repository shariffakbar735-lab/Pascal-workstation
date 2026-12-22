"""Bounded, worker-initiated TLS exchanges. No desktop RPC or shell listener."""

import json
import socket
import socketserver
import ssl
import struct
import threading
import time

from cryptography import x509

from . import VERSION, engine, machines, permissions, remote, store, trust
from .trust import guard, ident

MAX_FRAME = 65536


def receive(sock):
    stop = time.monotonic() + 6

    def exact(size):
        buf = bytearray()
        while len(buf) < size:
            guard(time.monotonic() < stop)
            block = sock.recv(size - len(buf))
            guard(bool(block))
            buf.extend(block)
        return bytes(buf)

    size = struct.unpack("!I", exact(4))[0]
    guard(0 < size <= MAX_FRAME)
    data = json.loads(exact(size).decode("utf8"))
    guard(isinstance(data, dict))
    return data


def send(sock, value):
    body = permissions._canonical(value)
    guard(len(body) <= MAX_FRAME)
    sock.sendall(struct.pack("!I", len(body)) + body)


def request(cfg, payload, ctx=None):
    host = trust.host(cfg["host"])
    guard(type(cfg["port"]) is int and 1 <= cfg["port"] <= 65535)
    context = ctx or trust.client(cfg)
    with socket.create_connection((host, cfg["port"]), timeout=5) as raw:
        with context.wrap_socket(raw, server_hostname=host) as stream:
            leaf = x509.load_der_x509_certificate(stream.getpeercert(binary_form=True))
            send(stream, payload)
            reply = receive(stream)
            guard(reply.get("ok") is True, "Controller refused the request.")
            value = reply["value"]
            if value.get("command") == "task":
                trust.verify(leaf, value["task"], value["signature"])
                value["_peer"] = leaf
            return value


def capabilities(data):
    guard(
        isinstance(data, dict)
        and set(data)
        == {
            "os",
            "os_version",
            "architecture",
            "version",
            "tools",
            "projects",
            "allows",
            "installed",
            "cpu",
            "cores",
            "free_mb",
            "disk_mb",
            "memory",
            "active",
            "queued",
        }
    )
    for k in ("os", "os_version", "architecture", "version"):
        machines.safe(data[k])
    guard(data["version"] == VERSION, "Incompatible worker.")
    guard(
        isinstance(data["tools"], dict)
        and set(data["tools"]) <= set(machines.OPS)
        and all(v == engine.REGISTRY[k].version for k, v in data["tools"].items())
    )
    guard(
        isinstance(data["installed"], list) and set(data["installed"]) <= set(BINARIES)
    )
    guard(
        isinstance(data["projects"], list)
        and len(data["projects"]) <= 64
        and all(ident(x) for x in data["projects"])
    )
    guard(isinstance(data["allows"], list) and len(data["allows"]) <= 128)
    for pid, principal, op in data["allows"]:
        guard(
            (pid == "" or pid in data["projects"])
            and (principal == "operator" or ident(principal))
            and op in data["tools"]
        )
    for name in ("cpu", "memory"):
        guard(type(data[name]) in (int, float) and 0 <= data[name] <= 100)
    for name in ("cores", "free_mb", "disk_mb", "active", "queued"):
        guard(type(data[name]) is int and 0 <= data[name] < 2**48)
    return data


BINARIES = (
    "python",
    "python3",
    "node",
    "rustc",
    "java",
    "cc",
    "gcc",
    "clang",
    "dotnet",
    "git",
    "make",
    "cmake",
    "pytest",
    "docker",
    "kubectl",
)


def poll(c, peer, address, d, key):
    mid = ident(d["machine"])
    m = machines.machine(c, mid)
    guard(
        peer == m["cert"]
        and m["expires"] > time.time()
        and m["mode"] != "revoked"
        and not c.execute("SELECT 1 FROM rm_revoked WHERE cert=?", (peer,)).fetchone()
    )
    seq = d["seq"]
    guard(type(seq) is int and m["seq"] < seq < 2**63, "Stale heartbeat.")
    c.execute("UPDATE rm_machines SET seq=? WHERE id=?", (seq, mid))
    if m["mode"] != "enabled":
        return {"command": "disconnect", "heartbeat": m["heartbeat"]}
    caps = capabilities(d["caps"])
    was = machines.status(m)
    if was != "connected":
        machines.audit(
            c, "authenticated connection" if not m["seen"] else "reconnected", mid
        )
    old = json.loads(m["caps"])
    if any(
        old.get(k) != caps[k]
        for k in ("version", "tools", "installed", "projects", "allows")
    ):
        machines.audit(c, "capabilities changed", mid)
    m.update(caps=json.dumps(caps), seen=time.time())
    c.execute(
        "UPDATE rm_machines SET peer=?,seen=?,caps=?,refresh=0 WHERE id=?",
        (address, m["seen"], m["caps"], mid),
    )
    result = remote.deliver(c, m, d["update"], key)
    result.update(heartbeat=m["heartbeat"], refresh=bool(m["refresh"]))
    return result


class Channel(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(5)
        server = self.server
        try:
            with server.context.wrap_socket(self.request, server_side=True) as sock:
                try:
                    cert = sock.getpeercert(binary_form=True)
                    message = receive(sock)
                    with store.db() as c:
                        c.execute("BEGIN IMMEDIATE")
                        permissions._check_policy(
                            permissions._policy(c, ""), {"network.access"}
                        )
                        guard(machines.config(c)["server_key"] == server.key_id)
                        action = message.pop("action")
                        if action == "enroll" and not cert:
                            value = machines.enroll(c, message)
                        elif action == "ticket" and not cert:
                            value = machines.ticket(c, message["ticket"])
                        elif action == "poll" and cert:
                            value = poll(
                                c,
                                trust.sha(cert),
                                self.client_address[0],
                                message,
                                server.signer,
                            )
                        else:
                            raise PermissionError()
                    send(sock, dict(ok=True, value=value))
                except Exception:
                    server.denied()
                    send(sock, {"ok": False})
        except (OSError, ValueError, PermissionError, ssl.SSLError):
            server.denied()


class Listener(socketserver.ThreadingTCPServer):
    daemon_threads = True

    def __init__(self, address):
        self.slots = threading.BoundedSemaphore(16)
        self.last_denial = 0
        super().__init__(address, Channel)

    def denied(self):
        if time.monotonic() - self.last_denial > 5:
            self.last_denial = time.monotonic()
            with store.db() as c:
                machines.audit(c, "connection or message rejected")

    def process_request(self, request, client_address):
        if not self.slots.acquire(False):
            return self.shutdown_request(request)
        super().process_request(request, client_address)

    def process_request_thread(self, *args):
        try:
            super().process_request_thread(*args)
        finally:
            self.slots.release()

    def handle_error(self, *args):
        self.denied()


class Controller:
    def __init__(self):
        self.lock = threading.RLock()
        self.server = None

    def start(self, host, port, bind=None):
        guard(not store.scope.get(), "Start the listener in Global mode.")
        permissions.check_access({"network.access"})
        trust.host(host)
        guard(host != "0.0.0.0" and type(port) is int and 0 <= port <= 65535)
        with self.lock:
            guard(not self.server, "The listener is already running.")
            srv = Listener((trust.host(bind or host), port))
            try:
                with store.db() as c:
                    c.execute("BEGIN IMMEDIATE")
                    cfg = trust.controller(c, host, srv.server_address[1])
                    srv.context = trust.server(cfg)
                    srv.key_id = cfg["server_key"]
                    srv.signer = trust.secret(srv.key_id)
                    machines.audit(c, "controller listening")
                self.server = srv
                self.thread = threading.Thread(
                    target=srv.serve_forever, args=(0.15,), daemon=True
                )
                self.thread.start()
            except BaseException:
                srv.server_close()
                raise
            return self.describe()

    def describe(self):
        with self.lock:
            return {
                "listening": bool(self.server),
                "address": self.server.server_address if self.server else None,
            }

    def close(self):
        with self.lock:
            if self.server:
                self.server.shutdown()
                self.server.server_close()
                self.server = None
                with store.db() as c:
                    machines.audit(c, "controller stopped")
