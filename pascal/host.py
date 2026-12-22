import hashlib
import http.client
import json
import os
import platform
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import psutil

from . import VERSION, lifecycle, projects, store
from .engine import field as f
from .engine import tool
from .toolkit import ALGO, choice

DEPS = {
    "git": ("Git", "Source control", "https://git-scm.com/downloads"),
    "python": ("Python", "Python scripts", "https://www.python.org/downloads/"),
    "docker": (
        "Docker",
        "Container management",
        "https://docs.docker.com/get-started/get-docker/",
    ),
    "kubectl": (
        "kubectl",
        "Kubernetes access",
        "https://kubernetes.io/docs/tasks/tools/",
    ),
}


def command(args, cwd=None, limit=262144, *, env=None, timeout=18):
    exe = shutil.which(args[0])
    if not exe:
        raise FileNotFoundError(
            f"{args[0]} is unavailable. Open Environment status for installation guidance."
        )
    with tempfile.TemporaryFile() as out:
        result = subprocess.Popen(
            [exe, *args[1:]],
            cwd=cwd,
            env=env,
            stdout=out,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        deadline = time.monotonic() + timeout
        try:
            while result.poll() is None:
                lifecycle.checkpoint()
                if time.monotonic() >= deadline:
                    raise subprocess.TimeoutExpired(args, timeout)
                try:
                    result.wait(timeout=0.1)
                except subprocess.TimeoutExpired:
                    continue
        finally:
            if result.poll() is None:
                try:
                    children = psutil.Process(result.pid).children(recursive=True)
                except psutil.Error:
                    children = []
                for child in reversed(children):
                    try:
                        child.terminate()
                    except psutil.Error:
                        pass
                result.terminate()
                try:
                    result.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    result.kill()
                    result.wait()
                for child in psutil.wait_procs(children, timeout=1)[1]:
                    try:
                        child.kill()
                    except psutil.Error:
                        pass
        out.seek(0)
        raw = out.read(limit + 1)
    message = raw[:limit].decode("utf-8", errors="replace").strip()
    if result.returncode:
        raise ValueError(
            message[:2500] or f"{args[0]} exited with code {result.returncode}."
        )
    return message + ("\n[Output truncated]" if len(raw) > limit else "")


_deps = (0, [])
_dep_lock = threading.Lock()


@tool(
    "environment.detect",
    "Dependency detection",
    "Environment Variables",
    "Detect installed command-line clients and report their versions.",
    output="array",
    automated=True,
)
def dependencies():
    global _deps
    with _dep_lock:
        if time.monotonic() - _deps[0] < 30 and _deps[1]:
            return _deps[1]
        rows = []
        for binary, (name, role, link) in DEPS.items():
            path = shutil.which(binary)
            version, state = "", "Missing"
            if path:
                try:
                    args = (
                        ["version", "--client", "--output=json"]
                        if binary == "kubectl"
                        else ["--version"]
                    )
                    version = command([binary, *args])
                    if binary == "kubectl":
                        version = json.loads(version)["clientVersion"]["gitVersion"]
                    state = "Ready"
                except Exception:
                    state = "Unavailable"
            rows.append(
                dict(
                    name=name,
                    binary=binary,
                    role=role,
                    installation=link,
                    status=state,
                    version=version,
                    path=path,
                )
            )
        _deps = time.monotonic(), rows
        return rows


@tool(
    "environment.install",
    "Install dependency",
    "Environment Variables",
    "Install a selected workstation dependency using Windows Package Manager and verify the client.",
    [choice("binary", "Dependency", list(DEPS))],
    permission="modify",
    network=True,
    platforms=("Windows",),
)
def install_dependency(binary):
    global _deps
    if os.name != "nt" or not shutil.which("winget"):
        raise ValueError(
            "The built-in installer requires Windows Package Manager. Use the component's installation guide on this machine."
        )
    packages = {
        "git": "Git.Git",
        "python": "Python.Python.3.11",
        "docker": "Docker.DockerDesktop",
        "kubectl": "Kubernetes.kubectl",
    }
    package = packages[binary]
    # A native installer can present its own license or administrator prompt.
    proc = subprocess.run(
        [
            shutil.which("winget"),
            "install",
            "--id",
            package,
            "--exact",
            "--source",
            "winget",
            "--interactive",
        ],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=lifecycle.remaining(1800),
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if proc.returncode:
        raise ValueError(
            f"Windows Package Manager exited with code {proc.returncode}. Check the installation guide for {DEPS[binary][0]}."
        )
    with _dep_lock:
        _deps = (0, [])
    row = next(r for r in dependencies() if r["binary"] == binary)
    return {
        "package": package,
        "status": row["status"],
        "version": row["version"],
        "detail": "Verified on the current PATH."
        if row["status"] == "Ready"
        else "Installer finished. Restart PASCAL to pick up PATH changes and run detection again.",
    }


def metrics():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(str(store.data_dir().anchor or "/"))
    return {
        "cpu": psutil.cpu_percent(interval=0.12),
        "memory": mem.percent,
        "disk": disk.percent,
        "processes": len(psutil.pids()),
        "memory_total": mem.total,
        "memory_used": mem.total - mem.available,
        "disk_total": disk.total,
        "disk_used": disk.used,
    }


@tool(
    "system.info",
    "System information",
    "System Information",
    "Inspect the operating system, processor, memory and storage.",
    automated=True,
)
def system_info():
    os_name = platform.system() + " " + platform.release()
    if (
        os.name == "nt"
        and sys.getwindowsversion().product_type == 1
        and sys.getwindowsversion().build >= 22000
    ):
        os_name = "Windows 11"
    cpu = platform.processor() or platform.machine()
    if os.name == "nt":
        import winreg

        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE,
                r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            ) as key:
                cpu = winreg.QueryValueEx(key, "ProcessorNameString")[0].strip()
        except OSError:
            pass
    return {
        "hostname": socket.gethostname(),
        "os": os_name,
        "architecture": platform.machine(),
        "processor": cpu,
        "cores": psutil.cpu_count(logical=False),
        "threads": psutil.cpu_count(),
        "version": VERSION,
        "boot": psutil.boot_time(),
        **metrics(),
    }


@tool(
    "system.processes",
    "Process manager",
    "Processes",
    "Inspect running processes and their sampled CPU and memory use.",
    output="array",
)
def processes():
    procs = list(psutil.process_iter(["pid", "name"]))
    for p in procs:
        try:
            p.cpu_percent()
        except psutil.Error:
            pass
    time.sleep(0.15)
    rows = []
    for p in procs:
        try:
            rows.append(
                {
                    "pid": p.pid,
                    "name": p.info["name"],
                    "memory_mib": round(p.memory_info().rss / 1048576, 1),
                    "cpu_percent": p.cpu_percent(),
                    "status": p.status(),
                }
            )
        except psutil.Error:
            continue
    return sorted(rows, key=lambda r: r["memory_mib"], reverse=True)


@tool(
    "network.interfaces",
    "Network interfaces",
    "Network Diagnostics",
    "Inspect local adapters and their assigned addresses.",
    output="array",
    automated=True,
)
def interfaces():
    stats = psutil.net_if_stats()
    return [
        {
            "name": name,
            "state": "Up" if stats.get(name) and stats[name].isup else "Down",
            "address": a.address,
            "family": a.family.name,
        }
        for name, addresses in psutil.net_if_addrs().items()
        for a in addresses
        if a.family in (socket.AF_INET, socket.AF_INET6)
    ]


@tool(
    "network.listeners",
    "Listening ports",
    "Network Diagnostics",
    "List this machine's TCP listeners, addresses and owning process IDs.",
    output="array",
)
def listeners():
    return [
        {"address": c.laddr.ip, "port": c.laddr.port, "pid": c.pid}
        for c in psutil.net_connections("tcp")
        if c.status == psutil.CONN_LISTEN
    ]


@tool(
    "localapi.health",
    "Local API health check",
    "Network Diagnostics",
    "Check a single localhost service, its listening process and the HTTP status of its health route.",
    [
        f("port", "Local service port", default="8000", required=True),
        choice("path", "Health route", ["/", "/health", "/healthz", "/ready"]),
    ],
    network=True,
    automated=True,
)
def localapi(port, path):
    number = int(port)
    if not 1 <= number <= 65535:
        raise ValueError("Enter a TCP port between 1 and 65535.")
    evidence = {"port": number, "route": path, "listeners": []}
    try:
        for item in listeners():
            if item["port"] == number:
                try:
                    item["process"] = (
                        psutil.Process(item["pid"]).name() if item["pid"] else None
                    )
                except psutil.Error:
                    item["process"] = None
                evidence["listeners"].append(item)
    except (PermissionError, psutil.AccessDenied):
        evidence["listener_status"] = (
            "Process details unavailable with current permissions."
        )
    conn = http.client.HTTPConnection(
        "127.0.0.1", number, timeout=lifecycle.remaining(3)
    )
    started = time.monotonic()
    try:
        conn.request("HEAD", path)
        response = conn.getresponse()
        evidence.update(
            status=response.status,
            reason=response.reason,
            elapsed_ms=round((time.monotonic() - started) * 1000),
        )
    except (OSError, http.client.HTTPException) as exc:
        evidence["connection_error"] = str(exc)
    finally:
        conn.close()
    return evidence


@tool(
    "network.routes",
    "Routing table",
    "Network Diagnostics",
    "Read the system routing table.",
    output="text",
)
def routes():
    args = (
        ["route", "print"]
        if os.name == "nt"
        else (
            ["netstat", "-rn"] if sys.platform == "darwin" else ["ip", "route", "show"]
        )
    )
    return command(args)


@tool(
    "env.inspect",
    "Environment inspector",
    "Environment Variables",
    "List variable names and inspect PATH entries. Values of other variables stay private.",
)
def env():
    return {"variables": sorted(os.environ), "path": os.get_exec_path()}


PATH = f("path", "File path", required=True)
DIR = f("path", "Directory", default=".", required=True)
REPO = f("repo", "Repository directory", default=".", required=True)


@tool(
    "files.list",
    "File browser",
    "File Management",
    "Browse a local directory and inspect file sizes and modification times.",
    [DIR],
    "array",
)
def list_files(path):
    rows = []
    profile = projects.get(store.scope.get()) if store.scope.get() else None
    for p in Path(path).expanduser().iterdir():
        try:
            if profile:
                projects.resolve(p, profile)
            s = p.stat()
            rows.append(
                {
                    "name": p.name,
                    "type": "Directory" if p.is_dir() else "File",
                    "bytes": s.st_size,
                    "modified": time.strftime(
                        "%Y-%m-%d %H:%M", time.localtime(s.st_mtime)
                    ),
                    "path": str(p.absolute()),
                }
            )
        except OSError:
            continue
        if len(rows) == 1000:
            break
    return sorted(rows, key=lambda r: (r["type"], r["name"].lower()))


@tool(
    "files.hash",
    "File checksum",
    "File Management",
    "Stream a local file into the selected digest algorithm.",
    [PATH, ALGO],
    "text",
)
def file_hash(path, algorithm):
    with Path(path).expanduser().open("rb") as file:
        digest = hashlib.new(algorithm)
        _stream(file, digest.update)
        return digest.hexdigest()


def _stream(source, write):
    size = os.fstat(source.fileno()).st_size
    done = 0
    lifecycle.progress(0, size, "bytes")
    while block := source.read(1024 * 1024):
        lifecycle.checkpoint()
        write(block)
        done += len(block)
        lifecycle.progress(done, max(size, done), "bytes")
    lifecycle.checkpoint()


@tool(
    "files.inspect",
    "File inspector",
    "File Management",
    "Read file metadata and preview the first 4 KiB.",
    [PATH],
)
def file_info(path):
    p = Path(path).expanduser()
    with p.open("rb") as stream:
        head = stream.read(4096)
    return {
        "name": p.name,
        "path": str(p.absolute()),
        "bytes": p.stat().st_size,
        "preview": head.hex(" ")
        if b"\x00" in head
        else head.decode("utf-8", errors="replace"),
    }


@tool(
    "files.copy",
    "Copy file",
    "File Management",
    "Copy to a new local file. The destination must be unused.",
    [PATH, f("destination", "Destination file", required=True)],
    permission="modify",
)
def copy_file(path, destination):
    target = Path(destination).expanduser()
    with Path(path).expanduser().open("rb") as src, target.open("xb") as dst:
        try:
            _stream(src, dst.write)
            dst.flush()
        except BaseException as exc:
            identity = os.fstat(dst.fileno())
            dst.close()
            try:
                if os.path.samestat(identity, target.stat()):
                    target.unlink()
                else:
                    exc.uncertain = True
            except OSError:
                exc.uncertain = True
            raise
    return {"saved": str(target)}


def git(repo, args, *, https=None):
    env = None
    options = []
    if store.scope.get():
        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper()
            in {
                "SYSTEMROOT",
                "SYSTEMDRIVE",
                "PATH",
                "PATHEXT",
                "WINDIR",
                "TEMP",
                "TMP",
                "LANG",
            }
        }
        env.update(
            GIT_CONFIG_NOSYSTEM="1",
            GIT_EDITOR="false",
            GIT_SEQUENCE_EDITOR="false",
            GIT_CONFIG_GLOBAL=os.devnull,
            GIT_TERMINAL_PROMPT="0",
            GIT_LITERAL_PATHSPECS="1",
            GIT_OPTIONAL_LOCKS="0",
            GIT_CEILING_DIRECTORIES=str(Path(repo).parent),
        )
        options = [
            "-c",
            "core.hooksPath=" + os.devnull,
            "-c",
            "core.fsmonitor=false",
            "-c",
            "submodule.recurse=false",
            "-c",
            "protocol.allow=never",
        ]
    if https is not None:
        import base64

        url, secret = https
        if env is None or not re.fullmatch(
            r"https://github\.com/[\w-]+/[\w.-]+\.git", url
        ):
            raise PermissionError("Choose an associated project on GitHub.")
        config = projects.resolve(Path(repo) / ".git" / "config").read_text(
            encoding="utf8"
        )
        if re.search(
            r"(?im)^\s*(?:\[\s*(?:url|http|protocol|include|credential)|(?:proxy|uploadpack|receivepack|sshcommand|helper|askpass|insteadof|pushinsteadof|extraheader)\s*=)",
            config,
        ):
            raise PermissionError(
                "Review custom Git transport configuration outside the workbench."
            )
        options.extend(
            [
                "-c",
                "protocol.https.allow=always",
                "-c",
                "http.followRedirects=false",
                "-c",
                "http.sslVerify=true",
                "-c",
                "credential.helper=",
            ]
        )
        if secret:
            auth = base64.b64encode(("x-access-token:" + secret).encode()).decode()
            env.update(
                GIT_CONFIG_COUNT="1",
                GIT_CONFIG_KEY_0="http." + url + ".extraHeader",
                GIT_CONFIG_VALUE_0="Authorization: Basic " + auth,
            )
    return command(
        [
            "git",
            "--no-pager",
            "-c",
            "color.ui=false",
            *options,
            "-C",
            str(Path(repo).expanduser()),
            *args,
        ],
        env=env,
    )


