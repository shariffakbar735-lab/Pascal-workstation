"""Single-target probes for the workstation. No redirects or TLS verification overrides."""

import http.client
import ipaddress
import json
import os
import re
import socket
import ssl
import statistics
import time
from urllib.parse import urlsplit

import dns.exception
import dns.resolver
from cryptography import x509
from cryptography.hazmat.primitives import hashes

from . import lifecycle, netobserve, toolkit


def number(value, low, high):
    if not re.fullmatch(r"[0-9]{1,8}", value) or not low <= int(value) <= high:
        raise ValueError(f"Choose an integer from {low} to {high}.")
    return int(value)


def hostname(value):
    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        if (
            not value
            or len(value) > 253
            or not all(
                re.fullmatch(r"[A-Za-z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?", s)
                for s in value.rstrip(".").split(".")
            )
        ):
            raise ValueError("Enter a single DNS name or IP address.")
    else:
        if (
            "%" in value
            or address.is_multicast
            or address.is_unspecified
            or str(address) == "255.255.255.255"
        ):
            raise ValueError("Choose a single unicast target.")
    return value


def origin(url):
    p = urlsplit(url)
    if (
        p.scheme not in {"http", "https"}
        or not p.hostname
        or p.username is not None
        or p.fragment
        or "\\" in url
        or re.search(r"[\x00-\x20]", url)
        or len(url) > 4096
    ):
        raise ValueError(
            "Use one HTTP(S) URL without credentials, spaces or fragments."
        )
    hostname(p.hostname)
    if p.port == 0:
        raise ValueError("Invalid HTTP port.")
    return p.scheme + "://" + p.netloc


def resolvers(servers):
    if not servers.strip():
        return [None]
    items = [str(ipaddress.ip_address(hostname(s.strip()))) for s in servers.split(",")]
    if len(items) > 3:
        raise ValueError("Compare up to three resolver IP addresses.")
    return list(dict.fromkeys(items))


def lookup(host, record, servers):
    name = ipaddress.ip_address(host).reverse_pointer if record == "PTR" else host
    rows = []
    for server in resolvers(servers):
        lifecycle.checkpoint()
        start = time.monotonic()
        row = dict(
            server=server or "OS configured", status="Answer", answers=[], ttl=None
        )
        try:
            resolver = dns.resolver.Resolver(configure=server is None)
            if server:
                resolver.nameservers = [server]
            result = resolver.resolve(
                name, record, lifetime=lifecycle.remaining(4), search=False
            )
            row.update(
                answers=[r.to_text()[:1024] for r in result][:48],
                ttl=result.rrset.ttl,
                responder=str(result.nameserver),
                response=result.response.to_text()[:8192],
            )
        except (dns.exception.DNSException, OSError) as exc:
            row.update(status=type(exc).__name__, error=str(exc)[:600])
            if isinstance(exc, dns.resolver.NXDOMAIN):
                row["response"] = [
                    a.to_text()[:2048] for a in exc.kwargs.get("responses", {}).values()
                ][:2]
        row["ms"] = round((time.monotonic() - start) * 1000, 2)
        rows.append(row)
    return dict(
        query=name,
        record=record,
        rows=rows,
        agree=len({(r["status"], tuple(sorted(r["answers"]))) for r in rows}) == 1
        if len(rows) > 1
        else None,
    )


def cert_info(raw):
    leaf = x509.load_der_x509_certificate(raw)
    try:
        san = leaf.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
        names = [
            str(v.value) for v in san if isinstance(v, (x509.DNSName, x509.IPAddress))
        ][:100]
    except x509.ExtensionNotFound:
        names = []
    return dict(
        subject=leaf.subject.rfc4514_string(),
        issuer=leaf.issuer.rfc4514_string(),
        valid_from=leaf.not_valid_before_utc.isoformat(),
        valid_to=leaf.not_valid_after_utc.isoformat(),
        SAN=names,
        sha256=leaf.fingerprint(hashes.SHA256()).hex(),
    )


def negotiated(sock):
    chain = getattr(sock, "get_verified_chain", None)
    return dict(
        verified=True,
        protocol=sock.version(),
        cipher=sock.cipher()[0],
        certificate=cert_info(sock.getpeercert(binary_form=True)),
        chain=[cert_info(x) for x in chain()[:8]] if chain else None,
        chain_note=None
        if chain
        else "Only leaf details available in this Python TLS runtime.",
    )


def tls(host, port):
    try:
        with socket.create_connection(
            (host, int(port)), timeout=lifecycle.remaining(6)
        ) as raw:
            with ssl.create_default_context().wrap_socket(
                raw, server_hostname=host
            ) as sock:
                return negotiated(sock)
    except ssl.SSLCertVerificationError as exc:
        return dict(
            verified=False,
            error=exc.verify_message,
            verify_code=exc.verify_code,
            diagnosis={
                10: "Expired",
                9: "Not yet valid",
                62: "Hostname mismatch",
                64: "IP mismatch",
                18: "Self-signed",
                20: "Missing issuer",
            }.get(exc.verify_code, "Validation failed"),
        )


