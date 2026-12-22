"""Reviewed local build recipes. The shared engine owns lifecycle, policy and history."""

import json
import os
import re
import subprocess
import threading
import time
from pathlib import Path

import psutil

from . import dev_state as db
from . import lifecycle, permissions, projects, store

TOOLS = {
    "python": "Python 3 with pip and venv",
    "node": "Node.js LTS",
    "npm": "Node.js npm CLI",
    "pnpm": "pnpm CLI",
    "yarn": "Yarn CLI",
    "tsc": "TypeScript CLI",
    "gcc": "GCC",
    "g++": "G++",
    "clang": "LLVM Clang",
    "clang++": "LLVM Clang++",
    "cmake": "CMake",
    "ctest": "CMake CTest",
    "make": "GNU Make",
    "gdb": "GNU Debugger",
    "cargo": "Rust Cargo",
    "rustc": "Rust compiler",
    "java": "JDK",
    "javac": "JDK compiler",
    "mvn": "Apache Maven",
    "gradle": "Gradle",
    "dotnet": ".NET SDK",
    "go": "Go SDK",
    "git": "Git",
    "sqlite3": "SQLite command line",
    "bash": "Bash",
    "pwsh": "PowerShell Core",
    "ruff": "Python linter and formatter",
    "prettier": "HTML, CSS and JS formatter",
}
RECIPES = {
    "Python lint": ("ruff", ["check", "{file}"]),
    "Python format check": ("ruff", ["format", "--check", "{file}"]),
    "Web format check": ("prettier", ["--check", "{file}"]),
    "Bash syntax": ("bash", ["-n", "{file}"]),
    "Python coverage": (
        "python",
        ["-m", "pytest", "--cov", "--cov-report=term-missing"],
    ),
    "Python syntax": ("python", ["-m", "py_compile", "{file}"]),
    "Python wheel": (
        "python",
        ["-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-w", "dist", "."],
    ),
    "Python run": ("python", ["{file}"]),
    "unittest": ("python", ["-m", "unittest", "-v"]),
    "pytest": ("python", ["-m", "pytest", "-v", "--tb=short", "--color=no"]),
    "Node run": ("node", ["{file}"]),
    "Node check": ("node", ["--check", "{file}"]),
    "Node tests": ("node", ["--test", "--test-reporter=tap"]),
    "TypeScript": ("tsc", ["--pretty", "false"]),
    "Vite": ("npm", ["run", "build"]),
    "Cargo build": ("cargo", ["build"]),
    "Cargo test": ("cargo", ["test"]),
    "Cargo clean": ("cargo", ["clean"]),
    "Cargo dependencies": ("cargo", ["tree", "--offline"]),
    "CMake configure": ("cmake", ["-S", ".", "-B", "build"]),
    "CMake build": ("cmake", ["--build", "build"]),
    "CMake clean": ("cmake", ["--build", "build", "--target", "clean"]),
    "CMake rebuild": ("cmake", ["--build", "build", "--clean-first"]),
    "CTest": ("ctest", ["--test-dir", "build", "--output-on-failure"]),
    "Make": ("make", []),
    "Make clean": ("make", ["clean"]),
    "Make test": ("make", ["test"]),
    "Maven": ("mvn", ["package"]),
    "Maven test": ("mvn", ["test"]),
    "Maven rebuild": ("mvn", ["clean", "package"]),
    "Maven dependencies": ("mvn", ["dependency:tree"]),
    "Gradle": ("gradle", ["build"]),
    "Gradle test": ("gradle", ["test"]),
    "Gradle dependencies": ("gradle", ["dependencies"]),
    "Go build": ("go", ["build", "./..."]),
    "Go test": ("go", ["test", "-v", "./..."]),
    ".NET build": ("dotnet", ["build"]),
    ".NET test": ("dotnet", ["test", "--logger", "console;verbosity=normal"]),
    ".NET clean": ("dotnet", ["clean"]),
    "Gradle clean": ("gradle", ["clean"]),
    "Gradle rebuild": ("gradle", ["clean", "build"]),
    "Maven clean": ("mvn", ["clean"]),
    ".NET rebuild": ("dotnet", ["build", "--no-incremental"]),
    "C compile": ("gcc", ["{file}", "-o", "program"]),
    "C++ compile": ("g++", ["{file}", "-o", "program"]),
    "Java compile": ("javac", ["{file}"]),
    **{
        tool + " " + task: (tool, ["run", task])
        for tool in ("npm", "pnpm", "yarn")
        for task in ("build", "test", "clean")
    },
}
PACKAGES = [
    "Create .venv",
    "pip list",
    "pip check",
    "pip install",
    "pip update",
    "pip remove",
    "pip requirements",
    "pip project",
    "Cargo dependencies",
    "Maven dependencies",
    "Gradle dependencies",
] + [
    t + " " + a
    for t in ("npm", "pnpm", "yarn")
    for a in ("list", "install", "remove", "restore", "script")
]
LIMIT = 196608


