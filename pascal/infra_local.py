"""Machine snapshots, bounded project configuration and database diagnostics."""

import configparser
import difflib
import os
import platform
import re
import shutil
import sqlite3
import time
import tomllib
from pathlib import Path

import psutil
import yaml

from . import dev_files, dev_services, lifecycle, store
from . import dev_state as db
from .infra_core import Issue, logs, parse, require, sensitive, unique

LOCAL = "Workstation"
DATABASE = "Database"
FIELDS = {LOCAL: {}, DATABASE: {"database": "Database Explorer profile"}}
AUTH = {
    LOCAL: "Local OS and selected project",
    DATABASE: "Phase 9 project profile and exact vault reference for TLS servers",
}
READ = {
    LOCAL: {
        "Health": "",
        "Services": "",
        "Processes": "",
        "Network interfaces": "",
        "Environment names": "",
        "Project configurations": "",
        "Open configuration": "||Project file",
        "Application log": "||Project log file",
    },
    DATABASE: {
        "Database health": "",
        "Schema inventory": "",
        "Database log": "||Project log file",
    },
}
WRITE = {
    LOCAL: {"Save configuration": "||Project file"},
    DATABASE: {"SQLite backup": "||New project .db destination"},
}
IMPACT = {
    "Save configuration": "Replaces the selected project file. Keep a recoverable copy.",
    "SQLite backup": "Creates a database copy with potentially sensitive data in this project. Secure the destination.",
}


def config(kind, cfg):
    if kind == DATABASE:
        dev_services.connection(cfg["database"])


def yaml_docs(text):
    class Strict(yaml.SafeLoader):
        def compose_node(self, parent, index):
            require(
                not self.check_event(yaml.AliasEvent), "YAML aliases are unsupported."
            )
            return super().compose_node(parent, index)

        def construct_mapping(self, node, deep=False):
            return unique(
                [
                    (
                        self.construct_object(k, deep=True),
                        self.construct_object(v, deep=True),
                    )
                    for k, v in node.value
                ]
            )

    try:
        require(len(text) <= 524288, "YAML exceeds the inspection limit.")
        docs = list(yaml.load_all(text, Loader=Strict))
        require(docs and len(docs) <= 32, "Use one to 32 YAML documents.")
        return docs
    except (yaml.YAMLError, TypeError, RecursionError, ValueError) as e:
        line = getattr(getattr(e, "problem_mark", None), "line", -1)
        raise Issue(
            "Invalid YAML, duplicate keys or unsupported anchors."
            + (f" Check line {line + 1}." if line >= 0 else "")
        ) from None


def diff(old, new):
    lines = list(
        difflib.unified_diff(
            old.splitlines(), new.splitlines(), "observed", "proposed", lineterm=""
        )
    )
    require(
        len(lines) <= 2000 and sum(map(len, lines)) < 100000,
        "Diff too large. Review smaller changes.",
    )
    return "\n".join(lines)


def validate(name, text):
    require(len(text) <= 128000, "Configuration editor limit is 128,000 characters.")
    ext = Path(name).suffix.lower()
    try:
        if ext in {".yml", ".yaml"}:
            docs = yaml_docs(text)
            for d in docs:
                if isinstance(d, dict) and "apiVersion" in d:
                    require(
                        d.get("kind")
                        and isinstance(d.get("metadata"), dict)
                        and d["metadata"].get("name"),
                        "Missing kind or metadata.name.",
                    )
                    require(
                        d["kind"] != "Secret",
                        "Use a secret manager for Secret manifests.",
                    )
            return "YAML", f"Parsed {len(docs)} document(s)"
        if ext == ".json":
            parse(text)
            return "JSON", "Parsed"
        if ext == ".toml":
            tomllib.loads(text)
            return "TOML", "Parsed"
        if ext in {".ini", ".service", ".cfg"}:
            configparser.RawConfigParser().read_string(text)
            return "INI", "Parsed sections"
        if ext in {".tf", ".tfvars"}:
            # A delimiter check is deliberately labelled separately from provider validation.
            s = re.sub(
                r'"(?:\\.|[^"\\])*"|(?m:#[^\n]*|//[^\n]*)|/\*.*?\*/',
                "",
                text,
                flags=re.S,
            )
            stack = []
            for x in s:
                if x in "([{":
                    stack.append(x)
                if x in ")]}":
                    require(
                        stack and stack.pop() == "([{"[")]}".index(x)],
                        "Unbalanced HCL.",
                    )
            require(not stack and '"' not in s, "Incomplete HCL.")
            return (
                "HCL",
                "Structural check only. Validate with Terraform before deploying.",
            )
        if Path(name).name.lower().startswith("dockerfile"):
            instructions = [
                x.strip().split()[0].upper()
                for x in text.replace("\\\n", "").splitlines()
                if x.strip() and not x.lstrip().startswith("#")
            ]
            require(
                "FROM" in instructions
                and set(instructions)
                <= set(
                    "FROM ADD ARG COPY ENV EXPOSE HEALTHCHECK LABEL MAINTAINER ONBUILD RUN SHELL STOPSIGNAL USER VOLUME WORKDIR CMD ENTRYPOINT".split()
                ),
                "Invalid or unsupported Dockerfile instructions.",
            )
            return "Dockerfile", "Instruction check only"
        if ext in {".properties", ".conf", ".vars"}:
            require(
                all(
                    not l.strip() or l.lstrip().startswith("#") or "=" in l
                    for l in text.splitlines()
                ),
                "Expected KEY=value.",
            )
            return "Text", "Assignment syntax"
    except (configparser.Error, tomllib.TOMLDecodeError):
        raise Issue("Configuration failed syntax validation.") from None
    raise Issue("Unsupported file type. Use Development Workbench.")