@tool(
    "git.status",
    "Repository status",
    "Git",
    "Show the current branch and working tree changes.",
    [REPO],
    "text",
)
def git_status(repo):
    return git(repo, ["status", "--short", "--branch"])


@tool(
    "git.inspect",
    "Repository explorer",
    "Git",
    "Read branches, commits, staged changes or working tree differences.",
    [
        REPO,
        choice(
            "view",
            "View",
            ["History", "Branches", "Working diff", "Staged diff", "Repository root"],
        ),
    ],
    "text",
)
def git_info(repo, view):
    args = {
        "History": ["log", "-30", "--oneline", "--decorate"],
        "Branches": ["branch", "--all"],
        "Working diff": ["diff", "--no-ext-diff", "--no-textconv"],
        "Staged diff": ["diff", "--cached", "--no-ext-diff", "--no-textconv"],
        "Repository root": ["rev-parse", "--show-toplevel"],
    }
    return git(repo, args[view])


@tool(
    "git.change",
    "Repository changes",
    "Git",
    "Stage a file, create a commit or manage a local branch.",
    [
        REPO,
        choice(
            "action",
            "Action",
            [
                "Stage",
                "Unstage",
                "Commit",
                "Create branch",
                "Switch branch",
                "Initialize",
            ],
        ),
        f("value", "File, branch or commit message"),
    ],
    "text",
    permission="modify",
)
def git_change(repo, action, value):
    if action != "Initialize" and (not value.strip() or value.startswith("-")):
        raise ValueError("Enter a file, branch name or commit message.")
    actions = {
        "Stage": ["add", "--", value],
        "Unstage": ["restore", "--staged", "--", value],
        "Commit": ["commit", "-m", value],
        "Create branch": ["branch", value],
        "Switch branch": ["switch", value],
        "Initialize": ["init"],
    }
    return git(repo, actions[action]) or f"{action} completed."


