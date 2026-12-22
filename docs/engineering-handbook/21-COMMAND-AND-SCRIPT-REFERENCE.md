# 21 Command and Script Reference

[Handbook](README.md) · [Previous](20-UI-AND-FRONTEND-ENGINEERING.md) · [Next](22-TESTING-AND-VERIFICATION.md)

[INFERRED] Use Windows PowerShell at the editable project root with Python 3.11 or newer. The following sequence combines documented commands with an explicit interpreter and a new profile. Use a clean development copy. Skip venv creation and installation when the environment already exists. Editable installation can write metadata and fetch dependencies. Keep the same shell to reuse the study profile.

```powershell
python --version
python -m venv .venv
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $py -m pip install -e .
$env:PASCAL_DATA_DIR = Join-Path $env:TEMP ('pascal-study-' + [guid]::NewGuid())
& $py -m pascal tools list
& $py -m pascal run hash.text --text PASCAL
& $py -m pascal gui
```

[B All Important Commands](appendices/B-ALL-IMPORTANT-COMMANDS.md) explains syntax, input, effects and stop conditions. [A All Scripts](appendices/A-ALL-SCRIPTS.md) enumerates runners and flags. [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) shows the exact focused test selection.

[SOURCE VERIFIED] CLI help below is a parser reference, including potentially destructive commands. Substitute only reviewed local arguments. No action is authorized by the help text.

[pascal/cli.py L34-L89](../../pascal/cli.py#L34-L89)

```text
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
```


### Approval and execution arguments

[pascal/cli.py L90-L106](../../pascal/cli.py#L90-L106)

```text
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
```

---

[Handbook](README.md) · [Previous](20-UI-AND-FRONTEND-ENGINEERING.md) · [Next](22-TESTING-AND-VERIFICATION.md)
