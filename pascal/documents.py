"""Bounded, read-only source validation and structure-aware text extraction."""

import ast
import csv
import hashlib
import http.client
import io
import ipaddress
import json
import os
import re
import socket
import ssl
import unicodedata
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

from pathspec import GitIgnoreSpec
from pypdf import PdfReader

from . import lifecycle, permissions, projects, store

CODE = set(
    "py js jsx ts tsx java go rs c cpp cs h hpp sh ps1 rb php swift kt sql css vue".split()
)
TYPES = CODE | set(
    "txt md markdown rst pdf docx html htm csv json jsonl yaml yml toml ini cfg conf xml log".split()
)
DEFAULTS = {
    "extensions": [],
    "exclude": [],
    "size": 1200,
    "overlap": 120,
    "max_files": 250,
    "max_mb": 4,
    "depth": 8,
}
PRIVATE = re.compile(
    r"(?i)(?:^\.|^id_(?:rsa|ed25519)|(?:^|[._-])(?:secrets?|passwords?|credentials?|tokens?|keyring|keystore|private[_-]?key|env)(?:[._-]|$)|\.(?:pem|pfx|jks|key|p12|kdbx|sqlite3?|db)$)"
)
# Start once per scheme-like run. Trying every suffix made long single-line
# compiler output quadratic. Require a letter somewhere in that run as before.
SENSITIVE = re.compile(r"""(?ix)
-----BEGIN[^\n]{0,50}PRIVATE\sKEY-----|
(?:AKIA|ASIA)[0-9A-Z]{16}|(?:sk-(?:proj-)?|gh[pousr]_|github_pat_|xox[baprs]-|AIza|glpat-)[\w.-]{10,}|
\beyJ[\w-]{8,}\.[\w-]{6,}\.[\w-]{4,}|
\b(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]{6,}|
(?:password|passwd|pwd|api[-_ ]?key|connectionstring|accountkey|authorization|secret(?:[-_ ]?(?:key|access[-_]?key))?|access[-_]?token|private[-_ ]?key|client[-_ ]?secret|token|database_url|aws_access_key_id)["']?\s*[:=]\s*["']?[^\s,;}\]]+|
(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis|amqp|mssql)://|(?<![a-z0-9+.-])(?=[0-9+.-]*[a-z])[a-z0-9+.-]+://[^\s/][^\s/:]*:[^\s/]+@
""")


class Excluded(ValueError):
    pass


def clean(value, n=500, required=False):
    text = projects._text(value, n)
    if required and not text:
        raise ValueError("Enter a value.")
    if SENSITIVE.search(unicodedata.normalize("NFKC", text)):
        raise Excluded(
            "Possible credential or connection string. Remove it before saving."
        )
    return text


def options(values):
    if not isinstance(values, dict) or set(values) - DEFAULTS.keys():
        raise ValueError("Unknown indexing option.")
    cfg = {**DEFAULTS, **values}
    for name, lo, hi in [
        ("size", 300, 5000),
        ("overlap", 0, 800),
        ("max_files", 1, 1000),
        ("max_mb", 1, 16),
        ("depth", 0, 20),
    ]:
        if type(cfg[name]) is not int or not lo <= cfg[name] <= hi:
            raise ValueError(f"Choose {name} between {lo} and {hi}.")
    if cfg["overlap"] >= cfg["size"] // 2:
        raise ValueError("Keep overlap below half the chunk size.")
    for name in ("extensions", "exclude"):
        if not isinstance(cfg[name], list) or len(cfg[name]) > 64:
            raise ValueError("Use at most 64 filters.")
        cfg[name] = [clean(x, 150, True) for x in cfg[name]]
    cfg["extensions"] = [x.lower().lstrip(".") for x in cfg["extensions"]]
    if set(cfg["extensions"]) - TYPES:
        raise ValueError("Unsupported file type.")
    return cfg


