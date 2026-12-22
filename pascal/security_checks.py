"""One authorized HEAD response, passive Phase 7 correlation and local baseline checks."""

import hashlib
import json
import os
import re
import socket
import ssl
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from . import host, lab, lifecycle, netprobe, permissions, store, toolkit

WEB_SLOT = threading.BoundedSemaphore(1)


def site(url):
    origin = netprobe.origin(url)
    if "?" in url or "#" in url or len(url) > 512:
        raise ValueError(
            "Use a short public URL without credentials, query or fragment."
        )
    parts = urlsplit(url).path.strip("/").split("/")
    if len(parts) > 8 or any(
        not re.fullmatch(r"[\w.~-]{0,48}", p, re.ASCII) or p in {".", ".."}
        for p in parts
    ):
        raise ValueError(
            "Choose a simple public page path without secrets or encoded components."
        )
    return origin


def tls(find, data, component):
    if not data:
        return {}
    if data.get("verified") is False:
        find(
            "trust",
            "TLS validation failed",
            "High",
            {"verify_code": data.get("verify_code")},
            "Check the hostname, issuer, dates and local trust store. Maintain certificate verification.",
            component,
        )
        return {"verified": False, "verify_code": data.get("verify_code")}
    cert = data.get("certificate") or {}
    expiry = cert.get("valid_to")
    if (
        expiry
        and (datetime.fromisoformat(expiry) - datetime.now(timezone.utc)).days < 30
    ):
        find(
            "renew",
            "Certificate expires within 30 days or has expired",
            "Medium",
            expiry,
            "Check current certificate and schedule renewal.",
            component,
        )
    if data.get("protocol") in {"TLSv1", "TLSv1.1", "SSLv3"}:
        find(
            "protocol",
            "Legacy TLS protocol observed",
            "Medium",
            data["protocol"],
            "Check client compatibility and retire legacy protocols.",
            component,
        )
    return dict(
        verified=data.get("verified"),
        protocol=data.get("protocol"),
        cipher=data.get("cipher"),
        leaf={k: cert.get(k) for k in ("sha256", "valid_from", "valid_to")},
    )


def web(find, live, url):
    origin = site(url)
    secure = origin.startswith("https:")

    def summarize(status, headers, peer):
        values = {k.lower(): v.strip().lower() for k, v in headers}
        info = dict(
            status=status,
            tls=tls(find, peer, origin),
            cookies=[],
            headers={},
            method="One HEAD, no redirects or credentials. GET behavior, other paths and cipher support are unknown.",
        )
        if peer:
            live["certificate"] = peer.get("certificate")
        if not secure:
            find(
                "transport",
                "Plain HTTP response",
                "Medium",
                status,
                "Use HTTPS and check HTTP to HTTPS redirection.",
                potential=True,
            )
        for item in toolkit.headers_inspect(
            "\n".join(k + ": " + v for k, v in values.items())
        ):
            key = item["header"]
            if not secure and key == "strict-transport-security":
                continue
            v = values.get(key, "")
            check = bool(v)
            if key == "strict-transport-security":
                check = bool(
                    re.search(r"(?:^|;)\s*max-age\s*=\s*[1-9]\d*(?:\s*;|$)", v)
                )
            if key == "x-content-type-options":
                check = v == "nosniff"
            info["headers"][key] = "Observed" if check else "Missing or ineffective"
            if not check:
                find(
                    key,
                    "Review " + key,
                    "Low",
                    info["headers"][key],
                    item["guidance"],
                    potential=True,
                )
        for key, value in headers:
            if key.lower() == "set-cookie":
                attributes = {
                    x.partition("=")[0].strip().lower(): x.partition("=")[2]
                    .strip()
                    .lower()
                    for x in value.split(";")[1:]
                }
                info["cookies"].append(
                    dict(
                        secure="secure" in attributes,
                        http_only="httponly" in attributes,
                        same_site=attributes.get("samesite")
                        if attributes.get("samesite") in {"lax", "strict", "none"}
                        else None,
                    )
                )
        weak = [i + 1 for i, x in enumerate(info["cookies"]) if not all(x.values())]
        if weak:
            find(
                "cookie",
                "Review cookie attributes",
                "Medium",
                {"cookie_numbers": weak},
                "Check cookie purpose. For sessions use Secure, HttpOnly and an appropriate SameSite policy.",
                potential=True,
            )
        cors = values.get("access-control-allow-origin")
        info["cors"] = {
            "origin": "wildcard"
            if cors == "*"
            else "null"
            if cors == "null"
            else "specific"
            if cors
            else "absent",
            "credentials": values.get("access-control-allow-credentials") == "true",
        }
        if cors in {"*", "null"}:
            find(
                "cors",
                "Broad or null CORS policy",
                "Low",
                info["cors"],
                "Check whether the response is intentionally public. Limit confidential data to trusted origins. A wildcard alone does not grant credentialed access.",
                potential=True,
            )
        info["metadata_headers"] = [
            k for k in ("server", "x-powered-by", "via") if k in values
        ]
        if 300 <= status < 400 and "location" in values:
            location = urlsplit(
                urljoin(url, next(v for k, v in headers if k.lower() == "location"))
            )
            info["redirect"] = dict(
                same_origin=(location.scheme + "://" + location.netloc).lower()
                == origin.lower(),
                https=location.scheme == "https",
                followed=False,
            )
            if secure and location.scheme == "http":
                find(
                    "downgrade",
                    "Redirect points to HTTP",
                    "Medium",
                    status,
                    "Keep redirects on verified HTTPS origins.",
                )
        return info

    if not WEB_SLOT.acquire(False):
        raise ValueError("A web review is already active in this process.")
    try:
        return netprobe.request(url, "6", "0", "HEAD", inspect_head=summarize)
    except ssl.SSLCertVerificationError as e:
        return {
            "tls": tls(find, dict(verified=False, verify_code=e.verify_code), origin),
            "coverage": "No HTTP response inspected.",
        }
    finally:
        WEB_SLOT.release()


