"""Bounded source navigation and conflict-aware reviewed edits."""

import ast
import codecs
import difflib
import json
import os
import re
import stat
import tempfile
import tomllib
from pathlib import Path

import yaml

from . import dev_state as db
from . import lifecycle, projects

LANG = {
    "Python": "py pyw pyi",
    "JavaScript": "js jsx cjs mjs",
    "TypeScript": "ts mts cts",
    "TSX": "tsx",
    "C": "c h",
    "C++": "cc cpp cxx hpp hh",
    "Rust": "rs",
    "Java": "java",
    "C#": "cs",
    "Go": "go",
    "HTML": "html htm",
    "CSS": "css",
    "SQL": "sql",
    "JSON": "json ipynb",
    "YAML": "yaml yml",
    "Markdown": "md markdown",
    "PowerShell": "ps1 psm1",
    "Bash": "sh bash",
    "TOML": "toml",
}
EXT = {x: k for k, v in LANG.items() for x in v.split()}
CONFIG = {
    "pyproject.toml": "Python packaging",
    "setup.py": "Python packaging",
    "requirements.txt": "pip",
    "pytest.ini": "pytest",
    "package.json": "Node scripts",
    "package-lock.json": "npm lock",
    "pnpm-lock.yaml": "pnpm lock",
    "yarn.lock": "Yarn lock",
    "tsconfig.json": "TypeScript",
    "Cargo.toml": "Cargo",
    "Cargo.lock": "Cargo lock",
    "pom.xml": "Maven",
    "build.gradle": "Gradle",
    "build.gradle.kts": "Gradle",
    "CMakeLists.txt": "CMake",
    "Makefile": "Make",
    "go.mod": "Go",
    "go.sum": "Go checksum",
    "pascal-tests.json": "PASCAL assertions",
}
LIMIT = 512 * 1024


def language(p):
    return EXT.get(p.suffix.lower()[1:], "Text")


def classify(p):
    return CONFIG.get(p.name) or (
        "Vite"
        if p.name.startswith("vite.config.")
        else ".NET"
        if p.suffix in {".csproj", ".sln", ".fsproj"}
        else ""
    )


def tree(path):
    parent = db.path(path)
    rows = []
    hidden = 0
    for i, p in enumerate(parent.iterdir()):
        if i >= 1000:
            break
        try:
            projects.resolve(p)
            if projects._link(p):
                continue
            if p.name.lower() == ".git":
                continue
            if p.name.startswith(".") and p.name not in {
                ".github",
                ".venv",
                ".gitignore",
                ".editorconfig",
                ".vscode",
            }:
                continue
            if i % 32 == 0:
                lifecycle.checkpoint()
            rows.append(
                dict(
                    name=p.name,
                    directory=p.is_dir(),
                    language=language(p),
                    config=classify(p),
                    size=p.stat().st_size,
                )
            )
        except (PermissionError, OSError):
            hidden += 1
    return dict(
        path=db.relative(parent),
        entries=sorted(rows, key=lambda r: (not r["directory"], r["name"].casefold())),
        limited=len(rows) + hidden >= 1000,
        excluded=hidden,
    )


def raw(p):
    if not p.is_file() or p.stat().st_size > LIMIT:
        raise ValueError("Choose a regular file up to 512 KiB.")
    with p.open("rb") as f:
        if not os.path.samestat(os.fstat(f.fileno()), db.path(p).stat()):
            raise PermissionError("File changed before reading.")
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise ValueError("File grew beyond limit.")
    return data


def decode(data):
    for bom, encoding in [
        (codecs.BOM_UTF32_BE, "utf-32-be"),
        (codecs.BOM_UTF32_LE, "utf-32-le"),
        (codecs.BOM_UTF8, "utf-8"),
        (codecs.BOM_UTF16_BE, "utf-16-be"),
        (codecs.BOM_UTF16_LE, "utf-16-le"),
        (b"", "utf-8"),
    ]:
        if data.startswith(bom):
            break
    try:
        text = data[len(bom) :].decode(encoding)
    except UnicodeError:
        encoding = "cp1252"
        text = data.decode(encoding, "replace")
    if "\0" in text or re.search(r"[\x01-\x08\x0e-\x1a]", text):
        raise ValueError("Binary data cannot be edited here.")
    endings = set(re.findall(r"\r\n|\r|\n", text))
    return text, encoding, bom, endings


def diagnostics(language, text):
    try:
        if language == "Python":
            ast.parse(text)
        elif language == "JSON":
            json.loads(text)
        elif language == "TOML":
            tomllib.loads(text)
        elif language == "YAML":
            list(yaml.parse(text, Loader=yaml.SafeLoader))
        else:
            return []
    except (SyntaxError, ValueError, yaml.YAMLError, RecursionError) as exc:
        return [
            dict(
                severity="Error",
                source=language,
                line=getattr(exc, "lineno", None)
                or getattr(getattr(exc, "problem_mark", None), "line", 0) + 1,
                message=getattr(exc, "msg", None) or str(exc).splitlines()[0][:250],
                suggestion="Review the indicated syntax and surrounding lines.",
            )
        ]
    return []


def inspect(path):
    p = db.path(path)
    data = raw(p)
    text, encoding, bom, endings = decode(data)
    readonly = (
        encoding == "cp1252"
        or len(endings) > 1
        or not os.access(p, os.W_OK)
        or re.search(r"-----BEGIN [^\n]*PRIVATE KEY-----", text) is not None
    )
    return dict(
        path=db.relative(p),
        language=language(p),
        text=text.replace("\r\n", "\n").replace("\r", "\n"),
        sha256=db.digest(data),
        encoding=encoding + (" BOM" if bom else ""),
        newline="Mixed"
        if len(endings) > 1
        else {"\r\n": "CRLF", "\r": "CR", "\n": "LF"}[next(iter(endings), "\n")],
        readonly=readonly,
        diagnostics=diagnostics(language(p), text),
    )