def bind(b):
    if b.profile["provider"] == DATABASE:
        cfg = dev_services.connection(b.cfg["database"])
        b.identity["instance"] = cfg
        b.data["instance"] = cfg
        if cfg["driver"] != "SQLite":
            b.caps.add("network.access")
        else:
            p = db.path(cfg["path"], database=True)
            require(p.is_file(), "Database does not exist.")
            b.caps.add("file.read")
            b.identity["fileID"] = [p.stat().st_dev, p.stat().st_ino]
        if b.action == "SQLite backup":
            require(
                cfg["driver"] == "SQLite" and cfg["access"] == "Read and write",
                "Use a read and write SQLite profile.",
            )
            dest = db.path(b.file, database=True)
            require(
                dest.parent.is_dir()
                and not any(
                    Path(str(dest) + s).exists()
                    for s in ("", "-journal", "-wal", "-shm")
                ),
                "Choose a new destination.",
            )
            b.identity["destination"] = str(dest)
            b.caps.add("file.create")
            return
    if b.action == "Project configurations":
        db.path(".")
        b.caps.add("directory.read")
    if b.action == "Services" and os.name != "nt":
        b.cli("systemctl")
    if b.file:
        if b.action.endswith("log"):
            p = db.path(b.file)
            require(
                p.is_file() and p.suffix.lower() in {".log", ".txt", ".jsonl"},
                "Select a .log, .txt or .jsonl file.",
            )
            b.identity.update(source=str(p), fileID=[p.stat().st_dev, p.stat().st_ino])
            b.caps.add("file.read")
        else:
            text = dev_files.decode(b.source())[0]
            b.data["original"] = text
            if b.action == "Save configuration":
                b.caps.add("file.modify")
                proposed = b.data["text"]
                require(
                    not sensitive(text) and not sensitive(proposed),
                    "Sensitive material withheld. Use protected credential references.",
                )
                lang, status = validate(b.file, proposed)
                _, _, data = dev_files.replacement(
                    b.file, proposed, b.identity["sha256"]
                )
                b.identity["proposed"] = db.digest(data)
                require(
                    b.identity["proposed"] != b.identity["sha256"],
                    "No changes to save.",
                )
                b.data["preview"] = dict(
                    format=lang, validation=status, diff=diff(text, proposed)
                )


def inventory():
    root = db.path(".")
    found = []
    count = 0
    for folder, dirs, files in os.walk(root):
        lifecycle.checkpoint()
        count += 1
        if count > 300:
            break
        allowed = []
        for d in dirs:
            if d.startswith(".") or d in {
                "node_modules",
                "venv",
                "build",
                "dist",
                "vendor",
                "__pycache__",
            }:
                continue
            try:
                db.path(Path(folder) / d)
            except (ValueError, OSError):
                continue
            allowed.append(d)
        dirs[:] = allowed
        for name in files:
            if name.lower().startswith("dockerfile") or Path(name).suffix.lower() in {
                ".tf",
                ".tfvars",
                ".service",
                ".yml",
                ".yaml",
                ".cfg",
                ".ini",
                ".toml",
                ".json",
                ".conf",
                ".vars",
                ".properties",
            }:
                try:
                    p = db.path(Path(folder) / name)
                except (ValueError, OSError):
                    continue
                found.append(dict(file=db.relative(p), bytes=p.stat().st_size))
                if len(found) >= 200:
                    return dict(files=found, limited=True)
    return dict(files=found, limited=count > 300)


