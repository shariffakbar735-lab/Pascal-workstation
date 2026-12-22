"""Local project catalog. Only trusted adapters may enter or change scope."""

import json
import os
import re
import stat
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

import keyring

from . import permissions, store

MARKERS = {
    ".git": "Git",
    "package.json": "Node.js",
    "pyproject.toml": "Python",
    "requirements.txt": "Python",
    "Cargo.toml": "Rust",
    "go.mod": "Go",
    "pom.xml": "Java",
    "build.gradle": "Java",
    "CMakeLists.txt": "C/C++",
    "composer.json": "PHP",
    "Gemfile": "Ruby",
    "pubspec.yaml": "Dart",
}
SKIP = {
    ".git",
    "node_modules",
    "target",
    "dist",
    "build",
    "__pycache__",
    ".venv",
    "venv",
    ".cache",
}
DEFAULTS = dict(
    description="",
    environment="",
    environment_dir="",
    dependencies=[],
    references=[],
    repository=".",
    github="",
    github_account="",
    ai_context="",
    agents={},
    network=False,
    modifications=False,
    review_reads=False,
)
GLOBAL_ONLY = {
    "lab.capture",
    "lab.sockets",
    "lab.discovery",
    "lab.topology",
    "lab.wifi",
    "shell.open",
    "environment.install",
    "system.processes",
    "env.inspect",
    "network.listeners",
    "environment.guide",
}
AGENT_GRANTS = {
    "hash.text",
    "json.format",
    "text.transform",
    "python.syntax",
    "ip.calculate",
    "encoding.convert",
    "workflow.run",
}


def operator():
    if permissions.active_run.get() or permissions.active_caller.get():
        raise PermissionError("Project management requires a direct local operator.")


def _identity(p):
    s = p.stat()
    return str(s.st_dev), str(s.st_ino)


def get(pid, *, c=None, archived=False):
    if not pid or not isinstance(pid, str):
        raise PermissionError("Select a registered project.")
    if c is None:
        with store.db() as conn:
            return get(pid, c=conn, archived=archived)
    row = c.execute(
        "SELECT * FROM projects WHERE id=? AND owner=?",
        (pid, permissions.local_identity()),
    ).fetchone()
    if not row or (row["archived"] and not archived):
        raise PermissionError("Project unavailable or archived. Return to Global mode.")
    return {**dict(row), "profile": json.loads(row["profile"])}


def root(p):
    path = Path(p["root"])
    if (
        not path.is_dir()
        or path.resolve() != path
        or _identity(path) != (p["device"], p["inode"])
    ):
        raise PermissionError("Project root moved or changed. Review its registration.")
    return path


@contextmanager
def use(pid):
    if pid != store.scope.get():
        operator()
        if store.scope.get():
            raise PermissionError("Leave the current project before entering another.")
    if pid:
        get(pid)
    token = store.scope.set(pid)
    try:
        yield
    finally:
        store.scope.reset(token)


def _log(c, pid, event):
    c.execute(
        "INSERT INTO project_activity(project_id,time,actor,event) VALUES(?,?,?,?)",
        (pid, time.time(), permissions.local_identity(), event),
    )


def recent():
    operator()
    with store.db() as c:
        return [
            dict(r)
            for r in c.execute(
                """SELECT id,name,archived,opened,updated FROM projects
            WHERE owner=? ORDER BY archived,opened DESC,updated DESC""",
                (permissions.local_identity(),),
            )
        ]


def activity(pid):
    operator()
    with store.db() as c:
        get(pid, c=c, archived=True)
        return [
            dict(r)
            for r in c.execute(
                """SELECT time,actor,event FROM project_activity
            WHERE project_id=? ORDER BY id DESC LIMIT 100""",
                (pid,),
            )
        ]


def opened(pid):
    operator()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        p = get(pid, c=c)
        root(p)
        c.execute("UPDATE projects SET opened=? WHERE id=?", (time.time(), pid))
        _log(c, pid, "opened")
        return pid


def _link(p):
    info = p.lstat()
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & 0x400
    )


