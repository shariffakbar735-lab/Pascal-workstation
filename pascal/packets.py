"""Opt-in Windows Npcap metadata capture. No payload storage or transmit API."""

import base64
import ctypes as ct
import ipaddress
import os
import struct
import threading
import time
import uuid
from pathlib import Path

from . import lifecycle, netobserve, permissions, store

active = {}
lock = threading.Lock()
driver = Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32/Npcap/wpcap.dll"


def available():
    return os.name == "nt" and driver.is_file()


def decode(frame, stamp, original):
    if len(frame) < 34:
        return None
    eth = frame[12:14]
    if eth == b"\x08\x00" and frame[14] >> 4 == 4:
        a, b, proto, ttl, offset = (
            26,
            30,
            frame[23],
            frame[22],
            14 + (frame[14] & 15) * 4,
        )
        end = 34
        if offset < 34:
            return None
        fragment = int.from_bytes(frame[20:22], "big") & 8191
    elif eth == b"\x86\xdd" and len(frame) >= 54 and frame[14] >> 4 == 6:
        a, b, proto, ttl, offset = 22, 38, frame[20], frame[21], 54
        end = 54
        fragment = 0
    else:
        return None
    ports = (None, None)
    if not fragment and proto in (6, 17) and len(frame) >= offset + 4:
        ports = struct.unpack_from("!HH", frame, offset)
    return dict(
        timestamp=stamp,
        source=str(ipaddress.ip_address(frame[a:b])),
        destination=str(ipaddress.ip_address(frame[b:end])),
        protocol={1: "ICMP", 6: "TCP", 17: "UDP", 58: "ICMPv6"}.get(proto, str(proto)),
        length=original,
        ttl_or_hops=ttl,
        source_port=ports[0],
        destination_port=ports[1],
        header=base64.b64encode(frame[:end]).decode(),
    )


def pcap(rows):
    data = bytearray(struct.pack("<IHHIIII", 0xA1B2C3D4, 2, 4, 0, 0, 54, 1))
    for r in rows[:256]:
        raw = base64.b64decode(r["header"], validate=True)
        stamp = r["timestamp"]
        summary = decode(raw, stamp, r["length"])
        if not summary or summary["header"] != r["header"]:
            raise ValueError("Invalid packet record.")
        data.extend(
            struct.pack(
                "<IIII", int(stamp), int(stamp % 1 * 1e6), len(raw), r["length"]
            )
        )
        data.extend(raw)
    return bytes(data)


class Header(ct.Structure):
    _fields_ = [
        ("seconds", ct.c_long),
        ("micros", ct.c_long),
        ("captured", ct.c_uint32),
        ("length", ct.c_uint32),
    ]


class Program(ct.Structure):
    _fields_ = [("length", ct.c_uint), ("instructions", ct.c_void_p)]


