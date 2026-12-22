"""Network Laboratory registry, scoped evidence and explicit knowledge publication."""

import ipaddress
import json
import os
import socket
import time

from . import (
    agents,
    documents,
    knowledge,
    lifecycle,
    packets,
    permissions,
    store,
    toolkit,
)
from . import netobserve as local
from . import netprobe as probe
from .engine import field as f
from .engine import tool

GROUP = "Network Laboratory"
HOST = f("host", "Host or IP", required=True)
IF = f(
    "interface",
    "Local interface",
    hint="Blank includes all adapters unless a specific adapter is required.",
)
NETWORK = f(
    "network",
    "Directly connected IPv4 network",
    required=True,
    hint="Use the local private CIDR shown in Interfaces.",
)
URL = f("url", "HTTP(S) endpoint", required=True)
TIMEOUT = f("timeout", "Timeout in seconds (1–15)", default="6")
REF = f("report", "Report run ID", required=True)
ACTIVE = {
    "lab.http",
    "lab.ping",
    "lab.bandwidth",
    "lab.capture",
    "lab.discovery",
    "lab.topology",
    "lab.publish",
}
AGENT = {"lab.interfaces", "lab.subnet", "lab.dns", "lab.tls"}
FIELD_LIMITS = {
    "samples": (1, 10),
    "timeout": (1, 15),
    "port": (1, 65535),
    "seconds": (1, 20),
    "count": (1, 8),
    "wait": (200, 2000),
}
SPECS = {
    "interfaces": (
        "Interface Monitor",
        "Sample traffic counters and track adapter changes.",
        [IF, f("samples", "One-second samples (1–10)", default="1")],
        local.interfaces,
    ),
    "subnet": (
        "IP and Subnet Manager",
        "Inspect IPv4 or IPv6 addressing and assigned interfaces.",
        [f("address", "IP address or CIDR", default="192.168.1.10/24", required=True)],
        local.subnet,
    ),
    "dns": (
        "DNS Diagnostics",
        "Query the system resolver or compare selected DNS servers.",
        [
            HOST,
            toolkit.choice(
                "record", "Record", ["A", "AAAA", "CNAME", "MX", "TXT", "NS", "PTR"]
            ),
            f(
                "servers",
                "Resolver IPs",
                hint="Blank uses system settings. Separate up to three addresses with commas.",
            ),
        ],
        probe.lookup,
    ),
    "sockets": (
        "Port and Socket Monitor",
        "Observe local TCP and UDP sockets without scanning.",
        [
            IF,
            toolkit.choice("protocol", "Show", ["All", "TCP", "UDP", "Listening"]),
            f("search", "Filter endpoints or process"),
        ],
        local.sockets,
    ),
    "capture": (
        "Packet Inspection",
        "Review a bounded header capture on one Windows Npcap adapter.",
        [
            IF,
            toolkit.choice("protocol", "Capture filter", ["All", "TCP", "UDP", "ICMP"]),
            f("peer", "Optional endpoint IP filter"),
            f("seconds", "Maximum seconds (1–20)", default="8"),
            f("limit", "Maximum packets (1–256)", default="60"),
        ],
        packets.capture,
    ),
    "http": (
        "HTTP Inspector",
        "Inspect a single request without following redirects. Response content is transient.",
        [x for x in toolkit.HTTP_FIELDS if x["key"] != "token"]
        + [TIMEOUT, f("limit", "Maximum response bytes (1–262144)", default="65536")],
        probe.request,
    ),
    "tls": (
        "TLS and Certificate Analyzer",
        "Verify hostname, chain and validity. Inspect the negotiated connection.",
        [HOST, f("port", "TLS port", default="443")],
        probe.tls,
    ),
    "routes": (
        "Routing Table",
        "Read the OS routing table and compare successive snapshots.",
        [],
        local.routes,
    ),
    "discovery": (
        "Local Network Discovery",
        "Read the selected interface's neighbor cache without probing hosts.",
        [IF, NETWORK],
        local.neighbors,
    ),
    "ping": (
        "Latency Monitor",
        "Send a bounded set of ICMP echo requests to one selected host.",
        [
            HOST,
            f("count", "Requests (1–8)", default="3"),
            f("wait", "Windows reply timeout in ms (200–2000)", default="1000"),
        ],
        probe.ping,
    ),
    "bandwidth": (
        "Bandwidth Test",
        "Measure one bounded HTTP(S) download from an endpoint you control.",
        [URL, TIMEOUT, f("limit", "Maximum bytes (1–4194304)", default="1048576")],
        probe.bandwidth,
    ),
    "wifi": (
        "Wi-Fi Diagnostics",
        "Inspect Windows WLAN state, visible networks and driver information.",
        [],
        local.wifi,
    ),
    "topology": (
        "Network Topology",
        "Relate local routes, cached neighbors and observed socket peers.",
        [IF, NETWORK],
        local.topology,
    ),
}


