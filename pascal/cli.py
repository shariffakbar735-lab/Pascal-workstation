import json
import os
import shlex
import sys
import threading
import time

from . import VERSION, automation, lifecycle, permissions, projects, store
from . import agent_runtime as agent_runtime
from . import ai_lab as ai_lab
from . import development as development
from . import durable as durable
from . import embeddings as embeddings
from . import engineering as engineering
from . import extensions as extensions
from . import (
    host as host,
)  # Register OS, Git, database and container tools for CLI-only sessions.
from . import infrastructure as infrastructure
from . import lab as lab
from . import memory as memory
from . import operations as operations
from . import remote as remote
from . import security as security
from . import studio as studio
from .engine import (
    REGISTRY,
    ExecutionRequest,
    catalog,
    execute_interactive,
    execute_request,
)

HELP = """PASCAL Workstation CLI

  pascal infra.home                       Inspect infrastructure and actions
  pascal dev.tools                        Find development toolchains
  pascal --project <id> dev.home           Inspect a project workspace
  pascal security.history                 List scoped security assessments
  pascal security.jwt --stdin token         Inspect a local token from standard input
  pascal lab.interfaces                    Sample network adapters
  pascal lab.dns --host example.org        Query the configured resolver
  pascal lab.history                       List scoped diagnostic reports
  pascal lab.report --report <id>          Review a saved report
  pascal machines list                     Inspect registered workers
  pascal machines serve <host> <port>      Run the authenticated controller
  pascal machines pending                  Review enrollment status
  pascal machines runs                     Inspect remote operations
  pascal remote.run --machine <id> --operation system.info
  pascal projects list                    List registered and recent projects
  pascal projects discover <directory>     Inspect local markers without importing
  pascal projects create <name> <folder>   Register an existing directory
  pascal projects import <folder> [file]   Register a directory or portable profile
  pascal projects show <id>                Inspect project metadata and settings
  pascal projects configure <id> <json>    Update project profile fields
  pascal projects activity <id>            Inspect project activity
  pascal projects export <id>              Print a portable profile
  pascal projects archive|restore <id>     Suspend or restore a registration
  pascal projects remove <id> --confirm <id>  Remove an archived registration only
  pascal --project <id> <command>          Run within one explicitly selected project

  pascal knowledge home                   Show scoped knowledge status
  pascal knowledge.search --text <query>  Search local documents and memory
  pascal knowledge.sync --source <id>     Synchronize an authorized source
  pascal knowledge memories               Inspect scoped memory
  pascal agents list                      List scoped agents and available grants
  pascal agents history <id>              Inspect agent executions and changes
  pascal objectives [id]                  List objectives or inspect a task graph
  pascal tools list                       List registered tools
  pascal tools describe <id>              Show input fields and permissions
  pascal system info                      Inspect this workstation
  pascal git status [directory]           Show repository status
  pascal dns lookup <host> [record]        Look up DNS records
  pascal hash sha256 <file>               Hash a local file
  pascal docker containers                List Docker containers
  pascal run <id> --field value           Run any registered tool
  pascal run <id> --input-json <object>   Supply a complete input object
  pascal run <id> --stdin text            Read a field from standard input
  pascal workflow run <name>              Execute a saved workflow
  pascal workflow import <name> <file>    Import steps from a JSON file
  pascal workflow list                    List saved workflows
  pascal script run <name>                Execute a saved tool script
  pascal script import <name> <file>      Import a PASCAL command script
  pascal schedule list                    Inspect recurring jobs
  pascal scheduler                        Run the scheduler without the GUI
  pascal alias <name> <tool.id>           Save a tool alias
  pascal console                          Open the interactive PASCAL CLI
  pascal gui                              Launch the desktop

  pascal approvals list                   List recent approval activity
  pascal approvals review <id>            Inspect and decide at a local terminal
  pascal runs list                        Show active and recent executions
  pascal runs show <id>                   Inspect one execution
  pascal runs events <id> [cursor]        Read ordered execution and child events
  pascal runs watch <id>                  Follow a run until review or completion
  pascal runs cancel <id>                 Request cancellation of a run tree
  pascal runs reconcile <id>              Confirm an uncertain external outcome
  pascal runs limits                      Show configured execution limits

Tool options include --timeout <seconds>, --idempotency-key <key> and --retry-of <id>.
Retry with the original fields. Only eligible read-only attempts can be retried.

For pending actions, review first and repeat the exact command with --approval-id <id>.
The legacy --approve switch cannot grant permission.
In the console, pipe output with | and chain successful commands with &&.
Use Up for session history and Tab to complete tool IDs in the desktop terminal.
"""


