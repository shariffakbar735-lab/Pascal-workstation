"""Development Workbench registry. All adapters are dispatched by the shared engine."""

import json
import os
import re
import socket

from . import dev_debug, documents, host, lifecycle, permissions, projects, store
from . import dev_files as files
from . import dev_process as process
from . import dev_services as services
from . import dev_state as db
from .engine import field as f
from .engine import tool
from .toolkit import choice

GROUP = "Development Workbench"
PATH = f("path", "Project path", required=True)
DIR = f("directory", "Working directory", default=".", required=True)
TOOL = choice("toolchain", "Toolchain", list(process.TOOLS))
SOURCE = [
    PATH,
    f("sha256", "Original SHA-256", required=True),
    f("text", "Edited source", "area"),
]
ACCOUNT = f(
    "account",
    "Project token name",
    hint="Use a project token bound to the exact service. Leave blank for public reads.",
)
ISSUE = f("number", "Issue or pull request number")
DB = f("profile", "Connection profile", required=True)
SQL = f("sql", "SQL statement", "area")
TASK = [
    choice("recipe", "Recipe", [*process.RECIPES, "Custom"]),
    TOOL,
    DIR,
    f("source", "Project source file"),
    f("arguments", "Additional arguments as a JSON array", default="[]"),
]
API = [
    choice("method", "Method", services.METHODS),
    f("url", "Endpoint URL", required=True),
    f("variables", "Non-secret environment values (JSON)", "area", "{}"),
    f("headers", "Headers", "area"),
    f("query", "Query parameters", "area"),
    f("token", "Project vault reference", hint="@project:name"),
    f("body", "Body", "area"),
]
KINDS = ["Toolchain", "Task", "Editor", "API", "Database"]
CONTEXT = ["Selected lines", "Report", "Git diff"]
HANDLERS = {}


def config(v):
    key = v["kind"]
    name = v["name"]
    if (
        not re.fullmatch(r"[a-zA-Z0-9_. -]{1,60}", name)
        or name in {"__proto__", "constructor", "prototype"}
        or name != name.strip()
    ):
        raise ValueError("Choose a short profile name.")
    if not re.fullmatch(r"\d{1,10}", v["revision"]):
        raise ValueError("Expected a numeric profile revision.")
    if key in {"Toolchain", "Editor"} and name != "selected":
        raise ValueError("Use the selected profile.")
    if v["action"] == "Remove":
        return None
    data = services.json_object(v["data"])
    if key == "Database":
        db.safe(json.dumps(data))
        return services.database(data)
    if key == "API":
        return services.template(data)
    if key == "Editor":
        if (
            set(data) != {"size", "tab", "wrap"}
            or data["wrap"] not in {"On", "Off"}
            or data["size"] not in {"12", "13", "14", "16", "18", "20"}
            or data["tab"] not in {"2", "4", "8"}
        ):
            raise ValueError("Choose valid editor preferences.")
    elif key == "Toolchain":
        options = {i["tool"]: i["choices"] for i in process.discover()["rows"]}
        if any(x not in options.get(k, []) for k, x in data.items()):
            raise ValueError("Select a detected executable path.")
    elif key == "Task":
        if (
            set(data) != {x["key"] for x in TASK}
            or data["recipe"] not in TASK[0]["choices"]
            or data["toolchain"] not in process.TOOLS
        ):
            raise ValueError("Invalid build recipe.")
        process.args_list(data["arguments"])
        db.path(data["directory"])
        if data["source"]:
            db.path(data["source"])
    db.safe(json.dumps(data))
    return data


def profile(**v):
    return db.settings(v["kind"], v["name"], config(v), v["revision"])


def home():
    p = db.project()
    return dict(
        project=p["name"],
        root=p["root"],
        revision=p["revision"],
        machine=socket.gethostname(),
        platform=os.name,
        environment=projects.inspect_environment(p["profile"]),
        profiles=db.profiles(),
        repository=p["profile"]["repository"],
        association=p["profile"]["github"],
        languages=files.LANG,
        recipes=list(process.RECIPES),
    )


def context(kind, path, start, end, sha256, run):
    if kind == "Selected lines":
        item = files.inspect(path)
        if sha256 != item["sha256"]:
            raise PermissionError("Source changed. Select it again.")
        lines = item["text"].split("\n")
        if not 1 <= int(start) <= int(end) <= len(lines):
            raise ValueError("Invalid line selection.")
        value = dict(
            path=item["path"],
            start=start,
            end=end,
            sha256=sha256,
            text="\n".join(lines[int(start) - 1 : int(end)]),
        )
    elif kind == "Git diff":
        text = host.git(services.repo(), ["diff", "--no-ext-diff", "--no-textconv"])
        if "[Output truncated]" in text or db.digest(text.encode()) != sha256:
            raise ValueError("Refresh this diff or select a smaller change.")
        value = dict(diff=text)
    else:
        value = db.report(run)
    if len(db.safe(json.dumps(value, ensure_ascii=False))) > 4800:
        raise ValueError("Select less context. Nothing was sent.")
    return value


