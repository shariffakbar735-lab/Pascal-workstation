"""Bounded static analysis of an explicitly selected local file or flat directory."""

import hashlib
import hmac
import os
import re
import stat
import struct
import time
from pathlib import Path

from . import documents, lifecycle, permissions, projects, store

FILE_LIMIT = 16 * 1024 * 1024
BATCH_LIMIT = 64 * 1024 * 1024
MAGIC = [
    (b"MZ", "DOS/PE candidate"),
    (b"\x7fELF", "ELF"),
    (b"PK\x03\x04", "ZIP"),
    (b"%PDF-", "PDF"),
    (b"\x89PNG\r\n\x1a\n", "PNG"),
    (b"\xff\xd8\xff", "JPEG"),
    (b"#!", "Script"),
    (b"\xcf\xfa\xed\xfe", "Mach-O 64"),
    (b"\0asm", "WebAssembly"),
]
SECRET_NAMES = {
    ".env",
    "id_rsa",
    "id_ed25519",
    ".netrc",
    ".npmrc",
    "credentials",
    "credentials.json",
    ".approval-key",
}


def local(value):
    raw = Path(value).expanduser()
    if (
        os.fspath(value).startswith(("\\\\", "//"))
        or ".." in raw.parts
        or raw.drive.startswith("\\")
    ):
        raise PermissionError("Choose a local path without aliases.")
    if store.scope.get():
        raw = projects.resolve(value)
    else:
        raw = raw.absolute()
    if raw.drive.startswith("\\") or any(
        ":" in bit or bit.endswith((" ", ".")) or Path(bit).is_reserved()
        for bit in raw.parts[1:]
    ):
        raise PermissionError("Reserved or remote path.")
    if os.name == "nt":
        import ctypes

        if ctypes.windll.kernel32.GetDriveTypeW(raw.anchor) not in (2, 3, 5, 6):
            raise PermissionError("Use a local volume.")
    for part in [*reversed(raw.parents), raw]:
        if projects._link(part):
            raise PermissionError("Links and reparse points are unavailable.")
    path = raw.resolve(strict=True)
    if (
        path.is_relative_to(store.data_dir().resolve())
        or path == path.parent
        or path == Path.home().resolve()
        or documents.PRIVATE.search(path.name)
        or any(
            p.name.lower() in {".git", ".ssh", ".aws", ".gnupg"} for p in path.parents
        )
        or path.name.lower() in SECRET_NAMES
        or path.suffix.lower() in {".key", ".pfx", ".p12", ".kdbx"}
    ):
        raise PermissionError("Protected state and credential files are unavailable.")
    # A Global assessment must not become an alternate route into a project.
    with store.db() as c:
        store.check_scope(c)
        for row in c.execute(
            "SELECT id,root FROM projects WHERE id<>?", (store.scope.get(),)
        ):
            other = Path(row["root"])
            if path.is_relative_to(other) or other.is_relative_to(path):
                raise PermissionError(
                    "Select a location belonging only to the current workspace."
                )
    permissions._protected_path(path)
    s = path.stat()
    if not stat.S_ISDIR(s.st_mode) and (not stat.S_ISREG(s.st_mode) or s.st_nlink != 1):
        raise PermissionError("Choose a regular, unshared file or directory.")
    return path


def identity(s):
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)


def selection(path, manifests=None):
    base = local(path)
    if not base.is_dir():
        if manifests and base.name not in manifests:
            raise ValueError("Choose a supported manifest or its directory.")
        paths = [base]
    elif manifests:
        paths = [local(p) for n in sorted(manifests) if (p := base / n).exists()]
    else:
        paths = []
        for i, p in enumerate(base.iterdir()):
            if i >= 256:
                raise ValueError(
                    "Directory exceeds 256 entries. Select a smaller scope."
                )
            if projects._link(p):
                raise PermissionError("Directory includes a link or reparse point.")
            if not p.is_dir():
                paths.append(local(p))
        paths.sort()
    if not 1 <= len(paths) <= 32:
        raise ValueError(
            "Select between 1 and 32 supported files. Directories are non-recursive."
        )
    rows = [(p, p.stat()) for p in paths]
    if (
        any(
            not stat.S_ISREG(s.st_mode)
            or s.st_size > (2 * 1024 * 1024 if manifests else FILE_LIMIT)
            for _, s in rows
        )
        or sum(s.st_size for _, s in rows) > BATCH_LIMIT
    ):
        raise ValueError(
            "Select regular files up to 16 MiB each, 2 MiB per manifest and 64 MiB total."
        )
    return rows