def _review(args, source):
    if source != "CLI":
        raise PermissionError(
            "Use Settings → Permissions for embedded terminal requests."
        )
    reviewer = permissions.Reviewer("CLI")
    if args == ["list"]:
        return reviewer.history()
    if len(args) != 2 or args[0] != "review":
        raise ValueError("Use approvals list or approvals review <id>.")
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise PermissionError(
            "Review requires an interactive terminal or the desktop Permissions workspace."
        )
    view = reviewer.inspect(args[1])
    token = view.pop("review_token", None)
    if token is None:
        return view
    print(json.dumps(view, indent=2, ensure_ascii=True))
    choices = {"cancel": "cancelled"}
    if view["status"] == "pending":
        choices.update(approve="approved", reject="rejected")
    decision = input(
        "Type " + " / ".join(choices) + " or press Enter to leave unchanged: "
    ).strip()
    if decision not in choices:
        return {"status": view["status"]}
    return reviewer.decide(args[1], choices[decision], token)


def _import(args, source, session):
    if (
        len(args) < 4
        or args[4:] not in ([], ["--approve"])
        and not (len(args) == 6 and args[4] == "--approval-id")
    ):
        raise ValueError(
            "Use workflow/script import <name> <file> [--approval-id <id>]."
        )
    kind, _, name, path = args[:4]
    if store.scope.get() and projects.get(store.scope.get())["profile"]["review_reads"]:
        raise PermissionError(
            "The project requires read review. Use the workflow or script editor to enter the definition."
        )
    document = projects.resolve(path).read_text(encoding="utf-8-sig")
    if kind == "workflow":
        document = automation.validate_steps(json.loads(document))
    else:
        automation.script_steps(document)
    encoded = json.dumps(document, allow_nan=False)
    if not name.strip() or len(name) > 100 or len(encoded) > 1000000:
        raise ValueError("Invalid name or document size.")
    approval_id = args[5] if len(args) == 6 else None
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        old = c.execute(
            "SELECT value FROM docs WHERE kind=? AND name=? AND project_id=?",
            (kind, name, store.scope.get()),
        ).fetchone()
        if not old:
            if approval_id is not None:
                raise PermissionError(
                    "The document selected for replacement no longer exists."
                )
            store.check_scope(c)
            c.execute(
                "INSERT INTO docs VALUES(?,?,?,?)",
                (kind, name, encoded, store.scope.get()),
            )
            return "Saved " + name

    def replace(name, document, previous):
        with store.db() as c:
            updated = c.execute(
                "UPDATE docs SET value=? WHERE kind=? AND name=? AND value=? AND project_id=?",
                (document, kind, name, previous, store.scope.get()),
            )
            if updated.rowcount != 1:
                raise PermissionError("The document changed during review.")
        return {}

    request = ExecutionRequest(
        kind + ".import",
        dict(name=name, document=encoded, previous=old[0]),
        source,
        approval_id=approval_id,
        session=session,
    )
    execute_interactive(request, replace)
    return "Saved " + name


def _runs(args, source):
    if source not in {"CLI", "Terminal"} or permissions.active_run.get():
        raise PermissionError("Local operator controls only.")
    if args == ["list"]:
        return lifecycle.runs()
    if args == ["limits"]:
        return lifecycle.limits()
    if len(args) >= 2:
        action, rid, *extra = args
        if action == "show":
            return lifecycle.runs(rid)
        if action == "events":
            return lifecycle.events(rid, extra[0] if extra else 0)
        if action == "cancel":
            return lifecycle.cancel(rid)
        if action == "watch" and source == "CLI":
            cursor = 0
            check_owner = time.monotonic() + 2
            while True:
                if time.monotonic() >= check_owner:
                    lifecycle.recover()
                    check_owner = time.monotonic() + 2
                row = lifecycle.runs(rid)
                batch = lifecycle.events(rid, cursor)
                for event in batch:
                    print(json.dumps(event), flush=True)
                    cursor = event["cursor"]
                if len(batch) == 300:
                    continue
                if row["state"] in lifecycle.FINAL | lifecycle.OPEN | {
                    "recovery_required"
                }:
                    return row["state"]
                time.sleep(0.25)
        if action == "reconcile":
            if source != "CLI" or not sys.stdin.isatty() or not sys.stdout.isatty():
                raise PermissionError(
                    "Use Execution History or an interactive local terminal."
                )
            print(json.dumps(lifecycle.runs(rid), indent=2))
            return lifecycle.reconcile(
                rid,
                input(
                    "After verifying the target type applied or not_applied: "
                ).strip(),
            )
    raise ValueError("Use runs list, show, events, watch, cancel, reconcile or limits.")