def database(b, phase):
    cfg = b.data["instance"]
    driver = cfg["driver"]
    start = time.monotonic()
    if driver != "SQLite":
        if b.action == "Schema inventory":
            sql = "SELECT table_schema, table_name, table_type FROM information_schema.tables ORDER BY 1,2 LIMIT 500"
        elif driver == "PostgreSQL":
            sql = """SELECT version(), datname, pg_database_size(datname) AS bytes, numbackends, xact_commit, xact_rollback, blks_read, blks_hit FROM pg_stat_database WHERE datname=current_database()"""
        else:
            sql = """SELECT VERSION() AS version, DATABASE() AS db_name, SUM(data_length+index_length) AS bytes,(SELECT COUNT(*) FROM information_schema.processlist) AS visible_sessions FROM information_schema.tables WHERE table_schema=DATABASE()"""
        value = dev_services.remote_sql(cfg, sql, False)
        return dict(
            driver=driver,
            result=value,
            elapsed_ms=round((time.monotonic() - start) * 1000, 2),
        )
    p = db.path(cfg["path"], database=True)
    size = p.stat().st_size
    if b.action == "SQLite backup" and phase == "plan":
        require(
            shutil.disk_usage(Path(b.identity["destination"]).parent).free > size,
            "Insufficient disk space.",
        )
        return dict(
            source_bytes=size, modified=p.stat().st_mtime_ns, destination=b.file
        )
    cx = sqlite3.connect(p.as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        cx.execute("PRAGMA trusted_schema=OFF")
        cx.execute("PRAGMA query_only=ON")
        cx.set_progress_handler(lambda: int(time.monotonic() - start > 8), 5000)
        if b.action == "SQLite backup":
            dest = db.path(b.file, database=True)
            with dest.open("xb"):
                pass
            out = sqlite3.connect(dest, timeout=2)
            try:
                cx.backup(out, pages=128, progress=lambda *_: lifecycle.checkpoint())
                require(
                    out.execute("PRAGMA quick_check(1)").fetchone()[0] == "ok",
                    "Check backup integrity before use.",
                )
                return dict(backup=b.file, bytes=dest.stat().st_size, quick_check="ok")
            finally:
                out.close()
        if b.action == "Schema inventory":
            return dict(
                schema=cx.execute(
                    "SELECT type,name,tbl_name FROM sqlite_master ORDER BY name LIMIT 500"
                ).fetchall()
            )
        check = cx.execute("PRAGMA quick_check(1)").fetchone()[0]
        return dict(
            driver=driver,
            version=sqlite3.sqlite_version,
            bytes=size,
            storage_free=shutil.disk_usage(p.parent).free,
            pages=cx.execute("PRAGMA page_count").fetchone()[0],
            quick_check="ok" if check == "ok" else "check required",
            elapsed_ms=round((time.monotonic() - start) * 1000, 2),
        )
    finally:
        cx.close()


def run(b, phase):
    a = b.action
    if a.endswith("log"):
        p = db.path(b.file)
        with p.open("rb") as f:
            require(
                os.path.samestat(os.fstat(f.fileno()), p.stat()), "Log file changed."
            )
            f.seek(max(0, p.stat().st_size - 65536))
            text = f.read(65536).decode("utf8", "replace")
        return dict(lines=logs(text))
    if b.profile["provider"] == DATABASE:
        return database(b, phase)
    if a == "Health":
        disk = shutil.disk_usage(store.data_dir())
        mem = psutil.virtual_memory()
        return dict(
            os=platform.platform(),
            cpu_percent=psutil.cpu_percent(interval=0.15),
            logical_cpus=psutil.cpu_count(),
            memory_available=mem.available,
            memory_total=mem.total,
            storage_free=disk.free,
            storage_total=disk.total,
        )
    if a == "Services":
        if os.name != "nt":
            return dict(
                lines=b.command(
                    "list-units",
                    "--type=service",
                    "--state=running",
                    "--no-pager",
                    "--plain",
                ).splitlines()[:300]
            )
        rows = []
        for service in psutil.win_service_iter():
            lifecycle.checkpoint()
            try:
                rows.append(dict(name=service.name(), status=service.status()))
            except psutil.Error:
                continue
        return dict(services=rows[:500])
    if a == "Processes":
        return dict(
            processes=[p.info for p in psutil.process_iter(["pid", "name", "status"])][
                :500
            ]
        )
    if a == "Network interfaces":
        return dict(
            interfaces={
                name: [i.address for i in rows]
                for name, rows in psutil.net_if_addrs().items()
            }
        )
    if a == "Environment names":
        return dict(names=sorted(k for k in os.environ if not sensitive(k)))
    if a == "Project configurations":
        return inventory()
    if a == "Open configuration":
        text = b.data["original"]
        if sensitive(text):
            return dict(
                withheld=True, reason="Sensitive configuration. Contents withheld."
            )
        try:
            lang, status = validate(b.file, text)
        except Issue as exc:
            lang, status = "Text", str(exc)
        require(len(text) <= 128000, "Configuration exceeds editor limit.")
        return dict(editor=text, format=lang, validation=status)
    if phase == "plan":
        return b.data["preview"]
    saved = dev_files.save(b.file, b.data["text"], b.identity["sha256"])
    return dict(file=saved["path"], sha256=saved["sha256"])