def local_path(raw, kind):
    pid = store.scope.get()
    if not raw or raw.startswith(("//", "\\\\")) or ".." in Path(raw).parts:
        raise PermissionError("Choose an authorized local path.")
    if pid:
        p = projects.resolve(raw)
    else:
        p = Path(raw).expanduser()
        if not p.is_absolute():
            raise ValueError("Use the full local path in Global mode.")
        for component in (p, *p.parents):
            if component.parent != component and projects._link(component):
                raise PermissionError("Links and junctions are excluded.")
        p = p.resolve(strict=True)
        if p.is_file() and p.stat().st_nlink != 1:
            raise PermissionError("Shared files are excluded.")
        with store.db() as c:
            for r in c.execute("SELECT root FROM projects"):
                q = Path(r[0])
                if p.is_relative_to(q) or q.is_relative_to(p):
                    raise PermissionError(
                        "Open the registered project to index its contents."
                    )
    private = store.data_dir().resolve()
    if (
        p == p.parent
        or p == Path.home().resolve()
        or p.is_relative_to(private)
        or private.is_relative_to(p)
    ):
        raise PermissionError(
            "Drive roots, home folders and private workstation data are excluded."
        )
    if kind == "File" and not p.is_file() or kind != "File" and not p.is_dir():
        raise ValueError("Source unavailable or incorrect type.")
    if any(
        PRIVATE.search(parent.name)
        for parent in p.parents
        if parent.name and parent.name.startswith(".")
    ):
        raise Excluded("Hidden directory excluded.")
    if PRIVATE.search(p.name) or p.name.casefold() in {".git", ".ssh", ".aws"}:
        raise Excluded("Private or hidden source excluded.")
    permissions._protected_path(p)
    if kind == "Git":
        if not pid:
            raise PermissionError("Open the registered repository project first.")
        projects.git_boundary(p, projects.get(pid), {})
    return p


def web_location(url):
    u = urlsplit(url)
    if (
        u.scheme != "https"
        or not u.hostname
        or u.username is not None
        or u.port not in (None, 443)
        or u.query
        or u.fragment
        or not re.fullmatch(r"[a-z0-9.-]+", u.hostname)
        or any(ch.isspace() or ch == "\\" for ch in url)
    ):
        raise ValueError(
            "Use a public HTTPS page without credentials, port overrides, query or fragment."
        )
    return u


def _fetch(host, path, maximum):
    # Connect to the vetted address, keeping TLS hostname verification and SNI.
    addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    if not addresses or any(
        not ipaddress.ip_address(row[4][0]).is_global
        or ipaddress.ip_address(row[4][0]).is_multicast
        for row in addresses
    ):
        raise Excluded("Public HTTPS hosts only.")
    conn = http.client.HTTPSConnection(
        host, 443, timeout=lifecycle.remaining(12), context=ssl.create_default_context()
    )
    address = addresses[0][4][0]
    conn._create_connection = lambda _, timeout, source_address=None: (
        socket.create_connection((address, 443), timeout, source_address)
    )
    try:
        conn.request(
            "GET",
            path,
            headers={
                "User-Agent": "PASCALKnowledge/1.0",
                "Accept": "text/html,text/plain",
                "Accept-Encoding": "identity",
            },
        )
        with conn.getresponse() as response:
            if response.status == 404 and path == "/robots.txt":
                return b"", "text/plain"
            if (
                response.status != 200
                or response.getheader("Content-Encoding", "identity") != "identity"
            ):
                raise Excluded(
                    "Page unavailable or restricted. Redirects and sign-in are unsupported."
                )
            if re.search(
                r"(?i)noindex|noarchive|nosnippet|noai|\bnone\b",
                response.getheader("X-Robots-Tag", ""),
            ):
                raise Excluded("Publisher restricts indexing.")
            mime = response.headers.get_content_type()
            if mime not in {"text/plain", "text/html"}:
                raise Excluded("Only HTML and plain text pages are supported.")
            data = response.read(maximum + 1)
            if len(data) > maximum:
                raise Excluded("Response exceeds the byte limit.")
            return data, mime
    finally:
        conn.close()


def page(url, limit):
    u = web_location(url)
    body, mime = _fetch(u.hostname, "/robots.txt", 262144)
    rules = RobotFileParser()
    rules.parse(body.decode("utf8").splitlines())
    if (
        not rules.can_fetch("PASCALKnowledge", url)
        or rules.crawl_delay("PASCALKnowledge")
        or rules.request_rate("PASCALKnowledge")
    ):
        raise Excluded(
            "Publisher restricts this request or requires special scheduling."
        )
    lifecycle.checkpoint()
    data, mime = _fetch(u.hostname, u.path or "/", limit)
    return data, "html" if mime == "text/html" else "txt"


