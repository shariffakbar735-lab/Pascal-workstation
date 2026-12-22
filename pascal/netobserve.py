"""Local, passive network observations. No route writes, probes or scans."""

import ipaddress as ip
import os
import re
import socket
import sys
import time
from pathlib import Path

import psutil

from . import host, lifecycle, permissions


def native(name, *args):
    executable = (
        str(Path(os.environ["SystemRoot"]) / "System32" / (name + ".exe"))
        if os.name == "nt"
        else name
    )
    return host.command([executable, *args], limit=131072)


def kind(name, addrs):
    if any(x["address"] == "127.0.0.1" for x in addrs):
        return "Loopback"
    if re.search("wi-?fi|wireless|wlan|^wl", name, re.I):
        return "Wireless (name)"
    if re.search(r"^eth|^en\d|ethernet", name, re.I):
        return "Ethernet (name)"
    if re.search("virtual|vpn|tunnel|^tun|^tap", name, re.I):
        return "Virtual (name)"
    return "Unknown"


def address(a):
    value = a.address.split("%")[0]
    v = ip.ip_address(value)
    net = None
    if a.netmask:
        try:
            mask = ip.ip_address(a.netmask)
            prefix = int(mask).bit_count()
            network = ip.ip_network(f"{value}/{prefix}", strict=False)
            if network.netmask == mask:
                net = str(network)
        except ValueError:
            pass
    return dict(address=str(v), family="IPv" + str(v.version), network=net)


def adapters(interface=""):
    stats = psutil.net_if_stats()
    try:
        io = psutil.net_io_counters(pernic=True)
    except (OSError, RuntimeError):
        io = {}
    rows = []
    for name, addrs in psutil.net_if_addrs().items():
        if interface and name != interface:
            continue
        stat = stats.get(name)
        nic = io.get(name)
        ips = [
            address(a) for a in addrs if a.family in (socket.AF_INET, socket.AF_INET6)
        ]
        mac = next((a.address for a in addrs if a.family == psutil.AF_LINK), None)
        rows.append(
            dict(
                interface=name,
                state=("Up" if stat.isup else "Down") if stat else "Unknown",
                type=kind(name, ips),
                mac=mac,
                addresses=ips,
                speed_Mbps=stat.speed or None if stat else None,
                received=nic.bytes_recv if nic else None,
                sent=nic.bytes_sent if nic else None,
            )
        )
    if interface and not rows:
        raise ValueError("Selected interface is unavailable. Refresh the list.")
    return rows[:128]


# Live samples belong only to the existing dispatched GUI run.
live_samples = {}


def interfaces(interface, samples):
    run_id = permissions.active_run.get()
    try:
        return _sample(interface, samples)
    finally:
        live_samples.pop(run_id, None)


def _sample(interface, samples):
    count = int(samples)
    series = []
    changes = []
    last = {}
    for n in range(count):
        if n:
            for _ in range(10):
                lifecycle.checkpoint()
                time.sleep(0.1)
        rows = adapters(interface if not n else "")
        if interface:
            rows = [r for r in rows if r["interface"] == interface]
        now = time.time()
        state = {r["interface"]: (r["state"], r["addresses"]) for r in rows}
        if n:
            for name in state.keys() | last.keys():
                if state.get(name) != last.get(name):
                    changes.append(
                        dict(
                            at=now,
                            interface=name,
                            before=last.get(name),
                            after=state.get(name),
                        )
                    )
        last = state
        series.append(
            dict(
                at=now,
                counters={r["interface"]: [r["received"], r["sent"]] for r in rows},
            )
        )
        if lifecycle.owner_session.get():
            live_samples[permissions.active_run.get()] = series[-1]
        lifecycle.progress(n + 1, count)
    return dict(
        rows=rows,
        samples=series,
        changes=changes[:128],
        note="Counters are received and sent bytes. Adapter type is inferred when only a name is available.",
    )


def subnet(address):
    addr = ip.ip_interface(address)
    n = addr.network
    first = next(n.hosts().__iter__())
    last = n.broadcast_address - int(n.version == 4 and n.prefixlen < 31)
    ident = addr.ip
    classification = next(
        (
            tag
            for flag, tag in [
                (ident.is_loopback, "Loopback"),
                (ident.is_multicast, "Multicast"),
                (ident.is_link_local, "Link-local"),
                (ident.is_unspecified, "Unspecified"),
                (ident.is_global, "Public"),
                (ident.is_private, "Private / special use"),
            ]
            if flag
        ),
        "Shared / special use",
    )
    return dict(
        address=str(ident),
        classification=classification,
        network=str(n),
        netmask=str(n.netmask),
        network_address=str(n.network_address),
        broadcast=str(n.broadcast_address) if n.version == 4 else None,
        first_host=str(first),
        last_host=str(last),
        usable_hosts=str(int(last) - int(first) + 1),
        interfaces=[
            r["interface"]
            for r in adapters()
            if any(x["address"] == str(ident) for x in r["addresses"])
        ],
    )