def invoke(argv, source="CLI", piped=None, *, session=""):
    args = list(argv)
    if args[:1] == ["pascal"]:
        args.pop(0)
    if not args or args[0] in ("help", "--help", "-h"):
        return HELP
    if args == ["--version"]:
        return VERSION
    if args[0] in {"--project", "projects"}:
        if source != "CLI" or store.scope.get() or permissions.active_run.get():
            raise PermissionError(
                "Select projects in the desktop workspace or standalone CLI."
            )
        if args[0] == "projects":
            return projects.invoke(args[1:])
        if len(args) < 3:
            raise ValueError("Use --project <id> <command>.")
        projects.opened(args[1])
        with projects.use(args[1]):
            return invoke(args[2:], source, piped, session=session)
    if args[:2] in (
        ["knowledge", "home"],
        ["knowledge", "memories"],
        ["knowledge", "inspect"],
        ["knowledge", "check"],
    ):
        if source != "CLI":
            raise PermissionError("Use Knowledge Manager or the standalone CLI.")
        from . import knowledge

        return knowledge.manage(args[1], {"id": args[2] if len(args) > 2 else ""})
    if args[0] == "machines" and source == "CLI":
        from . import machines

        return machines.invoke(args[1:])
    if args[0] in {"agents", "objectives"}:
        from . import agents, orchestration

        if source != "CLI":
            raise PermissionError("Use Agent Manager or the standalone CLI.")
        if args == ["agents", "list"]:
            return [
                {
                    "id": a["id"],
                    "name": a["config"]["name"],
                    "enabled": a["config"]["enabled"],
                    "tools": a["available"],
                }
                for a in agents.manage("list", {})["agents"]
            ]
        if args[:2] == ["agents", "history"] and len(args) == 3:
            return agents.manage("history", {"id": args[2]})
        if args[0] == "objectives" and len(args) <= 2:
            return orchestration.inspect(args[1] if len(args) == 2 else None)
        raise ValueError("Choose agents list, agents history <id> or objectives [id].")
    if args[0] == "approvals":
        return _review(args[1:], source)
    if args[0] == "runs":
        return _runs(args[1:], source)
    if args[:2] == ["tools", "list"]:
        return [
            {"id": t.id, "name": t.name, "network": t.network}
            for t in REGISTRY.scoped()
            if t.group != "Agent runtime"
        ]
    if args[:2] == ["tools", "describe"] and len(args) == 3:
        match = next((t for t in catalog() if t["id"] == args[2]), None)
        if match is None:
            raise ValueError("Unknown tool: " + args[2])
        return match
    if args in (["workflow", "list"], ["script", "list"]):
        return sorted(store.items(args[0]))
    if args == ["schedule", "list"]:
        return automation.schedules()
    if args[:2] in (["workflow", "import"], ["script", "import"]):
        return _import(args, source, session)
    if args[0] == "history":
        return store.history()
    if args[0] == "alias":
        if len(args) == 1:
            return store.items("alias")
        if len(args) != 3 or args[2] not in REGISTRY or not args[1].isidentifier():
            raise ValueError("Use alias <name> <registered.tool>.")
        store.save("alias", args[1], args[2])
        return "Alias saved."
    if args[:2] == ["run", "--help"]:
        return HELP
    values = {}
    aliases = store.items("alias")
    if args[0] == "run" and len(args) > 1:
        args.pop(0)
        id = args.pop(0)
    elif args[0] == "hash" and len(args) >= 3:
        _, algorithm, path, *args = args
        id, values = "files.hash", dict(algorithm=algorithm, path=path)
    elif args[:2] == ["docker", "containers"]:
        id, args = "docker.list", args[2:]
    elif args[0] in REGISTRY or args[0] in aliases:
        cmd = args.pop(0)
        id = aliases.get(cmd, cmd)
    else:
        id, args = ".".join(args[:2]), args[2:]
    if id not in REGISTRY:
        raise ValueError("Unknown command. Use 'tools list' or 'help'.")
    spec = REGISTRY[id]
    keys = [f["key"] for f in spec.fields]
    approval_id = None
    options = {}
    streamed = {}
    while args:
        word = args.pop(0)
        if word == "--approve":
            continue
        elif word in {"--timeout", "--idempotency-key", "--retry-of"}:
            option = word[2:].replace("-", "_")
            if not args or option in options:
                raise ValueError("Supply one value for " + word)
            options[option] = float(args.pop(0)) if option == "timeout" else args.pop(0)
        elif word == "--approval-id":
            if not args or approval_id is not None:
                raise ValueError("Supply one approval ID.")
            approval_id = args.pop(0)
        elif word == "--input-json" and args:
            obj = json.loads(args.pop(0))
            if not isinstance(obj, dict):
                raise ValueError("Expected a JSON object.")
            values.update(obj)
        elif word == "--stdin" and args and source == "CLI":
            value = sys.stdin.read(1000001)
            field = args.pop(0)
            streamed[field] = values[field] = value
        elif word.startswith("--") and args:
            values[word[2:]] = args.pop(0)
        else:
            key = next((k for k in keys if k not in values), None)
            if key is None or word.startswith("--"):
                raise ValueError("Unexpected argument: " + word)
            values[key] = word
    if piped is not None:
        dest = (
            "text"
            if "text" in keys
            else next((k for k in keys if k not in values), None)
        )
        if not dest:
            raise ValueError("This tool has no input for piped text.")
        values[dest] = automation.as_text(piped)
    if id in {"security.jwt", "security.crypto"}:
        for field in ("token", "key", "text"):
            if values.get(field) and values[field] != streamed.get(field):
                raise ValueError("Use the desktop or --stdin for sensitive input.")
    return execute_request(
        ExecutionRequest(
            id, values, source, approval_id=approval_id, session=session, **options
        )
    ).value