def sources(value):
    ids = value.replace(",", " ").split()
    if not 1 <= len(ids) <= 10 or len(ids) != len(set(ids)):
        raise ValueError("Select one to ten distinct Network Laboratory report IDs.")
    with store.db() as c:
        reports = [lab.read(c, i) for i in ids]
    if any(
        r["hostname"] != socket.gethostname()
        or r["operation"]
        not in {
            "lab.interfaces",
            "lab.sockets",
            "lab.routes",
            "lab.discovery",
            "lab.dns",
            "lab.tls",
            "lab.http",
            "lab.wifi",
            "lab.topology",
        }
        for r in reports
    ):
        raise PermissionError("Select supported reports for this workstation.")
    return reports


def network_scope(reports):
    # Do not silently pair distinct sampled hosts, adapters, DNS types or filters.
    targets = [(r["operation"], r["target"], r["parameters"]) for r in sources(reports)]
    return hashlib.sha256(permissions._canonical(targets)).hexdigest()[:16]


def network(find, live, reports):
    items = []
    links = {}
    for r in sources(reports):
        lifecycle.checkpoint()
        data = r.get("measurements") or {}
        op = r["operation"]
        rows = data.get("rows", [])
        item = dict(
            source=r["run"],
            operation=op,
            time=r["time"],
            outcome=r["outcome"],
            observations=len(rows),
        )
        items.append(item)
        if op == "lab.sockets":
            listeners = [
                {k: x.get(k) for k in ("protocol", "local", "port")}
                for x in rows
                if x.get("state") == "LISTEN"
                or x.get("protocol") == "UDP"
                and not x.get("peer")
            ]
            exposed = [x for x in listeners if x["local"] in {"0.0.0.0", "::"}]
            if exposed:
                find(
                    "bind",
                    "Wildcard service bindings",
                    "Low",
                    exposed[:32],
                    "Verify service need, actual reachability and inbound firewall scope. Prefer loopback for local services.",
                    r["run"],
                    potential=True,
                )
            item.update(listeners=listeners[:100], wildcards=len(exposed))
        elif op == "lab.discovery":
            item["cached_devices"] = [x["address"] for x in rows]
        elif op == "lab.interfaces":
            item["adapters"] = [
                dict(state=x.get("state"), addresses=x.get("addresses")) for x in rows
            ]
            if data.get("changes"):
                find(
                    "adapter",
                    "Adapter state changed",
                    "Informational",
                    len(data["changes"]),
                    "Correlate adapter changes with planned VPN or network activity.",
                    r["run"],
                )
        elif op == "lab.routes":
            item["default_gateways"] = [
                x["gateway"] for x in rows if x.get("type") == "Default"
            ]
            item["routes_sha256"] = hashlib.sha256(
                permissions._canonical(rows)
            ).hexdigest()
        elif op == "lab.dns":
            item["agree"] = data.get("agree")
            item["resolvers"] = [x.get("responder") for x in rows]
            if item["agree"] is False:
                find(
                    "dns",
                    "Resolver responses differ",
                    "Low",
                    item["resolvers"],
                    "Check intended split DNS and resolver policies. Load balancing and caching can also explain this.",
                    r["run"],
                    potential=True,
                )
        elif op == "lab.wifi":
            if any(
                x.get("authentication", "").lower() in {"open", "wep"} for x in rows
            ):
                find(
                    "wifi",
                    "Open or legacy wireless authentication reported",
                    "Medium",
                    "Open / WEP",
                    "Confirm the connected network. Prefer current protected WLAN profiles.",
                    r["run"],
                    potential=True,
                )
        elif op == "lab.topology":
            item.update(
                nodes=len(data.get("nodes", [])),
                relationships=len(data.get("links", [])),
            )
        else:
            item["tls"] = tls(
                find, data if op == "lab.tls" else data.get("tls"), r["run"]
            )
    cache = {a for i in items for a in i.get("cached_devices", [])}
    links["default_gateways_in_cache"] = sorted(
        cache & {a for i in items for a in i.get("default_gateways", [])}
    )
    addresses = {
        a["address"]
        for i in items
        for x in i.get("adapters", [])
        for a in x["addresses"] or []
    }
    links["listeners_on_observed_addresses"] = [
        s for i in items for s in i.get("listeners", []) if s["local"] in addresses
    ]
    return dict(
        sources=items,
        correlation=links,
        coverage="Selected snapshots only. Times and filters can differ. No scanning, DNSSEC validation or remote reachability test.",
    )