def read(c, rid):
    store.check_scope(c)
    row = c.execute(
        "SELECT sealed FROM network_reports WHERE run=? AND owner=? AND project=?",
        (rid, permissions.local_identity(), store.scope.get()),
    ).fetchone()
    if not row:
        raise PermissionError("Report unavailable in this workspace.")
    return agents.unseal(c, rid + "/network/" + store.scope.get(), row[0])


def destination(c, report, collection):
    value = read(c, report)
    k = knowledge._collection(c, collection)
    return (
        f"{value['operation']} · {report} → {k['name']} · {collection} r{k['revision']}"
    )


def policy(op, v, caller):
    if caller.kind not in permissions.DIRECT and not (
        caller.kind == "Agent" and op in AGENT
    ):
        raise PermissionError(
            "Use a direct local operator or an explicitly authorized inspection agent."
        )
    if op == "lab.publish":
        with store.db() as c:
            return destination(c, **v), set()
    if op in ("lab.history", "lab.report"):
        return "Local network reports", set()
    if op == "lab.capture" and caller.kind not in {"GUI", "CLI"}:
        raise PermissionError(
            "Use the visible laboratory or standalone CLI for capture."
        )
    for key, value in v.items():
        if key not in {"headers", "body", "query", "url"} and len(value) > 256:
            raise ValueError("Diagnostic parameter too long.")
        if key in FIELD_LIMITS:
            probe.number(value, *FIELD_LIMITS[key])
    if "limit" in v:
        probe.number(
            v["limit"],
            1,
            {"lab.capture": 256, "lab.http": 262144, "lab.bandwidth": 4194304}[op],
        )
    target = "Local workstation"
    if "host" in v:
        target = probe.hostname(v["host"])
    if op == "lab.dns":
        if v["record"] == "PTR":
            ipaddress.ip_address(v["host"])
        target += (
            " · "
            + v["record"]
            + " · "
            + ", ".join(x or "system" for x in probe.resolvers(v["servers"]))
        )
    if op == "lab.tls":
        target += " · " + v["port"]
    if op == "lab.subnet":
        target = str(ipaddress.ip_interface(v["address"]))
    if "interface" in v:
        if v["interface"]:
            local.adapters(v["interface"])
        target = v["interface"] or "All local adapters"
    if op == "lab.capture":
        if not v["interface"]:
            raise ValueError("Choose a specific adapter for capture.")
        if v["peer"]:
            ipaddress.ip_address(v["peer"])
        target += " · " + v["protocol"] + " headers"
    if "network" in v:
        target += " · " + str(local.local_network(v["interface"], v["network"]))
    extra = set()
    if op in {"lab.sockets", "lab.topology"}:
        extra.add("process.read")
    if op in {"lab.routes", "lab.wifi", "lab.ping", "lab.discovery", "lab.topology"}:
        extra.add("application.execute")
    if "url" in v:
        target = probe.origin(v["url"])
        if op == "lab.http":
            if any(
                len(v[k].encode()) > n
                for k, n in (("headers", 8192), ("query", 4096), ("body", 65536))
            ):
                raise ValueError("Request exceeds header, query or body limits.")
            if v["method"] not in ("GET", "HEAD"):
                extra.add("network.modify")
            target = v["method"] + " " + target
    return target, extra


def retain(report):
    if not store.prefs().get("history", True):
        return
    rid = report["run"]
    pid = store.scope.get()
    account = permissions.local_identity()
    if len(permissions._canonical(report)) > 524288:
        report = {
            **report,
            "measurements": {
                "limited": "Report exceeded 512 KiB. Only metadata retained."
            },
        }
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        sealed = agents.seal(c, rid + "/network/" + pid, report)
        c.execute(
            "INSERT INTO network_reports VALUES(?,?,?,?,?,?)",
            (rid, account, pid, report["time"], report["operation"], sealed),
        )
        c.execute(
            "DELETE FROM network_reports WHERE run IN (SELECT run FROM network_reports WHERE owner=? AND project=? ORDER BY stamp DESC LIMIT -1 OFFSET 80)",
            (account, pid),
        )