def snapshot(rows):
    return hashlib.sha256(
        permissions._canonical([(str(p), identity(s)) for p, s in rows])
    ).hexdigest()


def acquire(p, before):
    if local(p) != p:
        raise PermissionError("Path changed.")
    with p.open("rb") as f:
        if identity(os.fstat(f.fileno())) != identity(before):
            raise PermissionError("Evidence changed. Review the selection again.")
        data = bytearray()
        while len(data) <= before.st_size:
            lifecycle.checkpoint()
            chunk = f.read(262144)
            if not chunk:
                break
            data.extend(chunk)
        if (
            len(data) != before.st_size
            or identity(os.fstat(f.fileno())) != identity(before)
            or local(p) != p
            or identity(p.stat()) != identity(before)
        ):
            raise PermissionError("Evidence changed during acquisition.")
    return bytes(data)


def executable(data):
    kind = next(
        (label for prefix, label in MAGIC if data.startswith(prefix)), "Unknown"
    )
    result = {"format": kind}
    try:
        if kind == "ELF":
            if (
                data[4] not in (1, 2)
                or data[5] not in (1, 2)
                or len(data) < (52 if data[4] == 1 else 64)
            ):
                raise ValueError()
            endian = "<" if data[5] == 1 else ">"
            typ, cpu = struct.unpack_from(endian + "HH", data, 16)
            result.update(
                bits=data[4] * 32,
                machine=cpu,
                object_type=typ,
                byte_order="little" if endian == "<" else "big",
            )
        if data.startswith(b"MZ"):

            def u(fmt, offset):
                return struct.unpack_from("<" + fmt, data, offset)[0]

            pe = u("I", 60)
            if data[pe : pe + 4] != b"PE\0\0":
                raise ValueError()
            n = u("H", pe + 6)
            opt = pe + 24
            magic = u("H", opt)
            size = u("H", pe + 20)
            if (
                not 1 <= n <= 96
                or magic not in {267, 523}
                or size < 112
                or opt + size + n * 40 > len(data)
            ):
                raise ValueError()
            result.update(
                format="PE",
                machine=u("H", pe + 4),
                sections=n,
                bits=32 if magic == 267 else 64,
            )
            table = [opt + size + i * 40 for i in range(n)]

            def offset(addr):
                for i in table:
                    d = addr - u("I", i + 12)
                    if 0 <= d < u("I", i + 16):
                        return u("I", i + 20) + d
                raise ValueError()

            imports = []
            directory = opt + (96 if magic == 267 else 112)
            addr = u("I", directory + 8) if directory + 16 <= opt + size else 0
            if addr:
                start = offset(addr)
                for j in range(64):
                    name = u("I", start + j * 20 + 12)
                    if not name:
                        break
                    pos = offset(name)
                    dll = data[pos : pos + 100].split(b"\0")[0]
                    if re.fullmatch(rb"[\w.-]{1,80}\.dll", dll, re.I):
                        imports.append(dll.decode("ascii"))
            result["import_libraries"] = imports
    except (ValueError, IndexError, struct.error):
        result["incomplete"] = True
    return result


def timeline(data):
    rows = []
    for line in data[:524288].splitlines()[:5000]:
        when = re.search(rb"\b\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d", line[:160])
        category = re.search(
            rb"\b(error|failure|failed|warning|denied|login|logout|success|info)\b",
            line[:2048],
            re.I,
        )
        if when and category:
            rows.append(
                {"time": when[0].decode(), "category": category[0].decode().lower()}
            )
            if len(rows) == 100:
                break
    return sorted(rows, key=lambda x: x["time"])