def runtime(env):
    return Path(env) / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def discover(only=None):
    rows = []
    cfg = db.get("Toolchain", "selected", {}) if store.scope.get() else {}
    paths = [
        Path(p)
        for p in os.get_exec_path()
        if p and Path(p).is_absolute() and not p.startswith(("\\\\", "//"))
    ]
    envdir = None
    if store.scope.get():
        envdir = db.project()["profile"]["environment_dir"]
    for tool, label in TOOLS.items():
        if only and tool not in only:
            continue
        sub = {
            "npm": "npm/bin/npm-cli.js",
            "pnpm": "pnpm/bin/pnpm.mjs",
            "yarn": "yarn/bin/yarn.js",
            "tsc": "typescript/bin/tsc",
        }.get(tool)
        names = [tool]
        if tool == "python":
            names += ["python3", *[f"python3.{v}" for v in range(10, 16)]]
        found = []
        if tool == "python" and envdir:
            try:
                f = db.path(runtime(db.path(envdir, allow_meta=True)), allow_meta=True)
                if f.is_file():
                    found.append(str(f))
            except (ValueError, PermissionError, OSError):
                pass
        for directory in paths:
            for name in names:
                for ext in [".exe"] if os.name == "nt" else [""]:
                    p = directory / (name + ext)
                    if p.is_file() and os.access(p, os.X_OK):
                        found.append(str(p))
            if sub:
                for parent in (directory, directory.parent):
                    p = parent / "node_modules" / sub
                    if p.is_file():
                        found.append(str(p))
        if store.scope.get() and tool in {"tsc", "yarn", "pnpm"}:
            try:
                local = db.path("node_modules/" + sub)
                if local.is_file():
                    found.insert(0, str(local))
            except (ValueError, PermissionError, OSError):
                pass
        found = list(dict.fromkeys(found))[:24]
        configured = cfg.get(tool)
        selected = (
            configured
            if configured in found
            else None
            if configured
            else next(iter(found), None)
        )
        rows.append(
            dict(
                tool=tool,
                choices=found,
                selected=selected,
                configured=configured,
                status="Configured path missing"
                if configured and not selected
                else "Detected · verify"
                if selected
                else "Missing",
                guidance=label
                + " · install from its official distribution and refresh.",
            )
        )
    return dict(
        values={
            k: db.redact(v)
            for k, v in os.environ.items()
            if k
            in {
                "JAVA_HOME",
                "GOPATH",
                "CARGO_HOME",
                "RUSTUP_HOME",
                "VIRTUAL_ENV",
                "DOTNET_ROOT",
                "NODE_PATH",
            }
        },
        rows=rows,
        path=[str(p) for p in paths],
        variables=sorted(
            k
            for k in os.environ
            if k
            in {
                "JAVA_HOME",
                "GOPATH",
                "CARGO_HOME",
                "RUSTUP_HOME",
                "VIRTUAL_ENV",
                "DOTNET_ROOT",
                "NODE_PATH",
                "PATH",
            }
        ),
        environment=envdir,
    )