def console_line(line, source="Terminal", *, session=""):
    lexer = shlex.shlex(line, posix=True, punctuation_chars="|&")
    lexer.whitespace_split = True
    lexer.escape = ""
    lexer.commenters = ""
    current, piped, result = [], None, ""
    for token in [*lexer, None]:
        if token in ("|", "&&", None):
            if not current:
                raise ValueError("Enter a command between operators.")
            result = invoke(current, source, piped, session=session)
            piped = result if token == "|" else None
            current = []
        else:
            current.append(token if store.scope.get() else os.path.expandvars(token))
    return result


def main(argv=None):
    store.initialize()
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["gui"]:
        from .desktop import launch

        launch("--browser" in args)
        return 0
    if args == ["scheduler"]:
        print("PASCAL scheduler running. Press Ctrl+C to stop.", flush=True)
        try:
            automation.scheduler(threading.Event())
        except KeyboardInterrupt:
            pass
        return 0
    if args == ["console"]:
        try:
            import readline

            readline.parse_and_bind("tab: complete")
            readline.set_completer(
                lambda word, index: (
                    sorted(k for k in REGISTRY if k.startswith(word)) + [None]
                )[index]
            )
        except ImportError:
            pass
        while True:
            try:
                line = input("pascal> ").strip()
                if line in ("exit", "quit"):
                    break
                if line:
                    print(automation.as_text(console_line(line, "CLI")))
            except (EOFError, KeyboardInterrupt):
                break
            except Exception as e:
                print(str(e), file=sys.stderr)
        return 0
    try:
        print(automation.as_text(invoke(args)))
        return 0
    except permissions.PendingApproval as pending:
        print(json.dumps(pending.response()), file=sys.stderr)
        return 3
    except Exception as e:
        print(f"PASCAL: {e}", file=sys.stderr)
        return 1