def overview():
    from . import security

    folder = files.tree(".")
    config = [r for r in folder["entries"] if r["config"]]
    rows = []
    recipes = {
        ".py": "python",
        ".ts": "tsc",
        ".js": "node",
        ".rs": "cargo",
        ".java": "javac",
        ".cpp": "g++",
        ".c": "gcc",
        ".cs": "dotnet",
        ".go": "go",
    }
    installed = {r["tool"]: r["selected"] for r in process.discover()["rows"]}
    missing = set()
    for file in folder["entries"]:
        if file["directory"]:
            continue
        name = file["name"]
        tool = recipes.get(os.path.splitext(name)[1])
        if tool and not installed[tool]:
            missing.add(tool)
        if file["config"] and file["language"] in {"JSON", "TOML", "YAML"}:
            try:
                rows.extend(
                    dict(x, file=name) for x in files.inspect(name)["diagnostics"]
                )
            except (OSError, ValueError):
                continue
    for binary in sorted(missing):
        rows.append(
            dict(
                severity="Warning",
                source="Environment",
                message=binary + " not detected",
                suggestion="Select or install a working toolchain.",
            )
        )
    if (
        sum(1 for f in config if f["config"] in {"npm lock", "pnpm lock", "Yarn lock"})
        > 1
    ):
        rows.append(
            dict(
                severity="Warning",
                source="Packages",
                message="Multiple JavaScript lockfiles",
                suggestion="Confirm which package manager owns this project.",
            )
        )
    for r in list(db.reports())[:12]:
        rows.extend(dict(x, run=r["run"]) for x in r.get("diagnostics", [])[:8])
    for x in security.history("0")["findings"][:50]:
        if (
            x["status"] not in {"Resolved", "False positive"}
            and x["severity"] != "Informational"
        ):
            rows.append(
                dict(
                    severity=x["severity"],
                    source="Security Laboratory",
                    message=x["title"],
                    evidence=x["assessment"],
                    suggestion="Inspect the assessment before remediation.",
                )
            )
    return dict(
        configurations=config,
        diagnostics=rows,
        coverage="Root files, last twelve development records and current page of security findings. Refresh Git status separately.",
    )


def scope_target(kind, v):
    caps = set()
    target = kind
    if kind in {"tree", "home", "diagnostics", "search"}:
        caps.add("directory.read")
        if kind != "tree":
            caps.add("file.read")
        target = str(db.path(v.get("path", ".")))
    if (
        kind in {"open", "diff", "save", "file", "openapi"}
        or kind == "context"
        and v["kind"] == "Selected lines"
    ):
        p = db.path(v["path"])
        v["path"] = str(p)
        target = str(p)
        caps.add("file.read")
        if kind in {"save", "diff"}:
            files.replacement(**v)
            target += " · " + v["sha256"]
            if kind == "save":
                caps.add("file.modify")
        if kind == "file":
            _, q = files.operation(**v)
            if q:
                v["destination"] = str(q)
            changes = v["action"].startswith("New")
            caps.add("file.create" if changes else "file.modify")
            target = v["action"] + " · " + str(p) + (" → " + str(q) if q else "")
            if p.is_file():
                target += " · " + db.digest(files.raw(p))
    if kind == "context" and v["kind"] == "Report":
        target = db.report(v["run"])["run"]
    if kind in {"run", "verify", "package", "debug"}:
        caps.update(
            {
                "application.execute",
                "directory.read",
                "file.read",
                "file.modify",
                "network.access",
            }
        )
        target = process.target(kind, v)
        if kind == "package":
            caps.add("package.install")
        if kind == "debug":
            target += " · " + dev_debug.inputs(v)[1]
        if kind == "run" and v["source"]:
            target += " · " + db.digest(files.raw(db.path(v["source"])))
        target += " · project code runs with your OS privileges"
    if kind == "tools" and store.scope.get():
        caps.update({"file.read", "directory.read"})
    if kind == "profile":
        config(v)
        target = v["kind"] + " · " + v["name"] + " r" + v["revision"]
    if kind in {"query", "write", "credential"}:
        cfg = services.connection(v["profile"])
        target = json.dumps(cfg, sort_keys=True)
        if kind != "credential":
            services.statement(
                write=kind == "write", **{"view": "SQL", "table": "", **v}
            )
            if cfg["driver"] == "SQLite":
                caps.add("file.read")
                p = db.path(cfg["path"], database=True)
                if p.exists():
                    s = p.stat()
                    target += f" · {s.st_dev}/{s.st_ino} · {s.st_mtime_ns}"
            else:
                caps.add("network.access")
            if kind == "write":
                caps.add(
                    "file.modify" if cfg["driver"] == "SQLite" else "network.modify"
                )
    if kind == "request":
        origin, args = services.api_input(v)
        target = (
            args["method"]
            + " "
            + origin
            + (" · " + args["token"] if args["token"] else "")
        )
        if args["method"] not in {"HEAD", "GET"}:
            caps.add("network.modify")
    if (
        kind in {"git", "sync", "changes"}
        or kind == "context"
        and v["kind"] == "Git diff"
    ):
        caps.update({"file.read", "application.execute"})
        target = str(services.repo()) + " · " + (process.commit() or "no loose HEAD")
        if kind == "git":
            target += " · " + json.dumps(services.git_args(**v))
        if kind in {"git", "sync"}:
            caps.add("file.modify")
    if kind in {"sync", "github", "comment"}:
        if v["account"] and not re.fullmatch(services.ALIAS, v["account"]):
            raise ValueError("Use the project credential name.")
        if kind == "sync":
            services.reference(v["branch"])
        if kind == "comment":
            db.safe(v["message"])
        target += (
            " · " + services.association() + " · " + v["action"] + " · " + v["account"]
        )
        if kind == "comment" or v["action"] == "Push":
            caps.add("network.modify")
    return socket.gethostname() + " · " + target, caps