def perform(op, handler, values):
    rid = permissions.active_run.get()
    caller = permissions.active_caller.get()
    claim = permissions.agent_claim.get()
    if not rid or not caller:
        raise PermissionError("Dispatch through the shared engine.")
    target, extra = policy(op, values, caller)
    if op == "lab.http" and "network.modify" in extra:
        extra.add("system.modify")
    args = {
        k: v
        for k, v in values.items()
        if k not in {"headers", "body", "query", "search", "url"}
    }
    if "url" in values:
        args["origin"] = probe.origin(values["url"])
    with store.db() as c:
        run = lifecycle._get(c, rid)
    report = dict(
        time=time.time(),
        run=rid,
        operation=op,
        machine="Local workstation",
        hostname=socket.gethostname(),
        project=store.scope.get(),
        interface=values.get("interface") or None,
        target=target,
        parameters=args,
        operator=permissions.local_identity(),
        caller=caller.kind,
        agent=claim.aid if claim else None,
        task=claim.task if claim else None,
        approval=run["approval_id"],
        permissions=sorted(
            {"read"} | extra | ({"network.access"} if op != "lab.subnet" else set())
        ),
        outcome="completed",
        interpretation=None,
    )
    live = {}
    try:
        result = handler(**values)
        if op == "lab.http":
            live = {k: result.pop(k) for k in ("headers", "body")}
        if op == "lab.dns":
            live = {"responses": result["rows"]}
            result = {
                **result,
                "rows": [
                    {
                        k: v
                        for k, v in r.items()
                        if k not in {"response", "error"}
                        and not (values["record"] == "TXT" and k == "answers")
                    }
                    for r in result["rows"]
                ],
            }
        if result.get("unavailable"):
            report["outcome"] = "unavailable"
        elif result.get("verified") is False:
            report["outcome"] = "validation failed"
        report["measurements"] = result
        lifecycle.checkpoint()
    except Exception as exc:
        report.update(
            outcome="cancelled" if isinstance(exc, lifecycle.Cancelled) else "failed",
            error=type(exc).__name__,
        )
        retain(report)
        raise
    retain(report)
    return {"report": report, "live": {} if claim else live}


def register(key, spec):
    title, hint, fields, handler = spec
    op = "lab." + key

    @tool(
        op,
        title,
        GROUP,
        hint,
        fields,
        permission="review" if op in ACTIVE else "local",
        network=key != "subnet",
    )
    def diagnostic(**values):
        return perform(op, handler, values)


for key, spec in SPECS.items():
    register(key, spec)


@tool("lab.history", "Diagnostic history", GROUP, "Recent scoped network reports.")
def history():
    with store.db() as c:
        store.check_scope(c)
        rows = c.execute(
            "SELECT run,stamp,operation FROM network_reports WHERE owner=? AND project=? ORDER BY stamp DESC LIMIT 80",
            (permissions.local_identity(), store.scope.get()),
        )
        return dict(
            rows=[dict(r) for r in rows],
            capture_available=packets.available(),
            platform=os.name,
        )


@tool(
    "lab.report",
    "Inspect report",
    GROUP,
    "Open a saved report in the current workspace.",
    [REF],
)
def report(report):
    with store.db() as c:
        return read(c, report)


@tool(
    "lab.publish",
    "Add report to knowledge",
    GROUP,
    "Index an immutable diagnostic snapshot in a selected collection.",
    [REF, f("collection", "Collection ID", required=True)],
    permission="review",
)
def publish(report, collection):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        rid = permissions.active_run.get()
        run = lifecycle._get(c, rid)
        signed = permissions._load(c, permissions._key(c), run["approval_id"])
        if signed["execution_run_id"] != rid or signed["target"] != destination(
            c, report, collection
        ):
            raise PermissionError("Review the current collection and report.")
        value = read(c, report)
        if value["operation"] == "lab.capture":
            for row in value["measurements"].get("rows", []):
                row.pop("header", None)
        return index_snapshot(c, run, report, collection, value, "network")


def index_snapshot(c, run, report, collection, value, namespace):
    """Call only after revalidating source and destination in the write transaction."""
    name = value["operation"] + "-" + report + ".json"
    data = json.dumps(value, ensure_ascii=False, indent=2).encode()
    cfg = documents.options({})
    chunks = documents.chunks(data, "txt", cfg)
    sid, did = knowledge.identifier(), knowledge.identifier()
    now = time.time()
    digest = documents.fingerprint(data)
    lifecycle._stop(run)
    c.execute(
        """INSERT INTO kb_sources(id,collection,kind,name,location,options,status,created,indexed,synced,version,interval)
        VALUES(?,?,'Diagnostic',?,?,?,'indexed',?,?,?,1,0)""",
        (
            sid,
            collection,
            name,
            namespace + "/" + report,
            json.dumps(cfg),
            now,
            now,
            now,
        ),
    )
    c.execute(
        "INSERT INTO kb_source_versions VALUES(?,1,?,?,?)",
        (sid, now, digest, json.dumps(cfg)),
    )
    c.execute(
        "INSERT INTO kb_documents VALUES(?,?,?,?,?,?,?,1)",
        (did, sid, name, "txt", digest, int(now), len(data)),
    )
    c.executemany(
        "INSERT INTO kb_chunks VALUES(NULL,?,?,NULL,?,?,?,?,?)",
        [(knowledge.identifier(), did, *row, now) for row in chunks],
    )
    return dict(source=sid, collection=collection, report=report, chunks=len(chunks))