def args_list(text):
    try:
        args = json.loads(text or "[]")
    except ValueError:
        raise ValueError("Arguments must be a JSON array of strings.") from None
    if (
        not isinstance(args, list)
        or len(args) > 48
        or any(
            not isinstance(v, str) or len(v) > 1024 or re.search(r"[\r\n\x00]", v)
            for v in args
        )
    ):
        raise ValueError("Use up to 48 single-line arguments.")
    db.safe(" ".join(args))
    return args


def package(action, value, cwd):
    venv = db.project()["profile"]["environment_dir"]
    value = value.strip()
    if action == "Create .venv":
        folder = db.path(".venv")
        if folder.exists():
            raise ValueError(
                "The .venv destination already exists. Choose it in Project settings or inspect its contents."
            )
        return "python", ["-I", "-m", "venv", str(folder)]
    if action.startswith("pip "):
        if (
            not venv
            or not db.path(Path(venv) / "pyvenv.cfg", allow_meta=True).is_file()
        ):
            raise PermissionError(
                "Choose a project venv in Project settings before using pip."
            )
        if not db.path(runtime(venv), allow_meta=True).is_file():
            raise PermissionError("Selected environment has no Python interpreter.")
        if action in {"pip install", "pip update", "pip remove"} and not re.fullmatch(
            r"[\w][\w.-]*(?:==[\w.+-]+)?", value
        ):
            raise ValueError("Supply one package name, optionally pinned with ==.")
        return "python", [
            "-I",
            "-m",
            "pip",
            "--isolated",
            "--require-virtualenv",
            "--disable-pip-version-check",
            *{
                "pip list": ["list", "--format=json"],
                "pip check": ["check"],
                "pip install": ["install", value],
                "pip update": ["install", "--upgrade", value],
                "pip remove": ["uninstall", "-y", value],
                "pip requirements": ["install", "-r", "requirements.txt"],
                "pip project": ["install", "."],
            }[action],
        ]
    if action in RECIPES:
        return RECIPES[action]
    tool, cmd = action.split()
    if not db.path(cwd / "package.json").is_file():
        raise ValueError("Choose a directory with package.json.")
    if cmd != "script" and ":" in value:
        raise ValueError("Package URLs are not supported.")
    if cmd in {"install", "remove", "script"} and not re.fullmatch(
        r"(?:@[\w.-]+/)?[\w][\w.:-]*(?:@[\w.+~-]+)?", value
    ):
        raise ValueError("Enter one package or script name without flags or URLs.")
    return tool, {
        "list": ["list", "--depth=0"] if tool != "yarn" else ["list"],
        "install": ["install" if tool == "npm" else "add", value, "--ignore-scripts"],
        "remove": [
            "uninstall" if tool == "npm" else "remove",
            value,
            "--ignore-scripts",
        ],
        "restore": ["install", "--ignore-scripts"],
        "script": ["run", value],
    }[cmd]


def executable(tool):
    wanted = {tool, "node"} if tool in {"npm", "pnpm", "yarn", "tsc"} else {tool}
    paths = {x["tool"]: x["selected"] for x in discover(wanted)["rows"]}
    file = paths.get(tool)
    if not file:
        raise ValueError(
            tool + " is unavailable. Check toolchain paths and installation."
        )
    if tool in {"npm", "pnpm", "yarn", "tsc"} and Path(file).suffix.lower() != ".exe":
        if not paths.get("node"):
            raise ValueError("Install and verify Node.js first.")
        return [paths["node"], file]
    return [file]