class PageText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        attrs = {k: (v or "").lower() for k, v in attrs}
        if (
            tag == "meta"
            and attrs.get("name") in {"robots", "pascalknowledge"}
            and re.search(
                r"noindex|noarchive|nosnippet|noai|\bnone\b", attrs.get("content", "")
            )
        ):
            raise Excluded("Page excludes indexing.")
        if tag in {"script", "style", "template", "noscript"}:
            self.skip += 1
        if re.fullmatch("h[1-6]", tag):
            self.parts.append("\n\n" + "#" * int(tag[1]) + " ")
        if tag in {"p", "div", "li", "br", "tr", "pre", "section"}:
            self.parts.append("\n")
        if tag in {"td", "th"}:
            self.parts.append(" | ")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "template", "noscript"}:
            self.skip = max(0, self.skip - 1)
        if tag in {"p", "pre", "h1", "h2", "h3", "h4", "h5", "h6"}:
            self.parts.append("\n\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def docx(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        info = z.getinfo("word/document.xml")
        if info.file_size > 8_000_000:
            raise Excluded("Document XML exceeds limit.")
        raw = z.read(info)
        if b"<!" in raw or b"\0" in raw:
            raise Excluded("Unsupported XML declarations.")
        doc = ElementTree.fromstring(raw)
    lines = []
    for p in doc.findall(".//{*}p"):
        s = p.find("./{*}pPr/{*}pStyle")
        style = next(iter(s.attrib.values()), "") if s is not None else ""
        lines.append(
            ("# " if style.lower().startswith("heading") else "")
            + "".join(t.text or "" for t in p.findall(".//{*}t"))
        )
    return "\n\n".join(lines)


def extract(data, ext):
    if ext == "pdf":
        reader = PdfReader(io.BytesIO(data), strict=True)
        if reader.is_encrypted or len(reader.pages) > 250:
            raise Excluded("Encrypted or oversized PDF.")
        for n, p in enumerate(reader.pages, 1):
            lifecycle.checkpoint()
            yield n, p.extract_text()
        return
    if ext == "docx":
        text = docx(data)
    else:
        text = data.decode("utf-8-sig")
        if "\0" in text:
            raise ValueError("Binary file.")
        if ext in ("html", "htm"):
            parser = PageText()
            parser.feed(text)
            parser.close()
            text = "".join(parser.parts)
        if ext == "csv":
            rows = csv.reader(io.StringIO(text), strict=True)
            header = next(rows)
            result = []
            length = 0
            for n, row in enumerate(rows, 2):
                if len(header) != len(row):
                    raise ValueError("Inconsistent CSV.")
                result.append(
                    f"Row {n} · " + " | ".join(f"{k}={v}" for k, v in zip(header, row))
                )
                length += len(result[-1])
                if length > 3000000 or n > 20000:
                    raise Excluded("Table exceeds row limit.")
            text = "\n".join(result)
        if ext == "json":
            text = json.dumps(json.loads(text), ensure_ascii=False, indent=2)
        if ext == "jsonl":
            for line in text.splitlines():
                if line.strip():
                    json.loads(line)
    yield None, text


def sections(text, ext):
    lines = text.splitlines(keepends=True)
    starts = {}
    if ext == "py":
        try:
            tree = ast.parse(text)
            for node in tree.body:
                if isinstance(
                    node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
                ):
                    starts[node.lineno - 1] = node.name
        except (SyntaxError, RecursionError):
            pass
    fence = False
    for i, line in enumerate(lines):
        if line.strip().startswith(("\x60\x60\x60", "~~~")):
            fence = not fence
        if fence:
            continue
        if ext in CODE:
            match = re.match(
                r"^(?:export\s+)?(?:async\s+)?(?:class|def|func|fn|function|struct|interface)\s+([\w$]+)",
                line,
            )
        elif ext in {"toml", "ini", "cfg", "conf", "yaml", "yml", "json"}:
            match = re.match(
                r'^(?:\[{1,2}([^\]]+)\]|([A-Za-z0-9_-]+):\s*$|  "([^"]+)": [\[{])', line
            )
        else:
            match = re.match(r"^#{1,6}\s+(.+)", line)
        if match:
            starts[i] = next(x for x in match.groups() if x)[:150]
    pos = 0
    label = ""
    buf = []
    for i, line in enumerate(lines):
        if i in starts:
            if buf:
                block = "".join(buf)
                yield label, pos, block
                pos += len(block)
                buf = []
            label = starts[i]
        buf.append(line)
    if buf:
        yield label, pos, "".join(buf)


def chunks(data, ext, cfg):
    if not data:
        raise ValueError("Empty document.")
    size, overlap = cfg["size"], cfg["overlap"]
    total = 0
    records = []
    for number, text in extract(data, ext):
        text = unicodedata.normalize(
            "NFKC", text.replace("\r\n", "\n").replace("\r", "\n")
        )
        total += len(text)
        if total > 3_000_000:
            raise Excluded("Extracted content exceeds limit.")
        hit = SENSITIVE.search(text)
        if hit:
            where = (
                (f"page {number}, " if number else "")
                + "line "
                + str(text[: hit.start()].count("\n") + 1)
            )
            raise Excluded(
                "Possible credential or connection string at "
                + where
                + ". Entire file skipped."
            )
        for heading, offset, block in sections(text, ext):
            start = 0
            while start < len(block):
                end = min(len(block), start + size)
                if end < len(block):
                    for sep in (
                        ["\n"]
                        if ext in CODE or ext == "csv"
                        else ["\n\n", "\n", ". ", " "]
                    ):
                        mid = block.rfind(sep, start + size // 2, end)
                        if mid >= 0:
                            end = mid + len(sep)
                            break
                part = block[start:end]
                if part.strip():
                    records.append((heading, number, offset + start, part))
                if len(records) > 5000:
                    raise Excluded("Too many sections.")
                if end >= len(block):
                    break
                start = end if ext == "csv" else max(start + 1, end - overlap)
    if not records:
        raise ValueError("No text extracted.")
    return records


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def files(base, cfg):
    """Yield bounded candidates. Inherit Git ignore rules even for selected subfolders."""
    types = set(cfg["extensions"] or TYPES)
    exclude = GitIgnoreSpec.from_lines(cfg["exclude"])
    initial = []
    root = base if base.is_dir() else base.parent
    boundary = (
        projects.root(projects.get(store.scope.get())) if store.scope.get() else None
    )
    for ancestor in (root, *root.parents):
        if (ancestor / ".git").exists():
            if projects._link(ancestor / ".git") or not (ancestor / ".git").is_dir():
                raise Excluded("Linked repositories are unsupported.")
            for folder in reversed(
                (root, *[p for p in root.parents if p.is_relative_to(ancestor)])
            ):
                initial += ignores(folder)
            break
        if ancestor == boundary:
            break
    if not initial:
        initial = ignores(root)
    if base.is_file():
        if (
            base.suffix[1:].lower() not in types
            or exclude.match_file(base.name)
            or ignored(base, initial)
        ):
            raise Excluded("File type, exclusion or Git ignore rule.")
        return [base]
    found = []
    count = 0
    stack = [(base, 0, initial)]
    while stack:
        folder, depth, rules = stack.pop()
        lifecycle.checkpoint()
        if folder != base:
            if projects._link(folder) or (folder / ".git").exists():
                continue
            rules = rules + ignores(folder)
        with os.scandir(folder) as entries:
            for entry in entries:
                count += 1
                if count > 15000:
                    raise Excluded("Directory limit reached. Select a smaller source.")
                item = Path(entry.path)
                if (
                    getattr(entry.stat(follow_symlinks=False), "st_file_attributes", 0)
                    & 2
                ):
                    continue
                if (
                    item.name in projects.SKIP
                    or PRIVATE.search(item.name)
                    or projects._link(item)
                ):
                    continue
                folder_flag = entry.is_dir(follow_symlinks=False)
                rel = item.relative_to(base).as_posix() + ("/" if folder_flag else "")
                if exclude.match_file(rel) or ignored(item, rules, folder_flag):
                    continue
                if folder_flag:
                    if depth < cfg["depth"]:
                        stack.append((item, depth + 1, rules))
                elif item.suffix[1:].lower() in types and entry.is_file(
                    follow_symlinks=False
                ):
                    if SENSITIVE.search(rel):
                        continue
                    found.append(item)
                    if len(found) > cfg["max_files"]:
                        raise Excluded(
                            "File limit reached. Narrow the source or raise its limit."
                        )
    return sorted(found)


def ignores(folder):
    result = []
    for f in [folder / ".gitignore", folder / ".git" / "info" / "exclude"]:
        if store.scope.get() and not folder.is_relative_to(
            projects.root(projects.get(store.scope.get()))
        ):
            continue
        if f.name == "exclude" and (
            not (folder / ".git").is_dir()
            or projects._link(folder / ".git")
            or (
                (folder / ".git" / "info").exists()
                and projects._link(folder / ".git" / "info")
            )
        ):
            continue
        if f.exists():
            if projects._link(f) or f.stat().st_nlink != 1 or f.stat().st_size > 100000:
                raise Excluded("Unsafe ignore file.")
            result.append(
                (
                    folder,
                    GitIgnoreSpec.from_lines(f.read_text(encoding="utf8").splitlines()),
                )
            )
    return result


def ignored(path, rules, directory=False):
    answer = False
    for root, spec in rules:
        if not path.is_relative_to(root):
            continue
        result = spec.check_file(
            path.relative_to(root).as_posix() + ("/" if directory else "")
        )
        if result.include is not None:
            answer = result.include
    return answer
