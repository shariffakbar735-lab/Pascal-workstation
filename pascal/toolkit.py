import ast
import base64
import hashlib
import hmac
import html
import ipaddress
import json
import re
import secrets
import socket
import ssl
import time
from http.cookies import SimpleCookie
from urllib.error import HTTPError
from urllib.parse import parse_qsl, quote, unquote, urlencode, urlsplit, urlunsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

import dns.resolver
import regex

from . import lifecycle, projects
from .engine import field as f
from .engine import tool


def choice(key, label, choices):
    return f(key, label, "select", choices[0], choices)


TEXT = f("text", "Input text", "area")
ALGOS = ["sha256", "sha512", "sha1", "md5"]
ALGO = choice("algorithm", "Algorithm", ALGOS)
HOST = f("host", "Hostname", required=True)


@tool(
    "json.format",
    "JSON formatter",
    "Programming",
    "Validate, format or compact a JSON document.",
    [
        f("text", "JSON document", "area", '{"project":"PASCAL","local":true}'),
        choice("mode", "Format", ["Pretty", "Compact", "Sort keys"]),
    ],
    "text",
    automated=True,
)
def format_json(text, mode):
    obj = json.loads(
        text,
        parse_constant=lambda v: (_ for _ in ()).throw(
            ValueError(f"Invalid JSON value: {v}")
        ),
    )
    if mode == "Compact":
        return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=mode == "Sort keys")


@tool(
    "regex.test",
    "Regex tester",
    "Programming",
    "Find matches, capture groups and character offsets.",
    [
        f("pattern", "Pattern", default=r"\w+", required=True),
        TEXT,
        choice(
            "flags",
            "Flags",
            ["None", "Ignore case", "Multiline", "Dot matches newline"],
        ),
    ],
    "array",
    automated=True,
)
def regex_test(pattern, text, flags):
    flag = {
        "None": 0,
        "Ignore case": regex.I,
        "Multiline": regex.M,
        "Dot matches newline": regex.S,
    }[flags]
    from itertools import islice

    return [
        {"match": m[0], "start": m.start(), "end": m.end(), "groups": list(m.groups())}
        for m in islice(regex.finditer(pattern, text, flag, timeout=1), 1000)
    ]


@tool(
    "python.syntax",
    "Python syntax check",
    "Programming",
    "Parse Python source locally without executing it.",
    [TEXT],
    automated=True,
)
def syntax(text):
    tree = ast.parse(text)
    return {"valid": True, "statements": len(tree.body)}


@tool(
    "encoding.convert",
    "Text encoder",
    "Encoding",
    "Convert UTF-8 text to and from common encodings.",
    [
        choice("format", "Encoding", ["Base64", "URL", "HTML", "Hex", "Binary"]),
        choice("mode", "Operation", ["Encode", "Decode"]),
        TEXT,
    ],
    "text",
    automated=True,
)
def encoding(format, mode, text):
    raw = text.encode()
    if mode == "Encode":
        encoders = {
            "Base64": lambda: base64.b64encode(raw).decode(),
            "URL": lambda: quote(text, safe=""),
            "HTML": lambda: html.escape(text),
            "Hex": raw.hex,
            "Binary": lambda: " ".join(f"{b:08b}" for b in raw),
        }
        return encoders[format]()
    if format == "Base64":
        return base64.b64decode("".join(text.split()), validate=True).decode()
    if format == "Hex":
        return bytes.fromhex(text).decode()
    if format == "Binary":
        bits = "".join(text.split())
        if len(bits) % 8 or re.search("[^01]", bits):
            raise ValueError("Expected complete 8-bit binary bytes.")
        return bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8)).decode()
    return unquote(text, errors="strict") if format == "URL" else html.unescape(text)


@tool(
    "text.transform",
    "Text transformations",
    "Encoding",
    "Change case, trim whitespace or normalize line endings.",
    [
        choice(
            "mode",
            "Transformation",
            [
                "Uppercase",
                "Lowercase",
                "Trim lines",
                "Unix line endings",
                "Windows line endings",
            ],
        ),
        TEXT,
    ],
    "text",
    automated=True,
)
def transform(mode, text):
    if mode == "Uppercase":
        return text.upper()
    if mode == "Lowercase":
        return text.lower()
    if mode == "Trim lines":
        return "\n".join(line.strip() for line in text.splitlines())
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return (
        normalized if mode == "Unix line endings" else normalized.replace("\n", "\r\n")
    )