def plan(kind, v):
    cwd = db.path(v.get("directory", "."))
    if not cwd.is_dir():
        raise ValueError("Select a project working directory.")
    if kind == "package":
        tool, args = package(v["action"], v["value"], cwd)
    elif kind == "verify":
        tool = v["toolchain"]
        args = (
            ["-version"]
            if tool in {"java", "javac"}
            else ["version"]
            if tool == "go"
            else ["--version"]
        )
    elif kind == "debug":
        tool = "python" if v["adapter"] == "Python" else "node"
        args = [str(db.path(v["path"]))]
    else:
        if v["recipe"] == "Custom":
            tool, args = v["toolchain"], []
            if tool in {"pwsh", "bash", "sqlite3"}:
                raise PermissionError(
                    "Use a reviewed recipe or the dedicated terminal or database tools."
                )
            if tool == "git":
                raise ValueError("Use Git Manager for Git commands.")
        else:
            tool, args = RECIPES[v["recipe"]]
        if "{file}" in args:
            if not v["source"] or not db.path(v["source"]).is_file():
                raise ValueError("Select an existing source file.")
            args = [str(db.path(v["source"])) if a == "{file}" else a for a in args]
        args = [*args, *args_list(v["arguments"])]
    cmd = executable(tool)
    if kind == "package" and v["action"].startswith("pip "):
        cmd = [
            str(
                db.path(
                    runtime(db.project()["profile"]["environment_dir"]), allow_meta=True
                )
            )
        ]
    if tool in {"npm", "pnpm", "yarn"} and any(
        a in {"-g", "--global", "--location=global"} for a in args
    ):
        raise PermissionError("Global package changes are not supported.")
    for x in cmd:
        db.safe(x)
    return cwd, [*cmd, *args]


def target(kind, v):
    cwd, argv = plan(kind, v)
    identity = []
    identity.append(db.project()["profile"]["environment_dir"])
    for name in (
        "package.json",
        "tsconfig.json",
        "pyproject.toml",
        "requirements.txt",
        "Cargo.toml",
        "Makefile",
        "CMakeLists.txt",
        "pom.xml",
        "build.gradle",
        "go.mod",
    ):
        p = cwd / name
        if p.is_file():
            p = db.path(p)
            if p.stat().st_size > 2097152:
                raise ValueError("Project manifest exceeds 2 MiB.")
            identity.append([name, db.digest(p.read_bytes())])
    for item in argv[:1] + [
        s
        for s in argv[1:2]
        if s.replace(chr(92), "/").endswith(
            ("pnpm.mjs", "npm-cli.js", "yarn.js", "typescript/bin/tsc")
        )
        and not s.startswith(("\\\\", "//"))
    ]:
        p = Path(item)
        if p.is_absolute() and p.is_file():
            s = p.stat()
            identity.append([s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns])
    return (
        str(cwd)
        + " · "
        + json.dumps(argv, ensure_ascii=False)
        + " · "
        + db.digest(permissions._canonical(identity))[:20]
    )


def environment():
    env = {
        k: v
        for k, v in os.environ.items()
        if k.upper()
        in {
            "SYSTEMROOT",
            "WINDIR",
            "SYSTEMDRIVE",
            "TEMP",
            "TMP",
            "TMPDIR",
            "PATH",
            "PATHEXT",
            "LANG",
            "COMSPEC",
            "JAVA_HOME",
            "DOTNET_ROOT",
            "PROGRAMFILES",
            "PROGRAMFILES(X86)",
            "COMMONPROGRAMFILES",
        }
    }
    env["PATH"] = os.pathsep.join(
        p
        for p in os.get_exec_path()
        if Path(p).is_absolute() and not p.startswith(("\\\\", "//"))
    )
    profile = db.project()["profile"]
    if profile["environment_dir"]:
        folder = db.path(profile["environment_dir"], allow_meta=True)
        exe = db.path(runtime(folder), allow_meta=True)
        if exe.is_file():
            env["VIRTUAL_ENV"] = str(folder)
            env["PATH"] = str(exe.parent) + os.pathsep + env["PATH"]
    env.update(
        PYTHONUTF8="1",
        PYTHONIOENCODING="utf-8",
        PYTHONNOUSERSITE="1",
        NO_COLOR="1",
        GIT_TERMINAL_PROMPT="0",
        PIP_DISABLE_PIP_VERSION_CHECK="1",
        CI="1",
        npm_config_global="false",
        DOTNET_CLI_TELEMETRY_OPTOUT="1",
    )
    return env