def _folder(value):
    if (
        not isinstance(value, str)
        or not value.strip()
        or value.startswith(("\\\\", "//"))
    ):
        raise ValueError("Select a local directory.")
    p = Path(value).expanduser()
    if not p.is_dir() or _link(p):
        raise ValueError("Choose an existing local folder without a link or junction.")
    p = p.resolve(strict=True)
    if p == p.parent or p.is_relative_to(store.data_dir().resolve()):
        raise PermissionError(
            "Choose a directory outside PASCAL data and below the drive root."
        )
    return p


def resolve(value, project=None):
    """Resolve both existing files and future destinations without following aliases."""
    if project is None and not store.scope.get():
        return Path(value).expanduser().resolve()
    base = root(project or get(store.scope.get()))
    raw = Path(value)
    if (
        (raw.drive and not raw.is_absolute())
        or raw.root
        and not raw.drive
        and os.name == "nt"
    ):
        raise PermissionError(
            "Use a project-relative path or an absolute path inside the project."
        )
    path = raw if raw.is_absolute() else base / raw
    if not path.is_relative_to(base) or ".." in path.parts:
        raise PermissionError("Path is outside the selected project.")
    check = base
    for component in path.relative_to(base).parts:
        if (
            ":" in component
            or component.endswith((" ", "."))
            or Path(component).is_reserved()
        ):
            raise PermissionError("Reserved project path.")
        check = check / component
        try:
            if _link(check):
                raise PermissionError("Project links and junctions are not followed.")
            item = check.stat()
            if not stat.S_ISDIR(item.st_mode) and (
                not stat.S_ISREG(item.st_mode) or item.st_nlink != 1
            ):
                raise PermissionError(
                    "Project access requires a regular unshared file."
                )
        except FileNotFoundError:
            break
    resolved = path.resolve()
    if not resolved.is_relative_to(base):
        raise PermissionError("Resolved path is outside the selected project.")
    return resolved


def _markers(path):
    found = []
    for name in MARKERS:
        marker = path / name
        if (
            marker.exists()
            and not _link(marker)
            and (marker.is_dir() if name == ".git" else marker.is_file())
        ):
            found.append(name)
    return found


def discover(directory):
    operator()
    if store.scope.get():
        raise PermissionError("Discover folders from Global mode.")
    start = _folder(directory)
    stack = [(start, 0)]
    found = []
    scanned = 0
    while stack and scanned < 500 and len(found) < 100:
        path, depth = stack.pop()
        scanned += 1
        try:
            if (
                _link(path)
                or not path.resolve().is_relative_to(start)
                or path.resolve().is_relative_to(store.data_dir().resolve())
            ):
                continue
            markers = _markers(path)
            if markers:
                found.append(
                    dict(
                        name=path.name,
                        root=str(path),
                        markers=markers,
                        technologies=sorted({MARKERS[m] for m in markers}),
                    )
                )
            if depth < 4:
                with os.scandir(path) as entries:
                    for n, entry in enumerate(entries):
                        if n >= 1000 or len(stack) >= 500:
                            break
                        if (
                            entry.name not in SKIP
                            and entry.is_dir(follow_symlinks=False)
                            and not _link(Path(entry.path))
                        ):
                            stack.append((Path(entry.path), depth + 1))
        except OSError:
            continue
    return found


def _text(value, n):
    if not isinstance(value, str) or len(value) > n or "\0" in value:
        raise ValueError(f"Expected text up to {n} characters.")
    return value.strip()