class Reader:
    def __init__(self, interface, protocol):
        luid = ct.c_uint64()
        guid = (ct.c_ubyte * 16)()
        api = ct.windll.iphlpapi
        if api.ConvertInterfaceAliasToLuid(
            ct.c_wchar_p(interface), ct.byref(luid)
        ) or api.ConvertInterfaceLuidToGuid(ct.byref(luid), ct.byref(guid)):
            raise OSError("Unavailable adapter")
        device = (
            "\\Device\\NPF_{" + str(uuid.UUID(bytes_le=bytes(guid))).upper() + "}"
        ).encode()
        lib = self.lib = ct.CDLL(str(driver))
        ptr = ct.c_void_p
        text = ct.c_char_p
        lib.pcap_open_live.argtypes = [text, ct.c_int, ct.c_int, ct.c_int, text]
        lib.pcap_open_live.restype = ptr
        lib.pcap_close.argtypes = [ptr]
        lib.pcap_close.restype = None
        lib.pcap_datalink.argtypes = [ptr]
        lib.pcap_setnonblock.argtypes = [ptr, ct.c_int, text]
        lib.pcap_next_ex.argtypes = [
            ptr,
            ct.POINTER(ct.POINTER(Header)),
            ct.POINTER(ptr),
        ]
        lib.pcap_compile.argtypes = [
            ptr,
            ct.POINTER(Program),
            text,
            ct.c_int,
            ct.c_uint32,
        ]
        lib.pcap_setfilter.argtypes = [ptr, ct.POINTER(Program)]
        lib.pcap_freecode.argtypes = [ct.POINTER(Program)]
        lib.pcap_freecode.restype = None
        error = ct.create_string_buffer(256)
        h = self.handle = lib.pcap_open_live(device, 96, 0, 100, error)
        if not h:
            raise OSError("Driver denied capture")
        try:
            if lib.pcap_datalink(h) != 1 or lib.pcap_setnonblock(h, 1, error) != 0:
                raise OSError("Unsupported link")
            program = Program()
            expression = {
                "All": b"ip or ip6",
                "TCP": b"tcp",
                "UDP": b"udp",
                "ICMP": b"icmp or icmp6",
            }[protocol]
            if lib.pcap_compile(h, ct.byref(program), expression, 1, 0xFFFFFFFF):
                raise OSError("Unsupported capture filter")
            try:
                if lib.pcap_setfilter(h, ct.byref(program)):
                    raise OSError("Cannot filter")
            finally:
                lib.pcap_freecode(ct.byref(program))
        except BaseException:
            self.close()
            raise

    def close(self):
        self.lib.pcap_close(self.handle)

    def poll(self):
        meta = ct.POINTER(Header)()
        data = ct.c_void_p()
        n = self.lib.pcap_next_ex(self.handle, ct.byref(meta), ct.byref(data))
        if n < 0:
            raise OSError("Capture interrupted")
        if n == 1 and meta and data:
            h = meta.contents
            return decode(
                ct.string_at(data, min(h.captured, 96)),
                h.seconds + h.micros / 1e6,
                h.length,
            )


def control(session, rid, command):
    with lock:
        state = active.get(rid)
        if not state:
            return {"state": "inactive"}
        if (
            not session
            or state["session"] != session
            or state["project"] != store.scope.get()
        ):
            raise PermissionError("Capture belongs to another session.")
        if command in {"pause", "resume", "stop"} and state["mode"] != "stop":
            state["mode"] = command
        state["seen"] = time.monotonic()
        return {"state": state["mode"], "count": state["count"]}


def capture(interface, protocol, seconds, limit, peer):
    if not available():
        return dict(
            rows=[],
            unavailable="Packet capture requires an existing Windows Npcap installation and OS access. No driver was installed.",
        )
    netobserve.adapters(interface)
    rid = permissions.active_run.get()
    session = lifecycle.owner_session.get()
    start = time.monotonic()
    state = dict(
        session=session, project=store.scope.get(), seen=start, mode="resume", count=0
    )
    rows = []
    with lock:
        if active:
            raise ValueError("Another capture is active in this process.")
        active[rid] = state
    handle = None
    try:
        while time.monotonic() - start < int(seconds) and len(rows) < int(limit):
            lifecycle.checkpoint()
            permissions.check_access({"network.access"})
            with lock:
                mode = state["mode"]
                if mode == "stop" or session and time.monotonic() - state["seen"] > 3:
                    break
            if mode == "pause":
                if handle:
                    handle.close()
                    handle = None
                time.sleep(0.1)
                continue
            if not handle:
                handle = Reader(interface, protocol)
            entry = handle.poll()
            if entry and (not peer or peer in (entry["source"], entry["destination"])):
                rows.append(entry)
                state["count"] = len(rows)
                lifecycle.progress(len(rows), int(limit))
            else:
                time.sleep(0.025)
        return dict(
            rows=rows,
            note="Non-promiscuous sampled headers. Only Ethernet and fixed IP headers are exported to PCAP. Pausing closes the adapter and does not extend the duration.",
        )
    except OSError:
        return dict(
            rows=rows,
            unavailable="Check Windows capture permission, Npcap and Ethernet-compatible adapter support.",
        )
    finally:
        if handle:
            handle.close()
        with lock:
            active.pop(rid, None)