DB = f("path", "SQLite database file", required=True)


def query_database(path, statement, writable, *, metadata=False):
    uri = Path(path).expanduser().resolve().as_uri() + (
        "?mode=rwc" if writable else "?mode=ro"
    )
    conn = sqlite3.connect(uri, uri=True, timeout=lifecycle.remaining(3))
    try:
        conn.execute("PRAGMA trusted_schema=OFF")
        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 2000000)
        if not writable:
            conn.execute("PRAGMA query_only=ON")
        conn.set_authorizer(
            lambda action, arg, *_: (
                sqlite3.SQLITE_OK
                if metadata
                and not writable
                and action == sqlite3.SQLITE_PRAGMA
                and arg in {"table_info", "index_list"}
                else sqlite3.SQLITE_DENY
                if action
                in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH, sqlite3.SQLITE_PRAGMA)
                else sqlite3.SQLITE_OK
            )
        )
        deadline = time.monotonic() + lifecycle.remaining(5)
        next_poll = 0

        def check_query():
            nonlocal next_poll
            if time.monotonic() > next_poll:
                next_poll = time.monotonic() + 0.1
                try:
                    lifecycle.checkpoint()
                except (lifecycle.Cancelled, lifecycle.DeadlineExceeded):
                    return 1
            return int(time.monotonic() > deadline)

        conn.set_progress_handler(check_query, 2000)
        with conn:
            cursor = conn.execute(statement)
            columns = [d[0] for d in cursor.description or []]
            result, size, truncated = [], 0, False
            for row in cursor:
                converted = [v.hex() if isinstance(v, bytes) else v for v in row]
                size += len(json.dumps(converted))
                if size > 1000000 or len(result) >= 500:
                    truncated = True
                    break
                result.append(converted)
            return {
                "columns": columns,
                "rows": result,
                "truncated": truncated,
                "changed": conn.total_changes,
            }
    except sqlite3.OperationalError:
        lifecycle.checkpoint()
        raise
    finally:
        conn.close()