def request(
    url,
    timeout,
    limit,
    method="GET",
    query="",
    headers="",
    body="",
    measure=False,
    inspect_head=None,
):
    origin(url)
    seconds = int(timeout)
    cap = int(limit)
    if any(
        len(x.encode()) > n for x, n in [(headers, 8192), (query, 4096), (body, 65536)]
    ):
        raise ValueError("Request exceeds header, query or body limits.")
    req = toolkit.http_request(method, url, query, headers, "", body)
    for k, v in req.header_items():
        if (
            not re.fullmatch("[a-zA-Z0-9-]{1,80}", k)
            or k.lower()
            in {
                "host",
                "connection",
                "upgrade",
                "proxy-authorization",
                "transfer-encoding",
                "content-length",
            }
            or "\r" in v
            or "\n" in v
        ):
            raise ValueError("Remove routing or framing headers.")
    p = urlsplit(req.full_url)
    secure = p.scheme == "https"
    cls = http.client.HTTPSConnection if secure else http.client.HTTPConnection
    start = time.monotonic()
    options = {"context": ssl.create_default_context()} if secure else {}
    conn = cls(p.hostname, p.port, timeout=lifecycle.remaining(seconds), **options)
    try:
        conn.connect()
        peer = negotiated(conn.sock) if secure else None
        channel = conn.sock
        channel.settimeout(lifecycle.remaining(seconds))
        conn.request(
            method, req.selector or "/", body=req.data, headers=dict(req.header_items())
        )
        response = conn.getresponse()
        first = time.monotonic()
        if inspect_head and method == "HEAD":
            lifecycle.checkpoint()
            return inspect_head(response.status, response.getheaders(), peer)
        raw = bytearray()
        while len(raw) <= cap:
            lifecycle.checkpoint()
            remain = seconds - (time.monotonic() - start)
            if remain <= 0:
                raise TimeoutError("Response time limit reached.")
            if channel.fileno() >= 0:
                channel.settimeout(lifecycle.remaining(remain))
            part = response.read1(min(16384, cap + 1 - len(raw)))
            if not part:
                break
            raw.extend(part)
            if measure:
                lifecycle.progress(min(cap, len(raw)), cap, "bytes")
        elapsed = time.monotonic() - start
        result = dict(
            status=response.status,
            elapsed_ms=round(elapsed * 1000, 2),
            headers_ms=round((first - start) * 1000, 2),
            bytes=min(len(raw), cap),
            truncated=len(raw) > cap,
            tls=peer,
        )
        if measure:
            result.update(
                download_Mbps=round(
                    8 * result["bytes"] / max(elapsed, 0.000001) / 1e6, 4
                )
                if 200 <= response.status < 300
                else None,
                note="One bounded download including connection setup. Measures this request, not link capacity.",
            )
        else:
            text = raw[:cap].decode("utf8", "replace")
            try:
                value = json.loads(text, parse_constant=lambda x: None)
                text = json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)
            except (ValueError, RecursionError):
                pass
            result.update(
                body=text[:262144],
                headers=[
                    [
                        k,
                        v
                        if k.lower()
                        in {
                            "content-type",
                            "date",
                            "server",
                            "content-length",
                            "cache-control",
                            "content-encoding",
                            "last-modified",
                        }
                        else "[redacted]",
                    ]
                    for k, v in response.getheaders()
                ][:80],
            )
        return result
    finally:
        conn.close()


def bandwidth(url, timeout, limit):
    return request(url, timeout, limit, measure=True)


def ping(host, count, wait):
    values = []
    rows = []
    count = int(count)
    for index in range(count):
        lifecycle.checkpoint()
        args = (
            ["-n", "1", "-w", wait, host]
            if os.name == "nt"
            else ["-n", "-c", "1", "-W", "1", host]
        )
        try:
            raw = netobserve.native("ping", *args)
        except OSError:
            return dict(unavailable="System ping is unavailable.", rows=rows)
        except ValueError as exc:
            raw = str(exc)
        match = re.search(
            r"(?:time|temps|zeit)\s*([=<])\s*(\d+(?:\.\d+)?)\s*ms", raw, re.I
        )
        ms = float(match[2]) if match and match[1] == "=" else None
        if ms is not None:
            values.append(ms)
        rows.append(
            dict(
                sample=index + 1,
                ms=ms,
                below_ms=float(match[2]) if match and ms is None else None,
                reply=bool(match),
                output=raw[:650],
            )
        )
        lifecycle.progress(index + 1, count)
        if index + 1 < count:
            time.sleep(0.25)
    recognized = all(
        r["reply"]
        or re.search("timed out|100% (?:packet )?loss|unreachable", r["output"], re.I)
        for r in rows
    )
    jitter = [abs(a - b) for a, b in zip(values, values[1:])]
    return dict(
        rows=rows,
        loss_percent=round(100 * sum(not r["reply"] for r in rows) / count, 2)
        if recognized
        else None,
        mean_ms=round(statistics.mean(values), 3) if values else None,
        jitter_ms=round(statistics.mean(jitter), 3) if jitter else None,
        note="Jitter is the mean absolute difference of numeric samples. Sub-millisecond bounds are not exact values. Unrecognized output has unknown loss.",
    )