def policy(op, v, caller, project):
    key = op[4:]
    if not project and key != "tools":
        raise PermissionError("Open a project in Projects first.")
    if caller.kind not in permissions.DIRECT and not (
        caller.kind == "Agent"
        and (
            key == "context"
            or (
                getattr(permissions.agent_claim.get(), "tool", "") == "studio.node"
                and key in {"run", "diagnostics", "verify"}
            )
        )
    ):
        raise PermissionError("Use a direct operator or reviewed evidence assignment.")
    if key in {"debug", "credential"} and caller.kind != "GUI":
        raise PermissionError("Use the interactive desktop.")
    for name, value in v.items():
        if name not in {"text", "data", "sql", "body"} and len(value) > 8192:
            raise ValueError("Field exceeds development limits.")
        if name not in {"text", "password", "token", "data"}:
            documents.clean(value, 131072)
    return scope_target(key, v)


def recheck(key, v):
    target, _ = scope_target(key, v)
    with store.db() as c:
        rid = permissions.active_run.get()
        row = lifecycle._get(c, rid)
        lifecycle._stop(row)
        approval = permissions._load(c, permissions._key(c), row["approval_id"])
        if approval["execution_run_id"] != rid or approval["target"] != target:
            raise PermissionError("Target changed after review. Review again.")


def open_file(path):
    item = files.inspect(path)
    db.record("open", dict(target=item["path"]))
    return item


def changes():
    value = host.git(services.repo(), ["diff", "--no-ext-diff", "--no-textconv"])
    return dict(
        diff=db.redact(value),
        sha256=db.digest(value.encode()),
        status=db.redact(host.git(services.repo(), ["status", "--short", "--branch"])),
    )


def register(key, name, description, fields, handler, level="local", network=False):
    HANDLERS[key] = handler

    @tool(
        "dev." + key,
        name,
        GROUP,
        description,
        fields,
        permission=level,
        network=network,
    )
    def invoke(**v):
        if level != "local":
            recheck(key, v)
        return handler(**v)