@tool(
    "sqlite.query",
    "SQLite query editor",
    "Databases",
    "Run a read-only query. The default query lists tables and their definitions.",
    [
        DB,
        f(
            "sql",
            "SQL statement",
            "area",
            "SELECT name, sql FROM sqlite_schema WHERE type = 'table' ORDER BY name;",
        ),
    ],
)
def sqlite_query(path, sql):
    return query_database(path, sql, False)


@tool(
    "sqlite.write",
    "SQLite write editor",
    "Databases",
    "Run one statement against a local SQLite database. A new path creates a database.",
    [DB, f("statement", "SQL statement", "area", required=True)],
    permission="modify",
)
def sqlite_write(path, statement):
    return query_database(path, statement, True)


@tool(
    "docker.list",
    "Docker resources",
    "Docker",
    "Inspect resources from the active Docker engine.",
    [
        choice(
            "view",
            "Resource",
            ["Containers", "Images", "Volumes", "Networks", "Resource usage"],
        )
    ],
    "array",
)
def docker_list(view):
    args = {
        "Containers": ["ps", "-a"],
        "Images": ["image", "ls"],
        "Volumes": ["volume", "ls"],
        "Networks": ["network", "ls"],
        "Resource usage": ["stats", "--no-stream"],
    }[view]
    out = command(["docker", *args, "--format", "{{json .}}"])
    return [json.loads(line) for line in out.splitlines() if line]