@tool(
    "hash.text",
    "Hash generator",
    "Cryptography",
    "Generate a message digest of UTF-8 text. MD5 and SHA-1 are for legacy checksums.",
    [ALGO, TEXT],
    "text",
    automated=True,
)
def hash_text(algorithm, text):
    return hashlib.new(algorithm, text.encode()).hexdigest()


@tool(
    "hmac.sign",
    "HMAC generator",
    "Cryptography",
    "Compute a keyed message authentication code.",
    [ALGO, f("key", "Secret key", "password", required=True), TEXT],
    "text",
)
def hmac_sign(algorithm, key, text):
    return hmac.new(key.encode(), text.encode(), algorithm).hexdigest()


@tool(
    "random.generate",
    "Secure random",
    "Cryptography",
    "Generate cryptographically random bytes as hexadecimal text.",
    [f("length", "Number of bytes", default="32")],
    "text",
    automated=True,
)
def random_value(length):
    n = int(length)
    if not 1 <= n <= 4096:
        raise ValueError("Choose between 1 and 4096 bytes.")
    return secrets.token_hex(n)


@tool(
    "password.inspect",
    "Password review",
    "Cryptography",
    "Inspect length and common patterns locally. This is a heuristic check.",
    [f("password", "Password", "password", required=True)],
)
def password_inspect(password):
    notes = []
    if len(password) < 15:
        notes.append("Consider a passphrase of at least 15 characters.")
    if len(set(password)) < 5 or any(
        w in password.lower() for w in ["password", "123456", "qwerty"]
    ):
        notes.append("Avoid predictable words and repeated characters.")
    return {
        "length": len(password),
        "observations": notes or ["No simple pattern flagged by these checks."],
    }


@tool(
    "jwt.decode",
    "JWT inspector",
    "Web Security",
    "Decode a token header and payload locally. Signature verification is a separate operation.",
    [f("text", "JWT", "area", required=True)],
)
def jwt_decode(text):
    parts = text.strip().split(".")
    if len(parts) != 3:
        raise ValueError("A signed JWT has three dot-separated segments.")
    decode = lambda s: json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))
    return {
        "header": decode(parts[0]),
        "payload": decode(parts[1]),
        "signature": "Unverified",
    }


@tool(
    "url.inspect",
    "URL inspector",
    "Web Security",
    "Inspect URL components and query parameters locally.",
    [f("url", "URL", required=True)],
    automated=True,
)
def inspect_url(url):
    p = urlsplit(url)
    return {
        "scheme": p.scheme,
        "host": p.hostname,
        "port": p.port,
        "path": p.path,
        "query": parse_qsl(p.query, keep_blank_values=True),
        "fragment": p.fragment,
    }


@tool(
    "cookie.inspect",
    "Cookie inspector",
    "Web Security",
    "Inspect pasted Set-Cookie attributes locally.",
    [TEXT],
    "array",
)
def cookie(text):
    c = SimpleCookie()
    c.load(text)
    if not c:
        raise ValueError(
            "Enter a Set-Cookie value such as session=example; HttpOnly; Secure."
        )
    return [
        {
            "name": k,
            "secure": bool(v["secure"]),
            "httpOnly": bool(v["httponly"]),
            "sameSite": v["samesite"] or "Unspecified",
            "path": v["path"],
        }
        for k, v in c.items()
    ]


@tool(
    "ip.calculate",
    "IP calculator",
    "IP Utilities",
    "Calculate IPv4 or IPv6 network boundaries from an address and CIDR prefix.",
    [f("address", "Address / CIDR", default="192.168.1.10/24", required=True)],
    automated=True,
)
def ip_calc(address):
    i = ipaddress.ip_interface(address)
    n = i.network
    return {
        "address": str(i.ip),
        "version": f"IPv{i.version}",
        "network": str(n),
        "netmask": str(n.netmask),
        "first": str(n.network_address),
        "last": str(n.broadcast_address),
        "addresses": str(n.num_addresses),
        "private": i.ip.is_private,
    }