register(
    "tools",
    "Language and Toolchain Manager",
    "Detected paths only. Use Verify to execute a version check.",
    [],
    process.discover,
)
register(
    "home", "Project workspace", "Inspect selected project and environment.", [], home
)
register(
    "tree",
    "Project Explorer",
    "Browse one directory.",
    [f("path", "Directory", default=".")],
    files.tree,
)
register(
    "open",
    "Source Editor",
    "Inspect local source and detect syntax.",
    [PATH],
    open_file,
)
register(
    "file",
    "Manage files",
    "Create, rename or delete one file or empty folder.",
    [
        choice("action", "Action", ["New file", "New folder", "Rename", "Delete"]),
        PATH,
        f("destination", "Sibling destination"),
    ],
    files.file,
    "modify",
)
register(
    "save",
    "Save source",
    "Compare original digest and atomically replace the selected file.",
    SOURCE,
    files.save,
    "modify",
)
register(
    "diff",
    "Preview edits",
    "Compare unsaved text against the same source revision.",
    SOURCE,
    files.diff,
)
register(
    "search",
    "Search project",
    "Literal search of bounded project files.",
    [
        f("query", "Search text", required=True),
        choice("mode", "Search", ["Name", "Content", "References", "Definitions"]),
    ],
    files.search,
)
register(
    "verify",
    "Verify toolchain",
    "Run a version command on the selected executable.",
    [TOOL],
    lambda **v: process.execute("verify", v),
    "modify",
)
register(
    "run",
    "Build and test",
    "Run a reviewed recipe as the current OS user. Output and changes may remain after cancellation.",
    TASK,
    lambda **v: process.execute("run", v),
    "modify",
)
register(
    "package",
    "Packages and environments",
    "Project venv or local package manager. Inspect partial changes before any retry.",
    [
        choice("action", "Operation", process.PACKAGES),
        DIR,
        f("value", "Package, version or script name"),
    ],
    lambda **v: process.execute("package", v),
    "modify",
)
register(
    "debug",
    "Interactive debugger",
    "Launch trusted project code under the selected debugger. No arbitrary evaluation.",
    [
        choice("adapter", "Adapter", ["Python", "Node.js"]),
        PATH,
        DIR,
        f("breakpoints", "Breakpoint lines"),
        f("watches", "Watch names"),
    ],
    dev_debug.debug,
    "modify",
)
register(
    "profile",
    "Save profile",
    "Configure one development profile in this project.",
    [
        choice("kind", "Kind", KINDS),
        f("name", "Profile name", required=True),
        choice("action", "Action", ["Save", "Remove"]),
        f("data", "Configuration", "area", "{}"),
        f("revision", "Revision", default="0"),
    ],
    profile,
    "review",
)
register(
    "history",
    "Development history",
    "Recent runs and result summaries.",
    [],
    db.history,
)
register(
    "report",
    "Development report",
    "Open saved execution evidence.",
    [f("run", "Execution ID", required=True)],
    db.report,
)
register(
    "diagnostics",
    "Development diagnostics",
    "Review configurations, security findings and recent failures.",
    [],
    overview,
)
register(
    "changes",
    "Changed files",
    "Inspect status and unstaged diff for this repository.",
    [],
    changes,
)
register(
    "git",
    "Branch and stash operations",
    "Only perform reviewed changes on the associated repository.",
    [
        choice("action", "Operation", services.GIT),
        f("value", "Branch or new remote name"),
    ],
    services.git,
    "modify",
)
register(
    "sync",
    "GitHub transfer",
    "One approved GitHub transfer using a github.com token alias when required.",
    [
        choice("action", "Transfer", ["Fetch", "Pull fast-forward", "Push"]),
        f("branch", "Branch", required=True),
        ACCOUNT,
    ],
    services.sync,
    "modify",
    True,
)
register(
    "github",
    "GitHub activity",
    "Read associated repository data using the selected api.github.com account.",
    [choice("action", "View", services.GITHUB), ISSUE, ACCOUNT],
    services.github,
    "review",
    True,
)
register(
    "comment",
    "GitHub review",
    "Publish an issue comment or pull request review comment.",
    [
        choice("action", "Action", ["Comment", "Review"]),
        ISSUE,
        ACCOUNT,
        f("message", "Comment", "area", required=True),
    ],
    services.github,
    "modify",
    True,
)
register(
    "request",
    "API Testing",
    "Reviewed request without redirects. Store only templates free of secrets.",
    API,
    services.request,
    "review",
    True,
)
register(
    "openapi",
    "OpenAPI inspector",
    "Inspect an OpenAPI 3 JSON or YAML document offline.",
    [PATH],
    services.openapi,
)
register(
    "query",
    "Database Explorer",
    "Read one statement or inspect a schema.",
    [
        DB,
        choice("view", "View", ["Tables", "Columns", "Indexes", "Rows", "SQL"]),
        f("table", "Table"),
        SQL,
    ],
    lambda **v: services.query(False, **v),
    "review",
)
register(
    "write",
    "Database change",
    "Commit one reviewed statement on a write-enabled profile.",
    [DB, SQL],
    lambda **v: services.query(True, **v),
    "modify",
)
register(
    "credential",
    "Database credential",
    "Store or forget a profile-specific credential in the OS vault.",
    [
        DB,
        choice("action", "Action", ["Store", "Forget"]),
        f("password", "Password", "password"),
    ],
    services.credential,
    "review",
)
register(
    "context",
    "Engineering evidence",
    "Read explicitly selected source lines, a report or a verified Git diff.",
    [
        choice("kind", "Selection", CONTEXT),
        f("path", "File"),
        f("start", "Start", default="1"),
        f("end", "End", default="1"),
        f("sha256", "Selection digest"),
        f("run", "Report ID"),
    ],
    context,
    "review",
)