def search(query, mode):
    if not 1 <= len(query) <= 200 or "\n" in query:
        raise ValueError("Choose a short literal search term.")
    if mode in {"References", "Definitions"} and not re.fullmatch(
        r"[A-Za-z_]\w{0,99}", query
    ):
        raise ValueError("Enter one identifier.")
    symbol = re.compile(r"\b" + re.escape(query) + r"\b")
    definition = re.compile(
        r"\b(?:def|class|function|interface|enum|trait|type|struct|const|let|var|func|fn|record|namespace|module|void|int|string|bool|float|double|char)\s+"
        + re.escape(query)
        + r"\b|^\s*"
        + re.escape(query)
        + r"\s*=(?!=)"
    )
    todo = [db.path(".")]
    matches = []
    visited = 0
    budget = 8 * 1024 * 1024
    while todo and visited < 1500 and budget > 0 and len(matches) < 150:
        directory = todo.pop()
        for p in directory.iterdir():
            visited += 1
            if visited >= 1500 or budget <= 0 or len(matches) >= 150:
                break
            if visited % 20 == 0:
                lifecycle.checkpoint()
            if p.name in projects.SKIP or p.name.startswith("."):
                continue
            try:
                if projects._link(p):
                    continue
                p = db.path(p)
                if p.is_dir():
                    todo.append(p)
                elif mode == "Name":
                    if query.casefold() in p.name.casefold():
                        matches.append(dict(path=db.relative(p), line=1))
                elif language(p) != "Text" or classify(p) or p.suffix.lower() == ".txt":
                    data = raw(p)
                    budget -= len(data)
                    for n, line in enumerate(decode(data)[0].splitlines(), 1):
                        if (
                            symbol.search(line)
                            if mode == "References"
                            else definition.search(line)
                            if mode == "Definitions"
                            else query.casefold() in line.casefold()
                        ):
                            matches.append(
                                dict(
                                    path=db.relative(p),
                                    line=n,
                                    preview=db.redact(line[:160]),
                                )
                            )
                            if len(matches) >= 150:
                                break
            except (OSError, ValueError, PermissionError):
                continue
    return dict(
        matches=matches,
        visited=visited,
        limited=visited >= 1500 or budget <= 0 or len(matches) >= 150,
    )


def replacement(path, text, sha256):
    p = db.path(path)
    data = raw(p)
    if db.digest(data) != sha256:
        raise PermissionError("File changed on disk. Reopen or compare before saving.")
    original, encoding, bom, endings = decode(data)
    if (
        len(endings) > 1
        or encoding == "cp1252"
        or not os.access(p, os.W_OK)
        or "\0" in text
        or "PRIVATE KEY-----" in original + text
    ):
        raise PermissionError(
            "This file is read-only. Check encoding, line endings and sensitive content."
        )
    result = bom + text.replace("\r\n", "\n").replace("\r", "\n").replace(
        "\n", next(iter(endings), "\n")
    ).encode(encoding)
    if len(result) > LIMIT:
        raise ValueError("Edited text exceeds 512 KiB.")
    return p, original, result


def save(path, text, sha256):
    p, _, data = replacement(path, text, sha256)
    fd, name = tempfile.mkstemp(dir=p.parent, prefix=".pascal-edit-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(name, stat.S_IMODE(p.stat().st_mode))
        lifecycle.checkpoint()
        if db.path(p) != p or db.digest(raw(p)) != sha256:
            raise PermissionError("File changed during save.")
        os.replace(name, p)
    finally:
        Path(name).unlink(missing_ok=True)
    if db.digest(raw(p)) != db.digest(data):
        raise OSError("Verify the file after save.")
    return dict(
        path=db.relative(p),
        sha256=db.digest(data),
        bytes=len(data),
        diagnostics=diagnostics(language(p), text),
    )


def diff(path, text, sha256):
    p, original, _ = replacement(path, text, sha256)
    return dict(
        diff="".join(
            difflib.unified_diff(
                original.splitlines(keepends=True),
                text.splitlines(keepends=True),
                fromfile=db.relative(p),
                tofile="Editor buffer",
            )
        )
    )


def operation(action, path, destination):
    p = db.path(path)
    if p == db.path("."):
        raise PermissionError("The project root is protected.")
    other = None
    if action.startswith("New"):
        if p.exists() or not p.parent.is_dir():
            raise ValueError("Choose an unused name inside an existing folder.")
    else:
        if not p.exists():
            raise FileNotFoundError("Selection no longer exists.")
        if p.is_dir() and any(p.iterdir()):
            raise PermissionError(
                "Only empty directories may be renamed or removed here."
            )
        if action == "Rename":
            other = db.path(destination)
            if other.exists() or other.parent != p.parent:
                raise ValueError("Choose an unused sibling name.")
    return p, other


def file(action, path, destination):
    p, q = operation(action, path, destination)
    lifecycle.checkpoint()
    if action == "New file":
        p.touch(exist_ok=False)
    elif action == "New folder":
        p.mkdir()
    elif action == "Rename":
        p.rename(q)
    elif p.is_dir():
        p.rmdir()
    else:
        p.unlink()
    return dict(
        action=action, path=db.relative(p), destination=db.relative(q) if q else None
    )