CONTAINER = f("container", "Container name or ID", required=True)


def check_name(s):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,249}", s):
        raise ValueError("Enter a valid resource name or ID.")


@tool(
    "docker.inspect",
    "Container inspection",
    "Container Inspection",
    "Read selected metadata or recent logs from a local container.",
    [CONTAINER, choice("view", "View", ["State", "Logs"])],
    "text",
)
def docker_inspect(container, view):
    check_name(container)
    args = (
        ["logs", "--tail", "150", container]
        if view == "Logs"
        else ["inspect", "--format", "{{json .State}}", container]
    )
    return command(["docker", *args])


@tool(
    "docker.control",
    "Container controls",
    "Docker",
    "Start, stop or restart a named container.",
    [CONTAINER, choice("action", "Action", ["start", "stop", "restart"])],
    "text",
    permission="modify",
)
def docker_control(container, action):
    check_name(container)
    return command(["docker", action, container])


@tool(
    "kube.contexts",
    "Kubernetes contexts",
    "Kubernetes",
    "Inspect locally configured cluster contexts.",
    output="text",
)
def contexts():
    return command(["kubectl", "config", "get-contexts"])


@tool(
    "kube.resources",
    "Cluster explorer",
    "Kubernetes",
    "Inspect Kubernetes resources using the selected context.",
    [
        choice(
            "resource",
            "Resource",
            ["pods", "namespaces", "deployments", "services", "events", "nodes"],
        ),
        f("context", "Context", hint="Empty uses the current context"),
        f("namespace", "Namespace"),
    ],
    "text",
    network=True,
)
def cluster(resource, context, namespace):
    args = ["kubectl", "--request-timeout=8s"]
    if context:
        args.append("--context=" + context)
    if namespace:
        args.append("--namespace=" + namespace)
    return command([*args, "get", resource, "-o", "wide"])