def sockets(interface="", protocol="All", search=""):
    local = (
        {x["address"] for r in adapters(interface) for x in r["addresses"]}
        if interface
        else set()
    )
    rows = []
    try:
        entries = psutil.net_connections(kind="inet")
    except (OSError, psutil.Error):
        return dict(
            unavailable="Socket enumeration unavailable with current OS permissions.",
            rows=[],
        )
    for c in entries:
        if not c.laddr or interface and c.laddr.ip.split("%")[0] not in local:
            continue
        transport = "TCP" if c.type == socket.SOCK_STREAM else "UDP"
        if protocol not in ("All", transport) and not (
            protocol == "Listening" and c.status == "LISTEN"
        ):
            continue
        try:
            proc = psutil.Process(c.pid).name() if c.pid else None
        except (OSError, psutil.Error):
            proc = None
        row = dict(
            protocol=transport,
            local=c.laddr.ip,
            port=c.laddr.port,
            peer=c.raddr.ip if c.raddr else None,
            remote_port=c.raddr.port if c.raddr else None,
            state=c.status,
            pid=c.pid,
            process=proc,
        )
        if search.casefold() in str(row).casefold():
            rows.append(row)
            if len(rows) == 500:
                break
    return dict(
        rows=rows,
        limited=len(rows) == 500,
        note="Observed OS sockets only. No port probes. Interface filters omit wildcard binds.",
    )


def parse_routes(text):
    rows = []
    for line in text.splitlines():
        parts = line.split()
        try:
            if len(parts) >= 5 and "." in parts[0]:
                dst, mask, gateway, interface, metric = parts[:5]
                network = ip.ip_network(dst + "/" + mask)
                ip.ip_address(interface)
            elif len(parts) >= 4 and ":" in parts[2]:
                interface, metric, dst, gateway = parts[:4]
                network = ip.ip_network(dst)
            elif (
                parts and (parts[0] == "default" or "/" in parts[0]) and "dev" in parts
            ):
                network = ip.ip_network(
                    "0.0.0.0/0" if parts[0] == "default" else parts[0]
                )
                interface = parts[parts.index("dev") + 1]
                gateway = parts[parts.index("via") + 1] if "via" in parts else "On-link"
                metric = parts[parts.index("metric") + 1] if "metric" in parts else None
            else:
                continue
            rows.append(
                dict(
                    network=str(network),
                    gateway=gateway,
                    interface=interface,
                    metric=int(metric) if metric else None,
                    type="Default"
                    if not network.prefixlen
                    else "Direct"
                    if gateway == "On-link"
                    else "Route",
                )
            )
        except (ValueError, IndexError):
            continue
    return rows[:500]


def routes():
    if sys.platform == "darwin":
        return dict(
            rows=[],
            unavailable="Structured route decoding needs Windows route print or Linux ip route.",
        )
    try:
        raw = (
            native("route", "print")
            if os.name == "nt"
            else native("ip", "route", "show")
        )
    except (ValueError, OSError):
        return dict(
            rows=[], unavailable="The OS routing command is unavailable or denied."
        )
    rows = parse_routes(raw)
    return dict(
        rows=rows,
        raw=raw[:32768],
        note="The longest matching prefix normally wins. Lower metrics help break ties. Default routes cover other destinations. OS policy can override selection.",
    )


def local_network(interface, network):
    net = ip.ip_network(network)
    if (
        not interface
        or not net.is_private
        or net.is_loopback
        or net.is_multicast
        or net.version != 4
        or net.prefixlen < 8
    ):
        raise ValueError("Select a private directly connected IPv4 subnet and adapter.")
    addresses = adapters(interface)[0]["addresses"]
    if not any(
        a["network"]
        and a["family"] == "IPv4"
        and net.subnet_of(ip.ip_network(a["network"]))
        for a in addresses
    ):
        raise ValueError("Network must belong to the selected interface.")
    return net