def _profile(p, updates):
    if not isinstance(updates, dict) or set(updates) - DEFAULTS.keys():
        raise ValueError("Unknown project setting.")
    data = {**DEFAULTS, **p.get("profile", {}), **updates}
    for key in ("network", "modifications", "review_reads"):
        if type(data[key]) is not bool:
            raise ValueError("Project permission switches must be boolean.")
    for key in (
        "description",
        "environment",
        "ai_context",
        "github",
        "github_account",
        "repository",
    ):
        data[key] = _text(data[key], 8000 if key == "ai_context" else 500)
    if data["github"] and not re.fullmatch(
        r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", data["github"]
    ):
        raise ValueError("Use owner/repository for the GitHub association.")
    if data["github_account"] and not re.fullmatch(
        r"[\w.-]{1,100}", data["github_account"]
    ):
        raise ValueError("Use an account name without a token.")
    if data["environment"] and not re.fullmatch(
        r"[\w .()+/-]{1,120}", data["environment"]
    ):
        raise ValueError("Use an environment label without variables or credentials.")
    for key in ("references", "dependencies"):
        items = data[key]
        if not isinstance(items, list) or len(items) > 150:
            raise ValueError("Use a list of up to 150 entries.")
        data[key] = list(dict.fromkeys(_text(v, 400) for v in items if v))
    if any(
        not re.fullmatch(r"@?[\w.-]+(?:/[\w.-]+)?(?:[=<>!~^@]+[\w.*+-]+)?", v)
        for v in data["dependencies"]
    ):
        raise ValueError(
            "Enter package names or simple version constraints, without URLs or tokens."
        )
    base = root(p)
    repo = resolve(data["repository"] or ".", p)
    if not repo.is_dir():
        raise ValueError("Repository folder must exist inside the project.")
    data["repository"] = str(repo.relative_to(base))
    if data["environment_dir"]:
        env = resolve(_text(data["environment_dir"], 400), p)
        if not env.is_dir():
            raise ValueError("Use an existing environment folder inside the project.")
        data["environment_dir"] = str(env.relative_to(base))
    data["references"] = [
        str(resolve(ref, p).relative_to(base)) for ref in data["references"]
    ]
    agents = data["agents"]
    if not isinstance(agents, dict) or len(agents) > 32:
        raise ValueError("Provide an agent ID to tool list mapping.")
    from .agents import MODEL, TOOLS

    for key, tools in agents.items():
        allowed = TOOLS | {MODEL} if re.fullmatch("[0-9a-f]{32}", key) else AGENT_GRANTS
        if (
            not re.fullmatch(r"[\w.-]{1,80}", key)
            or not isinstance(tools, list)
            or any(
                not isinstance(t, str)
                or (
                    t not in allowed
                    and not (
                        re.fullmatch("[0-9a-f]{32}", key)
                        and re.fullmatch(
                            r"ext\.[a-z][a-z0-9-]{1,26}\.[a-z][a-z0-9_]{0,22}\.v\d+", t
                        )
                    )
                )
                for t in tools
            )
        ):
            raise ValueError("Use explicitly supported local agent tools only.")
    return data


def register(name, directory, profile=None, *, imported=False):
    operator()
    if store.scope.get():
        raise PermissionError("Manage registrations from Global mode.")
    base = _folder(directory)
    if store.data_dir().resolve().is_relative_to(base):
        raise PermissionError("A project cannot contain PASCAL private data.")
    name = _text(name, 100)
    if not name:
        raise ValueError("Give the project a name.")
    dev, ino = _identity(base)
    p = dict(root=str(base), device=dev, inode=ino)
    cfg = _profile(p, profile if profile is not None else {})
    if imported:
        cfg.update(network=False, modifications=False, agents={}, ai_context="")
    pid = uuid4().hex
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        for row in c.execute("""SELECT location FROM kb_sources s JOIN kb_collections k ON k.id=s.collection
          WHERE k.pid='' AND s.kind!='URL'"""):
            path = Path(row[0])
            if base.is_relative_to(path) or path.is_relative_to(base):
                raise PermissionError(
                    "Remove overlapping Global knowledge sources before registering this project."
                )
        for item in c.execute("SELECT root,device,inode FROM projects"):
            existing = Path(item["root"])
            if (
                base.is_relative_to(existing)
                or existing.is_relative_to(base)
                or (dev, ino) == (item["device"], item["inode"])
            ):
                raise ValueError("This project overlaps another registered root.")
        now = time.time()
        c.execute(
            "INSERT INTO projects VALUES(?,?,?,?,?,?,?,1,0,?,?,NULL)",
            (
                pid,
                permissions.local_identity(),
                name,
                str(base),
                dev,
                ino,
                json.dumps(cfg),
                now,
                now,
            ),
        )
        _log(c, pid, "imported" if imported else "created")
    return get(pid)