def analyze(find, live, rows, forensic=False, expected="", indicators=""):
    expected = expected.strip().lower()
    intel = set(indicators.lower().split())
    if (
        len(intel) > 256
        or any(not re.fullmatch("[a-f0-9]{64}", s) for s in intel)
        or expected
        and (len(rows) != 1 or not re.fullmatch("[a-f0-9]{64}", expected))
    ):
        raise ValueError(
            "Use one expected SHA-256 for a single file and up to 256 reference SHA-256 values."
        )
    manifest = []
    for i, (p, s) in enumerate(rows):
        data = acquire(p, s)
        digest = hashlib.sha256(data).hexdigest()
        item = dict(
            file=p.name,
            size=s.st_size,
            modified_ns=s.st_mtime_ns,
            acquired=time.time(),
            sha256=digest,
            sha512=hashlib.sha512(data).hexdigest(),
        )
        if os.name == "nt":
            item["created_ns"] = s.st_ctime_ns
        else:
            item["mode"] = oct(stat.S_IMODE(s.st_mode))
            if s.st_mode & stat.S_IWOTH:
                find(
                    "write",
                    "World-writable evidence",
                    "Medium",
                    item["mode"],
                    "Review write access before trusting the file.",
                    p.name,
                )
        if expected:
            item["matches"] = hmac.compare_digest(expected, digest)
            if not item["matches"]:
                find(
                    "integrity",
                    "Expected SHA-256 differs",
                    "High",
                    digest,
                    "Preserve the original. Verify the trusted reference and reacquire from an independent source.",
                    p.name,
                )
        if forensic:
            if p.suffix.lower() in {".log", ".txt", ".jsonl", ".csv"}:
                item["events"] = timeline(data)
        else:
            item.update(executable(data))
            sample = data[:1048576]
            item["printable_runs"] = sum(
                1 for _ in re.finditer(rb"[\x20-\x7e]{6,}", sample)
            )
            item["recognized_strings"] = sorted(
                {
                    m[0].decode().lower()
                    for m in re.finditer(
                        rb"\b(?:https?|ftp|powershell|cmd\.exe|kernel32\.dll|libc\.so|user32\.dll|javascript|wscript|xml)\b",
                        sample,
                        re.I,
                    )
                }
            )
            if item.get("incomplete"):
                find(
                    "header",
                    "Incomplete executable structure",
                    "Low",
                    item["format"],
                    "Check for corruption with a trusted source before further analysis.",
                    p.name,
                    potential=True,
                )
            if item["format"] in {
                "PE",
                "ELF",
                "Mach-O 64",
                "Script",
            } and p.suffix.lower() in {".jpg", ".png", ".txt", ".pdf", ".docx", ".csv"}:
                find(
                    "type",
                    "Executable signature under a document extension",
                    "Medium",
                    item["format"],
                    "Keep isolated and confirm file provenance. Do not open it as a document.",
                    p.name,
                    potential=True,
                )
            if digest in intel:
                find(
                    "intel",
                    "Local indicator match",
                    "High",
                    digest,
                    "Preserve and isolate this sample for independent review. Verify the indicator source.",
                    p.name,
                    potential=True,
                )
        manifest.append(item)
        lifecycle.progress(i + 1, len(rows))
    return dict(
        manifest=manifest,
        manifest_sha256=hashlib.sha256(permissions._canonical(manifest)).hexdigest(),
        method="Read-only, in-memory acquisition. Access times can change. No chain-of-custody guarantee. Log times use source clock, first 512 KiB, 5000 lines and 100 selected events per file."
        if forensic
        else "Static only. String identifiers from first MiB, up to 64 PE library imports. No execution, sandbox, upload, Authenticode verification or YARA runtime. No detection does not imply safety.",
        indicator_count=len(intel),
    )