def terminate(proc):
    if proc.poll() is not None:
        return
    try:
        children = psutil.Process(proc.pid).children(recursive=True)
    except psutil.Error:
        children = []
    for child in reversed(children):
        try:
            child.kill()
        except psutil.Error:
            pass
    try:
        proc.kill()
        proc.wait(timeout=3)
    except (OSError, subprocess.TimeoutExpired):
        pass


def spawn(argv, cwd, **kw):
    return subprocess.Popen(
        argv,
        cwd=cwd,
        env=environment(),
        shell=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        **kw,
    )


def capture(argv, cwd):
    proc = spawn(
        argv,
        cwd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    buffers = [bytearray(), bytearray()]

    def drain(stream, buf):
        try:
            with stream:
                while block := stream.read1(16384):
                    buf.extend(block[: max(0, LIMIT + 1 - len(buf))])
        except OSError:
            pass

    readers = [
        threading.Thread(target=drain, args=pair, daemon=True)
        for pair in zip((proc.stdout, proc.stderr), buffers)
    ]
    for t in readers:
        t.start()
    try:
        while proc.poll() is None:
            lifecycle.checkpoint()
            try:
                proc.wait(timeout=0.1)
            except subprocess.TimeoutExpired:
                pass
    finally:
        terminate(proc)
        for t in readers:
            t.join(timeout=1)
    return dict(
        exit_code=proc.returncode,
        stdout=db.redact(buffers[0][:LIMIT].decode("utf8", "replace")),
        stderr=db.redact(buffers[1][:LIMIT].decode("utf8", "replace")),
        truncated=any(len(b) > LIMIT for b in buffers)
        or any(t.is_alive() for t in readers),
    )


def diagnostics(text, source):
    rows = []
    for line in text.splitlines():
        m = re.search(
            r"^(.{1,400}?)(?:\((\d+),\d+\)|:(\d+)(?::\d+)?):?\s*(.*(?:warning|error).*)",
            line[:1024],
            re.I,
        )
        py = re.search(r'File "([^"]+)", line (\d+)', line)
        if (
            m
            or py
            or re.search(
                r"(?i)\b(error|warning|conflict|failed|requires|incompatible)\b",
                line[:500],
            )
        ):
            rows.append(
                dict(
                    severity="Warning" if "warning" in line.lower() else "Error",
                    file=m[1] if m else py[1] if py else None,
                    line=int(m[2] or m[3]) if m else int(py[2]) if py else None,
                    message=line[:400],
                    source=source,
                    suggestion="Check the first failing location, toolchain and dependency versions.",
                )
            )
        if len(rows) >= 75:
            break
    return rows


def test_results(text):
    cases = []
    counts = dict(passed=0, failed=0, skipped=0, errored=0)
    for line in text.splitlines():
        m = re.match(
            r"(.{1,400}?) \.\.\. (ok|FAIL|ERROR|skipped|ignored|FAILED|expected failure|unexpected success)\b",
            line,
        )
        tap = re.match(r"(not ok|ok) \d+ - (.*)", line)
        other = re.match(
            r"(.+?::.+?) (PASSED|FAILED|SKIPPED|ERROR|XFAIL|XPASS)\b", line
        )
        go = re.match(r"\s*--- (PASS|FAIL|SKIP): (.*)", line)
        net = re.match(r"\s*(Passed|Failed|Skipped) (.+)", line)
        if m or other:
            name, state = (m or other).groups()
        elif tap or go or net:
            state, name = (tap or go or net).groups()
            if tap and re.search(r"#\s*(?:SKIP|TODO)", name, re.I):
                state = "skipped"
        else:
            continue
        key = {
            "ok": "passed",
            "passed": "passed",
            "pass": "passed",
            "error": "errored",
            "skipped": "skipped",
            "skip": "skipped",
            "ignored": "skipped",
            "xfail": "skipped",
            "expected failure": "skipped",
        }.get(state.lower(), "failed")
        counts[key] += 1
        if len(cases) < 250:
            cases.append(dict(name=name[:240], status=key))
    if not cases:
        summary = re.findall(
            r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)", text
        )
        if summary:
            total, f, e, s = map(int, summary[-1])
            counts = dict(passed=total - f - e - s, failed=f, errored=e, skipped=s)
        else:
            return None, []
    return counts, cases


