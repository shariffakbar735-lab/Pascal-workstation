# Development Workbench architecture

## Existing services and new boundaries

PASCAL already had a desktop workspace cache, a project registry, per-project storage and credentials, a native terminal, Git Manager, project manifest inspection and assertions, a CLI, a registered tool dispatcher, asynchronous jobs, a signed authorization ledger, a persisted lifecycle, supervised agent assignments, knowledge lookup and four worker operations. Network Laboratory contributed origin validation and a reviewed HTTP transport pattern. Security Laboratory contributed project-scoped findings. These services remain the owners of their data and policies.

The Development navigation entry is one cached workspace. Projects opens the same entry. CodeMirror, the explorer and task panels share the selected project and the existing desktop session. The shell remains in the workstation's terminal pane. The main stylesheet, icons, Command Center renderer and windowing framework remain unchanged.

| Service | Contract |
|---|---|
| `pascal/development.py` | Registers dev.* tools on import from the CLI shared by both desktop and console. Defines input fields, target identity, approval checks, saved profiles, evidence selection and combined diagnostics. |
| `dev_state.py` | Resolves project files through projects.resolve with additional credential exclusions. Separates sealed configuration and history by local identity, project ID and hostname. |
| `dev_files.py` | Bounded literal search, language and manifest recognition, syntax checks, BOM-preserving serialization, reviewed filesystem mutations and digest checks. |
| `dev_process.py` | Maps typed recipes to executable plus arguments, validates candidate paths and cwd, drains output, checks cancellation, parses test evidence, extracts diagnostics and associates results with the available Git revision. |
| `dev_debug.py` and `adapters/` | Launch a child inside a reviewed dev.debug run. Session, project, local identity, computer and run ID gate subsequent controls. |
| `dev_services.py` | Uses existing HTTP requests, Git command infrastructure, SQLite query gateway and project vault. Adds request template validation, GitHub REST operations, TLS server drivers and single-statement database policy. |
| `ui/development.js` and `development.css` | Implements workbench views, source buffers, navigation, reports, profile forms, status, debugger controls and explicit agent handoff. CSS is scoped under .dev. |

## Execution and trust

The UI submits the same tool ID and string fields as the CLI through the existing API. Desktop Jobs queues asynchronous executions. The engine normalizes fields, checks the caller, evaluates capabilities and binds the request to the current project revision. A pending review has an authenticated encrypted preview. Acceptance permits one matching invocation. The engine rechecks the target and the handler checks the signed execution association before a privileged action. Action-specific identifiers include the computer, exact process arguments, directory, executable metadata, selected environment and hashes of common manifests or selected source as applicable. The project is not frozen. Other scripts, local dependencies, network responses and the OS can still change during review.

Software builds, tests and package tools inherently run project-provided code. They require direct operator approval, network and modification permission. The adapter uses an explicit executable, argument array, selected cwd, filtered environment, separate capped pipes and no shell interpolation. A package manager or user program may itself spawn a shell. This is authorization, not an OS sandbox. Restrict access at OS level for untrusted work. Global native terminal restrictions remain in force. Custom recipes must be reviewed as arbitrary local code. Never pass secrets on a command line.

Execution limits, progress, cancellation, idempotency and shutdown remain in the existing lifecycle. Processes report start/end units and duration. No synthetic percent-complete indicator is generated. Output retention in memory is 192 KiB per stream. A line longer than 16 KiB is withheld from the standard results. History retains a bounded filtered trace for tests or failures, diagnostic rows, case summaries, common artifacts, action and duration. Captured logs may still contain unrecognized private data. Case parsing is best effort. A nonzero confirmed exit is a failed run, even if partial work was written. For uncertain side effects, the ledger requires inspection and manual reconciliation before an equivalent repeat. Termination attempts to kill the tracked child tree and cannot recall completed external work or guarantee removal of detached descendants. Executions have time, worker and output limits without hard OS CPU or memory quotas.