def neighbors(interface, network):
    net = local_network(interface, network)
    selected = adapters(interface)[0]
    try:
        if os.name == "nt":
            addr = next(
                x["address"]
                for x in selected["addresses"]
                if x["network"]
                and x["family"] == "IPv4"
                and net.subnet_of(ip.ip_network(x["network"]))
            )
            text = native("arp", "-a", "-N", addr)
        elif sys.platform.startswith("linux"):
            text = native("ip", "neigh", "show", "dev", interface)
        else:
            raise OSError()
    except (OSError, ValueError):
        return dict(rows=[], unavailable="No supported neighbor cache is accessible.")
    rows = []
    for line in text.splitlines():
        match = re.match(
            r"\s*([\d.]+)\s+.*?((?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2})\b", line, re.I
        )
        if not match:
            continue
        addr, mac = match.groups()
        v = ip.ip_address(addr)
        if (
            v not in net
            or v in (net.network_address, net.broadcast_address)
            or int(mac[:2], 16) & 1
        ):
            continue
        rows.append(
            dict(
                address=addr,
                mac=mac,
                hostname=None,
                method="Local neighbor cache",
                confidence="Observed mapping, current reachability unknown",
            )
        )
    return dict(
        rows=rows[:256],
        note="Passive cache only. Empty results do not establish absence. No probes or reverse queries sent.",
    )


def wifi_fields(raw):
    rows = []
    record = {}
    keys = {
        "name",
        "description",
        "state",
        "ssid",
        "bssid",
        "signal",
        "channel",
        "band",
        "radio type",
        "driver",
        "version",
        "vendor",
        "frequency",
        "physical address",
        "authentication",
        "receive rate (mbps)",
        "transmit rate (mbps)",
    }
    for line in raw.splitlines():
        name, sep, value = line.partition(":")
        key = re.sub(r"\s+\d+$", "", name.strip().lower())
        if not sep or key not in keys:
            continue
        if key in record and key in ("ssid", "name", "bssid", "driver"):
            rows.append(record)
            record = {"ssid": record.get("ssid")} if key == "bssid" else {}
        record[key] = value.strip()[:140]
    if record:
        rows.append(record)
    return rows[:100]


def wifi():
    if os.name != "nt":
        return dict(
            unavailable="Wi-Fi diagnostics currently use Windows WLAN.", rows=[]
        )
    data = {}
    for group, opts in [
        ("rows", ["interfaces"]),
        ("nearby", ["networks", "mode=bssid"]),
        ("drivers", ["drivers"]),
    ]:
        try:
            data[group] = wifi_fields(native("netsh", "wlan", "show", *opts))
        except (ValueError, OSError):
            data[group] = []
    if not data["rows"]:
        data["unavailable"] = (
            "No readable WLAN interface. Check Wi-Fi, location permission, WLAN service and OS language."
        )
    issues = []
    for row in data["rows"]:
        if row.get("state", "").lower() == "disconnected":
            issues.append(
                "Adapter is disconnected. Check the selected WLAN and radio state."
            )
        signal = re.fullmatch(r"(\d{1,3})%", row.get("signal", ""))
        if signal and int(signal[1]) < 40:
            issues.append(
                "Reported signal is below 40%. Check distance and interference."
            )
    data["observations"] = issues
    data["note"] = (
        "Only reported fields are shown. Check disconnection, low signal and adapter state. Nearby lists may be cached."
    )
    return data


def topology(interface, network):
    route = routes()
    observed = sockets(interface)
    cached = neighbors(interface, network)
    nodes = {}
    links = []

    def node(key, kind, info):
        if key not in nodes:
            nodes[key] = dict(id=key, kind=kind, details=info)
        else:
            nodes[key]["details"].update(info)

    def link(a, b, relation):
        if a != b and [a, b, relation] not in links:
            links.append([a, b, relation])

    local = adapters(interface)[0]
    node(interface, "Adapter", local)
    ips = {x["address"] for x in local["addresses"]}
    for r in route["rows"]:
        if r["interface"] in ips | {interface} and r["type"] == "Default":
            node(r["gateway"], "Gateway", r)
            link(interface, r["gateway"], "default route")
    for r in cached["rows"]:
        node(r["address"], "Neighbor", r)
        link(interface, r["address"], "cached")
    for r in observed["rows"]:
        if r["peer"]:
            node(r["peer"], "Peer", {"observed_socket": r})
            link(interface, r["peer"], "socket")
        if len(nodes) >= 300:
            break
    return dict(
        nodes=list(nodes.values()),
        links=links,
        limitations=[
            r["unavailable"] for r in (route, cached, observed) if "unavailable" in r
        ],
        note="Logical observations only. Physical paths and unobserved connections are unknown.",
    )