def commit():
    try:
        root = db.path(db.project()["profile"]["repository"])
        projects.git_boundary(root, db.project(), {})
        head = projects.resolve(root / ".git" / "HEAD")
        if head.stat().st_size > 160:
            return None
        value = head.read_bytes()[:160].decode("ascii").strip()
        if re.fullmatch(r"ref: refs/[\w./-]+", value):
            ref = projects.resolve(root / ".git" / value[5:])
            if ref.stat().st_size > 100:
                return None
            value = ref.read_text().strip()
        return value if re.fullmatch("[a-f0-9]{40,64}", value) else None
    except (OSError, PermissionError, ValueError):
        return None


def artifacts(cwd):
    out = {}
    for name in (
        "dist",
        "build",
        "target",
        "bin",
        "out",
        "program",
        "program.exe",
        "__pycache__",
    ):
        try:
            base = db.path(cwd / name)
            if not base.exists():
                continue
            for i, p in enumerate(base.iterdir() if base.is_dir() else [base]):
                if i >= 60:
                    break
                if not projects._link(p) and p.is_file():
                    s = p.stat()
                    out[str(p.relative_to(cwd))] = [s.st_size, s.st_mtime_ns]
        except (OSError, PermissionError):
            continue
    return out


def execute(kind, v):
    cwd, argv = plan(kind, v)
    from .development import recheck

    recheck(kind, v)
    action = v.get("recipe") or v.get("action") or v["toolchain"]
    start = time.monotonic()
    old = artifacts(cwd)
    origin = commit()
    lifecycle.progress(0, 1, "steps")
    data = capture(argv, cwd)
    text = data["stdout"] + "\n" + data["stderr"]
    diags = diagnostics(text, action)
    counts, cases = test_results(text)
    artifacts_now = artifacts(cwd)
    ok = data["exit_code"] == 0
    if not ok and not diags:
        diags.append(
            dict(
                severity="Error",
                source=action,
                message="Process exited with code " + str(data["exit_code"]),
                suggestion="Review captured stderr and toolchain availability.",
            )
        )
    summary = dict(
        action=action,
        target=db.relative(cwd),
        commit=origin,
        revision=db.project()["revision"],
        outcome="succeeded" if ok else "failed",
        exit_code=data["exit_code"],
        elapsed=round(time.monotonic() - start, 3),
        fingerprint=db.digest(permissions._canonical(argv)),
        counts=counts,
        cases=cases,
        diagnostics=diags,
        diagnostic_count=len(diags),
        truncated=data["truncated"],
        artifacts=[
            dict(path=p, bytes=s[0])
            for p, s in artifacts_now.items()
            if old.get(p) != s
        ][:80],
    )
    if kind == "verify":
        summary.update(path=argv[0], usable=ok, version=text.strip()[:300])
    if kind == "package":
        summary["reconcile"] = (
            "Inspect the selected environment and lockfile before retry. No rollback is assumed."
            if not ok
            else "Run list and conflict checks. Select .venv in Project settings after creation."
        )
    if counts or not ok:
        summary["trace"] = text.strip()[-6000:]
    if counts:
        previous = next(
            (
                r
                for r in db.reports()
                if r.get("fingerprint") == summary["fingerprint"]
                and r.get("target") == summary["target"]
                and r.get("counts")
            ),
            None,
        )
        if previous:
            summary["comparison"] = dict(
                previous=previous["run"],
                delta={k: v - previous["counts"][k] for k, v in counts.items()},
            )
    lifecycle.progress(1, 1, "steps")
    report = db.record(kind, summary)
    if not ok:
        raise CommandFailure(report, data)
    return dict(report=report, **data)


class CommandFailure(RuntimeError):
    confirmed_exit = True

    def __init__(self, report, output):
        self.result = dict(report=report, **output)
        super().__init__(
            f"{report['action']} exited {report['exit_code']}. Review {report['run']} and inspect possible partial changes.\n"
            + (output["stderr"] or output["stdout"])[:2000]
        )