@tool(
    "dns.lookup",
    "DNS lookup",
    "DNS",
    "Query the system's configured DNS resolver.",
    [HOST, choice("record", "Record type", ["A", "AAAA", "MX", "TXT", "NS", "CNAME"])],
    network=True,
)
def dns_lookup(host, record):
    answer = dns.resolver.resolve(host, record, lifetime=lifecycle.remaining(5))
    return {
        "hostname": host,
        "record": record,
        "ttl": answer.rrset.ttl,
        "answers": [r.to_text() for r in answer],
    }


@tool(
    "tls.inspect",
    "Certificate inspector",
    "Network Security",
    "Inspect the verified TLS certificate of an HTTPS host.",
    [HOST],
    network=True,
)
def tls_inspect(host):
    with socket.create_connection((host, 443), timeout=lifecycle.remaining(6)) as tcp:
        with ssl.create_default_context().wrap_socket(tcp, server_hostname=host) as tls:
            return {
                "protocol": tls.version(),
                "cipher": tls.cipher()[0],
                "certificate": tls.getpeercert(),
            }


@tool(
    "headers.inspect",
    "Security header review",
    "Network Security",
    "Review pasted HTTP response headers and recommendations offline.",
    [f("text", "Response headers", "area", required=True)],
    "array",
    automated=True,
)
def headers_inspect(text):
    found = {
        k.strip().lower(): v.strip()
        for line in text.splitlines()
        if ":" in line
        for k, v in [line.split(":", 1)]
    }
    checks = {
        "content-security-policy": "Set a policy matching your application's approved content sources.",
        "strict-transport-security": "For HTTPS production sites, evaluate HSTS before enabling it.",
        "x-content-type-options": "Set nosniff for browser-served content.",
        "referrer-policy": "Choose an explicit referrer policy.",
    }
    return [
        {
            "header": k,
            "status": "Present" if k in found else "Review",
            "evidence": found.get(k, "Absent from input"),
            "guidance": v,
        }
        for k, v in checks.items()
    ]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


HTTP_FIELDS = [
    choice("method", "Method", ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD"]),
    f("url", "Request URL", required=True),
    f("query", "Query parameters", "area", hint="key=value, one per line"),
    f("headers", "Request headers", "area", hint="Header: value, one per line"),
    f("token", "Bearer token", "password"),
    f("body", "Request body", "area"),
]


@tool(
    "api.send",
    "HTTP request tester",
    "API Development",
    "Send a request and inspect status, headers, body and timing. Redirects are displayed for review.",
    HTTP_FIELDS,
    network=True,
)
def http_send(method, url, query, headers, token, body):
    req = http_request(method, url, query, headers, token, body)
    return send_request(req)


def http_request(method, url, query, headers, token, body):
    parsed = urlsplit(url)
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.hostname
        or parsed.username
        or parsed.password
    ):
        raise ValueError("Enter an HTTP or HTTPS URL without embedded credentials.")
    pairs = []
    for line in query.splitlines():
        if line.strip():
            k, sep, v = line.partition("=")
            if not k.strip() or not sep:
                raise ValueError("Enter one key=value query parameter per line.")
            pairs.append((k.strip(), v))
    url = urlunsplit(
        parsed._replace(
            query="&".join(filter(None, [parsed.query, urlencode(pairs)])), fragment=""
        )
    )
    hdr = {}
    for line in headers.splitlines():
        if line.strip():
            k, sep, v = line.partition(":")
            if not sep or not k.strip():
                raise ValueError("Enter one Header: value per line.")
            hdr[k.strip()] = v.strip()
    if token:
        if token.startswith("@project:") and any(
            k.lower() in {"host", "authorization", "proxy-authorization"} for k in hdr
        ):
            raise PermissionError(
                "Remove custom routing and authorization headers for project tokens."
            )
        hdr["Authorization"] = "Bearer " + projects.token_for(token, url)
    return Request(
        url, data=body.encode() if body else None, headers=hdr, method=method
    )


def send_request(req):
    start = time.monotonic()
    try:
        response = build_opener(NoRedirect()).open(req, timeout=lifecycle.remaining(12))
    except HTTPError as e:
        response = e
    with response as r:
        raw = r.read(262145)
        return {
            "status": r.code,
            "reason": str(r.reason),
            "elapsed_ms": round((time.monotonic() - start) * 1000),
            "headers": list(r.headers.items()),
            "body": raw[:262144].decode(
                r.headers.get_content_charset() or "utf-8", errors="replace"
            ),
            "truncated": len(raw) > 262144,
        }