def configure(pid, updates, name=None, revision=None):
    operator()
    if store.scope.get() and store.scope.get() != pid:
        raise PermissionError("Select this project first.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        p = get(pid, c=c)
        if revision is not None and revision != p["revision"]:
            raise ValueError("Project changed elsewhere. Refresh and try again.")
        cfg = _profile(p, updates)
        title = p["name"] if name is None else _text(name, 100)
        if not title:
            raise ValueError("Give the project a name.")
        c.execute(
            "UPDATE projects SET name=?,profile=?,updated=?,revision=revision+1 WHERE id=?",
            (title, json.dumps(cfg), time.time(), pid),
        )
        _log(c, pid, "configured")
        _invalidate(c, pid)
    return get(pid)


def _invalidate(c, pid):
    for row in c.execute(
        "SELECT approval_id FROM approvals WHERE project_id=? AND status IN ('pending','approved')",
        (pid,),
    ).fetchall():
        permissions.close_review(c, row[0])


def change_status(pid, action, confirmation=""):
    operator()
    if store.scope.get():
        raise PermissionError("Close the project before changing registration status.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        p = get(pid, c=c, archived=True)
        if c.execute(
            "SELECT 1 FROM objectives WHERE project_id=? AND finished IS NULL AND state!='planned'",
            (pid,),
        ).fetchone():
            raise PermissionError("Finish or cancel active agent objectives first.")
        if c.execute(
            """SELECT 1 FROM runs WHERE project_id=? AND state IN
                ('queued','validating','running','cancelling','recovery_required','unknown_outcome')
                OR (project_id=? AND state='approved' AND effect IS NOT NULL)""",
            (pid, pid),
        ).fetchone():
            raise PermissionError(
                "Finish active work and reconcile uncertain outcomes first."
            )
        if action == "remove":
            if not p["archived"] or confirmation != pid:
                raise PermissionError("Archive first and confirm the exact project ID.")
            _remove_keys(c, pid)
            for table in (
                "studio_versions",
                "studio_receipts",
                "studio_triggers",
                "extension_state",
                "extension_events",
                "extension_agents",
            ):
                c.execute("DELETE FROM " + table + " WHERE project=?", (pid,))
            c.execute("DELETE FROM infra_profiles WHERE project=?", (pid,))
            c.execute("DELETE FROM infra_reports WHERE project=?", (pid,))
            c.execute("DELETE FROM dev_profiles WHERE project=?", (pid,))
            c.execute("DELETE FROM dev_reports WHERE project=?", (pid,))
            c.execute("DELETE FROM security_assessments WHERE project=?", (pid,))
            c.execute("DELETE FROM network_reports WHERE project=?", (pid,))
            c.execute("DELETE FROM rm_grants WHERE project=?", (pid,))
            c.execute(
                "DELETE FROM kb_access WHERE kind='project' AND subject=?", (pid,)
            )
            for table in ("kb_collections", "kb_memory", "kb_profiles", "kb_history"):
                c.execute("DELETE FROM " + table + " WHERE pid=?", (pid,))
            c.execute("DELETE FROM agent_grants WHERE project_id=?", (pid,))
            c.execute("DELETE FROM schedules WHERE project_id=?", (pid,))
            c.execute("DELETE FROM docs WHERE project_id=?", (pid,))
            c.execute("DELETE FROM projects WHERE id=?", (pid,))
        elif action in {"archive", "restore"}:
            if action == "restore":
                root(p)
            else:
                _invalidate(c, pid)
            c.execute(
                "UPDATE projects SET archived=?,revision=revision+1,updated=? WHERE id=?",
                (int(action == "archive"), time.time(), pid),
            )
        else:
            raise ValueError("Unknown project operation.")
        _log(c, pid, action)
    return {"id": pid, "action": action}


def export_profile(pid):
    operator()
    if store.scope.get() and store.scope.get() != pid:
        raise PermissionError("Select this project first.")
    p = get(pid, archived=True)
    cfg = p["profile"]
    return {
        "format": "pascal-project-1",
        "name": p["name"],
        "profile": {
            k: cfg[k]
            for k in (
                "repository",
                "github",
                "github_account",
                "references",
                "environment",
                "dependencies",
            )
        },
    }


def credential_service(pid=None):
    pid = store.scope.get() if pid is None else pid
    return "PASCAL/" + pid if pid else "PASCAL"


def _remove_keys(c, pid):
    for row in c.execute(
        "SELECT name FROM docs WHERE project_id=? AND kind='credentials'", (pid,)
    ).fetchall():
        service = credential_service(pid)
        if keyring.get_password(service, row[0]) is not None:
            keyring.delete_password(service, row[0])


def git_boundary(repo, p, values):
    if repo != resolve(p["profile"]["repository"], p):
        raise PermissionError("Select the project's associated Git repository.")
    meta = resolve(repo / ".git", p)
    if not meta.exists():
        if values.get("action") == "Initialize":
            return
        raise PermissionError(
            "The associated folder has no independent Git repository."
        )
    if not meta.is_dir():
        raise PermissionError("Linked Git worktrees require Global mode.")
    for part in (
        "HEAD",
        "index",
        "objects",
        "refs",
        "logs",
        "config.worktree",
        "info/attributes",
    ):
        resolve(meta / part, p)
    for part in (
        "commondir",
        "objects/info/alternates",
        "objects/info/http-alternates",
    ):
        if resolve(meta / part, p).exists():
            raise PermissionError("Shared Git storage requires Global mode.")
    config = resolve(meta / "config", p)
    if config.exists():
        if config.stat().st_size > 262144:
            raise PermissionError("Review large Git configurations in Global mode.")
        text = config.read_text(encoding="utf-8", errors="replace")
        if re.search(
            r"(?im)^\s*(?:\[\s*(?:include|filter|diff|merge|credential|submodule|extensions)|(?:worktree|fsmonitor|hookspath|sshcommand|attributesfile|excludesfile|editor|signingkey|gpgsign)\s*=)",
            text,
        ):
            raise PermissionError(
                "Custom Git execution or external paths require Global mode."
            )
    if values.get("action") in {"Stage", "Unstage"}:
        file = resolve(repo / values["value"], p)
        if not file.is_relative_to(repo) or file.is_dir():
            raise PermissionError("Choose one in-project file for staging.")
        values["value"] = file.relative_to(repo).as_posix()


def _read(path):
    path = resolve(path)
    if not path.is_file() or path.stat().st_size > 1000000:
        raise ValueError("Choose a regular file up to 1 MB.")
    return path.read_text(encoding="utf-8-sig")


def manifest_data(path):
    import tomllib

    dependencies = set()
    issues = []
    base = Path(path)
    for filename in ("package.json", "requirements.txt", "pyproject.toml"):
        try:
            file = resolve(base / filename)
            if not file.is_file():
                continue
            text = _read(file)
            if filename == "package.json":
                raw = json.loads(text)
                names = list(raw.get("dependencies", {})) + list(
                    raw.get("devDependencies", {})
                )
            elif filename == "requirements.txt":
                names = text.splitlines()
            else:
                names = tomllib.loads(text).get("project", {}).get("dependencies", [])
            for item in names:
                match = re.match(r"^(@?[\w./-]+)(?:[<>=~!\[ ;]|$)", str(item))
                if match and not item.startswith(("-", "/", ".")):
                    dependencies.add(match.group(1))
        except (OSError, ValueError, AttributeError, TypeError):
            issues.append(filename + " could not be read safely")
    return dict(
        manifests=_markers(base), packages=sorted(dependencies)[:300], issues=issues
    )


def inspect_environment(profile):
    """Inventory the selected runtime without importing code or activating it."""
    location = profile.get("environment_dir")
    if not location:
        return {}
    path = resolve(location)
    result = {"directory": location, "packages": []}
    cfg = resolve(path / "pyvenv.cfg")
    if cfg.is_file():
        for line in _read(cfg).splitlines():
            key, _, value = line.partition("=")
            if key.strip() in {"version", "version_info"} and re.fullmatch(
                r"[0-9.]+", value.strip()
            ):
                result["python"] = value.strip()
                break
    candidates = [path / "Lib" / "site-packages", path / "node_modules"]
    lib = resolve(path / "lib")
    if lib.is_dir():
        candidates.extend(f / "site-packages" for f in lib.glob("python[0-9]*"))
    found = set()
    for site in candidates[:10]:
        site = resolve(site)
        if site.is_dir():
            for i, child in enumerate(site.iterdir()):
                if i >= 2000:
                    result["truncated"] = True
                    break
                if _link(child):
                    continue
                if child.name.endswith(".dist-info"):
                    found.add(child.name.removesuffix(".dist-info"))
                elif (
                    site.name == "node_modules"
                    and child.is_dir()
                    and not child.name.startswith(".")
                ):
                    found.add(child.name)
    result["packages"] = sorted(found)
    return result


def management(action, data):
    """Direct local commands shared by desktop and standalone CLI."""
    operator()
    pid = data.get("id", "")
    if store.scope.get() and (
        pid != store.scope.get()
        or action not in {"show", "configure", "activity", "export"}
    ):
        raise PermissionError("Use Global mode to manage other projects.")
    if action == "list":
        return recent()
    if action == "show":
        return get(pid, archived=True)
    if action == "discover":
        return discover(data["root"])
    if action in {"create", "import"}:
        portable = data.get("manifest")
        if portable is not None:
            if (
                action != "import"
                or not isinstance(portable, dict)
                or portable.get("format") != "pascal-project-1"
            ):
                raise ValueError("Choose a PASCAL project manifest.")
            return register(
                data.get("name") or portable["name"],
                data["root"],
                portable["profile"],
                imported=True,
            )
        return register(
            data.get("name") or Path(data["root"]).name,
            data["root"],
            data.get("profile"),
            imported=action == "import",
        )
    if action == "activity":
        return activity(pid)
    if action == "configure":
        return configure(pid, data["profile"], data.get("name"), data.get("revision"))
    if action == "export":
        return export_profile(pid)
    if action in {"archive", "restore", "remove"}:
        return change_status(pid, action, data.get("confirmation", ""))
    raise ValueError("Unknown project command.")


def invoke(args):
    if not args or args == ["list"]:
        return management("list", {})
    action, *params = args
    if action == "discover" and len(params) == 1:
        return management(action, {"root": params[0]})
    if action == "create" and len(params) == 2:
        return management(action, {"name": params[0], "root": params[1]})
    if action == "import" and len(params) in (1, 2):
        data = {"root": params[0]}
        if len(params) == 2:
            data["manifest"] = json.loads(_read(params[1]))
        return management(action, data)
    if action == "configure" and len(params) == 2:
        return management(action, {"id": params[0], "profile": json.loads(params[1])})
    if action == "remove" and len(params) == 3 and params[1] == "--confirm":
        return management(action, {"id": params[0], "confirmation": params[2]})
    if (
        action in {"show", "activity", "export", "archive", "restore"}
        and len(params) == 1
    ):
        return management(action, {"id": params[0]})
    raise ValueError(
        "Use projects list, create, discover, import, show, configure, activity, export, archive, restore or remove."
    )


def _origin(url):
    from urllib.parse import urlsplit

    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or parsed.username is not None
        or not parsed.hostname
        or not re.fullmatch(r"[A-Za-z0-9.-]+", parsed.hostname)
    ):
        raise PermissionError("Project tokens require a specific HTTPS service.")
    return f"https://{parsed.hostname}:{parsed.port or 443}"


def secret(action, name, origin="", value=""):
    operator()
    pid = store.scope.get()
    if not pid or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", name):
        raise PermissionError("Open a project and choose a short key name.")
    entry = "api." + name
    service = credential_service()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        get(pid, c=c)
        if action == "store":
            if (
                not isinstance(value, str)
                or not value
                or any(k in value for k in ("\r", "\n"))
            ):
                raise ValueError("Provide a non-empty bearer token.")
            info = {"origin": _origin(origin)}
            c.execute(
                "INSERT OR REPLACE INTO docs VALUES('credentials',?,?,?)",
                (entry, json.dumps(info), pid),
            )
        elif action == "forget":
            c.execute(
                "DELETE FROM docs WHERE kind='credentials' AND name=? AND project_id=?",
                (entry, pid),
            )
        else:
            raise ValueError("Choose store or forget.")
        c.execute(
            "UPDATE projects SET revision=revision+1,updated=? WHERE id=?",
            (time.time(), pid),
        )
        _invalidate(c, pid)
        _log(c, pid, "credential " + ("changed" if action == "store" else "removed"))
        if action == "store":
            keyring.set_password(service, entry, value)
        elif keyring.get_password(service, entry) is not None:
            keyring.delete_password(service, entry)
    return True


def token_for(token, url):
    if not token.startswith("@project:"):
        return token
    if not store.scope.get():
        raise PermissionError("A project token requires a selected project.")
    entry = "api." + token.partition(":")[2]
    info = store.items("credentials").get(entry)
    if not info or info["origin"] != _origin(url):
        raise PermissionError("No project token is bound to this service.")
    value = keyring.get_password(credential_service(), entry)
    if not value:
        raise PermissionError("The project token is unavailable.")
    return value