# Fixed code with no interpolated paths, commands or user data. Only aggregates leave PowerShell.
WINDOWS = r"""
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$r=@{}
try {$r.firewall=@(Get-NetFirewallProfile -PolicyStore ActiveStore | ForEach-Object { @{profile=$_.Name;enabled=[string]$_.Enabled} })} catch {}
try {$r.inbound_allow=@(Get-NetFirewallRule -PolicyStore ActiveStore -Enabled True -Direction Inbound -Action Allow).Count} catch {}
try {$r.startup=@(Get-CimInstance Win32_StartupCommand).Count} catch {}
try {$r.automatic_services=@(Get-Service | Where-Object StartType -eq Automatic).Count} catch {}
try {$r.running_services=@(Get-Service | Where-Object Status -eq Running).Count} catch {}
try {$u=@(Get-LocalUser | Where-Object Enabled);$r.enabled_accounts=$u.Count;$r.no_requirement_count=@($u | Where-Object {-not $_.PasswordRequired}).Count} catch {}
try {$r.uac=(Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System').EnableLUA} catch {}
try {$r.realtime=(Get-MpComputerStatus).RealTimeProtectionEnabled} catch {}
try {$r.public_write=@((Get-Acl -LiteralPath $env:ProgramFiles).GetAccessRules($true,$true,[Security.Principal.SecurityIdentifier]) | Where-Object { $_.IdentityReference.Value -in @('S-1-1-0','S-1-5-32-545') -and $_.AccessControlType -eq 'Allow' -and ($_.FileSystemRights -band 2) }).Count} catch {}
ConvertTo-Json -Compress -Depth 4 -InputObject $r
"""


def windows():
    if os.name != "nt":
        return {}
    system = Path(os.environ["SystemRoot"]) / "System32"
    shell = system / "WindowsPowerShell" / "v1.0"
    try:
        raw = host.command(
            [
                str(shell / "powershell.exe"),
                "-NoLogo",
                "-NonInteractive",
                "-NoProfile",
                "-Command",
                WINDOWS,
            ],
            cwd=system,
            env=dict(os.environ, PSModulePath=str(shell / "Modules")),
        )
        return json.loads(raw)
    except lifecycle.DeadlineExceeded:
        raise
    except (ValueError, OSError, subprocess.TimeoutExpired):
        return {}


def audit(find, live):
    config = windows()
    for p in config.get("firewall", []):
        if str(p["enabled"]).lower() in {"false", "0"}:
            find(
                "firewall",
                "Firewall profile disabled",
                "High",
                p,
                "Save current policy. Review managed exceptions and arrange recovery access before enabling the profile.",
                p["profile"],
            )
    if config.get("uac") == 0:
        find(
            "uac",
            "User Account Control disabled",
            "High",
            "EnableLUA = 0",
            "Review policy with the administrator. Restore the approved UAC baseline.",
        )
    if config.get("no_requirement_count"):
        find(
            "accounts",
            "Accounts without a password requirement",
            "Medium",
            config["no_requirement_count"],
            "Review local account requirements and alternative authentication. This does not establish a blank password.",
            potential=True,
        )
    if config.get("public_write"):
        find(
            "acl",
            "Broad allow entry for Program Files",
            "Medium",
            config["public_write"],
            "Inspect inherited and effective ACLs. Back up ACLs before correcting broad write grants.",
            potential=True,
        )
    if config.get("realtime") is False:
        find(
            "endpoint",
            "Defender real-time monitoring reported off",
            "Low",
            "RealTimeProtectionEnabled false",
            "Check whether another managed protection product is active.",
            potential=True,
        )
    expected = {
        "firewall",
        "inbound_allow",
        "startup",
        "automatic_services",
        "running_services",
        "enabled_accounts",
        "no_requirement_count",
        "uac",
        "public_write",
        "realtime",
    }
    return dict(
        settings=config,
        unavailable=sorted(expected - set(config)),
        coverage="Windows read-only aggregate inventory. Missing results are unknown. Correlate listeners through Network Assessment. No changes applied.",
    )