Debug sessions are transient. Python uses [bdb](https://docs.python.org/3/library/bdb.html) and Node uses a child-local [Inspector session](https://nodejs.org/api/inspector.html). Neither opens an incoming port. Commands are a fixed vocabulary over the child's standard input. Watches accept simple identifiers. Primitive values, stack depth and output are capped. A shutdown interrupts the original run. Debug snapshots are disposable and cannot be reattached after a restart.

Projects and independent tools keep their existing IDs. Development tasks require a direct local user. The interactive debugger and vault password form require GUI origin. Workflow and plugin callers cannot borrow direct approval. A supervised agent may receive only the new `dev.context` tool under explicit grants. Existing agent definitions and grants are preserved. A selection must match its source/diff hash, or identify a scoped saved report. Oversized or detected sensitive context is refused. A separate model operation and optional knowledge lookup follow existing agent policies. Existing `project.edit` uses its original-digest check. Its review now displays a unified diff. Suggestions do not mutate verified evidence.

## Persistence and migration

Schema 10 is an additive migration inside `store.initialize` and its existing BEGIN IMMEDIATE transaction. A collision before completion rolls back both table creations, the index and user_version. Prior schemas continue through their earlier migrations. Unknown future versions fail closed.

| Object | Identity and payload |
|---|---|
| dev_profiles | Primary key (owner, project, machine, kind, name), integer revision and sealed JSON. Toolchain, Editor, Task, API and Database share this format. |
| dev_reports | Primary key run, plus owner, project, machine, timestamp, operation and sealed JSON. |
| dev_history | Scope and timestamp index over dev_reports. |

Profile saves use expected revision and a 128-profile scope limit. Reports are associated with the shared run ID, capped at 250 per scope and 512 KiB each. History opt-out suppresses report storage. Clear History removes these reports with the existing project histories. Project removal purges development state. The ledger and lifecycle remain governed by their separate retention rules. Sealed content uses the existing agent encryption implementation, with associated data derived from its identity. Scope, profile names, timestamps and action metadata remain visible in SQLite. The hostname is a local namespace, not a cryptographic device identity. A computer rename changes visibility.

Development profiles contain non-secret settings and vault references. Database credentials use the existing project's OS credential service with a name derived from connection details. Changing endpoints creates a distinct key. API templates exclude raw bearer authentication and omit the reference on export. A Git transfer uses project Git configuration restrictions, HTTPS, disabled redirect following and a URL-bound [Git configuration](https://git-scm.com/docs/git-config) header. GitHub reviews use the existing bearer-token resolver and the [pull review endpoint](https://docs.github.com/en/rest/pulls/reviews). No OAuth service was added.

SQLite retains the existing statement authorizer, with two narrow read-only metadata operations. Server sessions use the [pg8000 driver](https://pypi.org/project/pg8000/) or [PyMySQL driver](https://pymysql.readthedocs.io/en/latest/modules/connections.html) with certificate and hostname verification. Access is limited by project policy, profile mode, operation and server account. Statement checks restrict command classes but cannot prove the behavior of arbitrary server functions. Responses are bounded at display time. PostgreSQL can buffer data in the client before that cap. The server remains responsible for independent resource limits and account permissions.

## Extension points

To add a locally supported build system, add toolchain detection, a typed recipe, manifest classification, explicit capability mapping, executable identity binding, result extraction and real fixture tests. Add a new debugger through the reviewed child boundary with a new adapter-specific input validator and tests for lifecycle, malformed events, cancellation and restart. Hardware compilation can use recipes. Device flashing, serial writes or external debug hardware require separate capability declarations, device identity and recovery policy before exposure. No hardware control or untrusted extension loader ships here.

Machine Manager remains the only route to enrolled workers. Neither worker package contains the controller workbench or SQL drivers. Future development dispatch would need authenticated worker-side tools, project mapping, file-access controls, a resource budget and separate action-scoped review. A reported executable on a worker is insufficient authorization.

## Editor reproducibility

The [CodeMirror bundle](https://codemirror.net/examples/bundle/) is delivered as local JavaScript with its license notices. The build source and pnpm lock are under `packaging/editor`. Node is needed for rebuilding the editor and for JavaScript execution. The desktop loads the packaged editor without a CDN or runtime package installation.

From the project root, use a disposable build directory in PowerShell.

```powershell
New-Item -ItemType Directory -Force -Path build/editor9 | Out-Null
Copy-Item -Path packaging/editor/* -Destination build/editor9
pnpm --dir build/editor9 install --frozen-lockfile --ignore-scripts
Push-Location build/editor9
try { node build.mjs ../../pascal/ui/vendor } finally { Pop-Location }
```

The Windows PyInstaller specification includes both child scripts. The source Python package includes them as package data. Worker packaging removes the desktop dependencies and verifies exclusions. Distribution tests compare UI bytes, adapters, code objects, archive contents and program checksums.
