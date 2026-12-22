# PASCAL Phase 3 implementation and verification report

This historical report describes the prior distribution. See the [Phase 4 release report](PHASE-4-REPORT.md) for the current build.

**15 December 2026 · Persistent Project Management and Workspace Isolation · Windows x64**

Phase 3 adds a project catalog and Engineering workspace to the existing local workstation. The [consolidated plan](PHASE-3-PLAN.md) was written before implementation. The [architecture and roadmap](EXECUTION-ARCHITECTURE.md#phase-3-project-management-and-isolation) capture the design and the [operator guide](../README.md#projects-and-engineering) includes CLI examples and a sample test suite.

## Opening and upgrading

Open [PASCAL Workstation.exe](<../dist/PASCAL/PASCAL Workstation.exe>) with its adjacent supporting files or extract the entire [portable ZIP](../dist/PASCAL-Windows-x64.zip). Use **Home → Projects** to register an existing folder, including an empty folder for a new project. Choose **Discover** for a bounded, read-only marker search and **Import** to register a result. Existing saved items are in **Global mode**. The CLI uses `pascal --project <id> <command>`. Selection on one desktop does not change another desktop or the standalone CLI.

Before running the new build against current data, close older instances and schedulers. Back up the directory shown in **Settings → Storage**, including the private approval key. The application upgrades the database at initialization. Older executables may reject schema 4. A downgrade requires restoring the compatible application and backup together in a separate workspace. Credentials in the OS credential manager are separate from SQLite. Verification used disposable workspaces.

## Implementation inventory

| File | Responsibility |
|---|---|
| [projects.py](../pascal/projects.py), new | Account-owned project catalog, profiles, recent use, discovery, reference resolution, repository checks, package inventory, credentials, portable profiles and safe removal. |
| [engineering.py](../pascal/engineering.py), new | Register project dependency inspection, syntax diagnostics and declarative test suites in the existing registry. |
| [store.py](../pascal/store.py) | Transactional schema 4 migration, context-local project ID, scoped documents and activity. |
| [permissions.py](../pascal/permissions.py) | Enforce project boundary, intersect settings, require explicit operator grants and bind approval signatures, revision and history to the project. |
| [engine.py](../pascal/engine.py) | Re-evaluate scope at dispatch for project actions without an approval. Preserve the existing consumed-grant checks. |
| [lifecycle.py](../pascal/lifecycle.py) | Persist scope for run trees and isolate retries, idempotency reservations, controls, retention and event reads. |
| [jobs.py](../pascal/jobs.py) | Restrict asynchronous results and retry inputs to the submitting project and desktop. |
| [automation.py](../pascal/automation.py) | Scope saved schedules, due claims and dispatch. Carry the operator grant boundary into nested workflows. |
| [assistant.py](../pascal/assistant.py) | Project provider and OS credential namespace, explicit AI context and eligible operator tools. |
| [host.py](../pascal/host.py) | Skip unsafe entries during directory listing and constrain the environment of local project Git operations. |
| [toolkit.py](../pascal/toolkit.py) | Resolve an HTTPS-origin-bound project bearer token at request time. |
| [desktop.py](../pascal/desktop.py) | Trusted selection, generation checks, scoped commands, account-owned management operations, shell safeguards, approval and history views. |
| [cli.py](../pascal/cli.py) | Catalog commands, explicit scoped invocation, scoped file imports and embedded-terminal restrictions. |
| [projects.js](../pascal/ui/projects.js), new | Registration, read-only discovery, recent projects, switching, Engineering shortcuts, pinned paths, profile editor and project token management. |
| [index.html](../pascal/ui/index.html), [app.js](../pascal/ui/app.js) and [workspaces.js](../pascal/ui/workspaces.js) | Load the project workspace and integrate navigation, current identity, stale-request protection, checks and project settings using the existing UI components. The Command Center and stylesheet remain unchanged. |
| [test_projects.py](../tests/test_projects.py), new | 21 project integration, isolation, credential, Git, lifecycle and migration cases. |
| [test_execution_contract.py](../tests/test_execution_contract.py) and [test_lifecycle.py](../tests/test_lifecycle.py) | Advance schema assertions and reconstruct a pre-project migration fixture while retaining original approval and receipt checks. |
| [desktop_smoke.py](../tests/desktop_smoke.py) and [windows_package_smoke.py](../tests/windows_package_smoke.py) | Extend source and native desktop verification with project operations and boundary checks. |
| [README](../README.md), [architecture](EXECUTION-ARCHITECTURE.md), [Phase 2B report](PHASE-2B-REPORT.md), [Phase 3 plan](PHASE-3-PLAN.md) and this report | User instructions, design and roadmap, historical release annotation, plan and evidence. |
| [Windows distribution](../dist/PASCAL/), [CLI executable](../dist/PASCAL/pascal.exe), desktop executable and portable ZIP | Rebuilt application, bundled UI, libraries and licenses. No new runtime dependencies. |

## Architecture, migration and decisions

* Schema 4 adds `projects` and `project_activity`, indexed project IDs on existing runs, activity and approvals, and composite document and schedule keys. The migration copies old rows into the empty Global scope under the existing immediate transaction. Old signature inputs and unique receipt records remain valid. No project is inferred from an old file path.
* Each profile has a stable random ID, owner, canonical root and filesystem identity, settings revision, archive status, recency and activity. A selected project travels with background work and child calls. Switching reloads the frontend and invalidates stale requests. Saved workflows, scripts, database and repository bookmarks, API collections, schedules, approvals, run controls and retry caches are partitioned by scope.
* Network access, modifications and operator grants default to off. Approval of a mutation remains single-use. A project cannot override a disabled Global permission. Optional additional review applies to registered file, directory and network reads. The scoped terminal inherits the project. Machine-wide installers, unrestricted native shells and container or cluster controls require Global mode.
* Profile export includes the name, relative references, associated repository, GitHub labels, environment label and package declarations. It excludes absolute root, secrets, AI context, authority, agent grants, history, schedules, project files and saved workflow contents. Import requires a user-selected root and issues a new ID. Archive suspends jobs and invalidates open reviews. Removal requires archive and the exact project ID. It removes scoped working data and tracked credentials while retaining signed audit evidence and source files.

## Verification evidence

| Check | Actual result |
|---|---|
| Baseline | All 73 existing tests passed in 47.394 seconds. The Phase 2B desktop smoke test passed. |
| Final automated suite | `python -m unittest discover -s tests -q` passed **94 of 94 tests** in **306.424 seconds**. All 73 prior cases and 21 new cases ran. |
| Migration | Injected schema 3 DDL conflict rolled back. Repeat initialization preserved the original Global signature, workflow and schedule. A previously approved Global copy still executed once. Earlier legacy, concurrent upgrade, unsupported-schema and receipt tests passed. |
| Discovery and identity | A fixture with Python and Node markers produced a single candidate, skipped dependency folders and retained its original file timestamps. Import required a separate action. Two desktop sessions kept independent identities. Root replacement, overlapping registrations, traversal, outside paths, private state, hard links and a real Windows junction were refused. |
| Permissions and lifecycle | Changed project IDs failed signature validation. Other projects could not inspect or consume a grant or control another run. Revocation while queued prevented a file copy. Background work kept its original identity after switching. Stale UI writes and embedded scope changes were refused. Nested workflows could not enlarge AI tool grants. |
| Isolation and credentials | Matching names in different scopes retained separate workflows, scripts, saved items, activity, schedules and idempotency keys. Scoped history clearing left another project intact. An in-memory credential fixture verified isolation across equal provider endpoints and token aliases, HTTPS origin matching, removal and absence of fallback. AI requests used a simulated provider. |
| Engineering and project lifecycle | A real disposable Git repository resolved to the selected subfolder. Manifest and local environment inventory, syntax error locations, assertion results and child run IDs passed. Archive, restore, sanitized export, import and confirmation-gated removal preserved source files. |
| Source desktop smoke | Chrome exercised the actual frontend. Discovery, explicit import, profile editing, pinned file access and return to Global mode passed along with the existing terminal, workflow, setup, approval, progress, cancellation, settings, workspace and compact-layout checks. |
| Static checks | Ruff E9, F and I checks passed. Node parsed all three modified JS files. `pip check` found no broken requirements. |
| Windows package | The prior 170-file folder matched its original archive before replacement. PyInstaller 6.22.3 under Python 3.11.9 built the distribution after source tests passed. The real packaged CLI registered a project, hashed a file under its root and refused an outside file. Native WebView2 opened the same profile, disabled native shell access there and returned to Global mode. The original digest, approval, replay, progress and embedded PowerShell checks passed. PowerShell returned 2954. |
| Portable distribution | Generated after packaged verification. The ZIP passed CRC verification with **171 files**, **28.0 MiB**. SHA-256 is `E88BC0BDE0594DCDF3C5C1028C589DCC217DD2FD213B664B25A0DAE3DF1AB8F4`. |

During development the additional read-review test caught a missing directory capability. The policy and fingerprint coverage were corrected. The first Git assertion also expected the literal word “branch” in short status output. The test now compares the selected repository against Git's actual output and checks an in-repository marker.

## Limits and remaining risks

* This is local application-level isolation. Global mode retains the operator's direct OS authority. A hostile same-account process, modified application, compromised keyring or concurrent path replacement can defeat application checks. Filesystem validation cannot freeze external state. Use trusted repositories and keep the PASCAL data directory private.
* The desktop reloads on a project switch. Save unsaved form edits first. Active operations retain their original scope. The project catalog lists names and IDs for the owning operator to permit switching. No multi-user sharing or project membership system is included.
* Discovery checks recognized filenames within bounded depth and count, with no code execution. Registrations require existing directories and disallow overlapping roots. Unsupported repository layouts and custom Git configurations may require Global mode.
* GitHub association is local profile metadata. No GitHub account authorization, remote cloning or live synchronization was performed. Environment inspection inventories selected local package folders. It does not activate interpreters or install packages. The project test runner supports declarative PASCAL assertions and diagnostics support Python, JSON and TOML. Arbitrary repository test runners and interactive breakpoint debugging are outside this implementation.
* Keyring operations and SQLite cannot commit as a single transaction. The tests used a credential fixture and did not verify a live Windows credential vault or cloud service. Avoid putting secrets in portable labels, saved request bodies, query strings or free-text AI context. The explicit AI context is sent to the selected provider with a request.
* PyInstaller warned about missing `pycparser.lextab`, `pycparser.yacctab` and two OpenConsole UI library references, `ext-ms-win-uiacore-l1-1-0.dll` and `ext-ms-win-uiacore-l1-1-1.dll`. The native and terminal checks passed on this host. Clean-machine testing, cross-platform validation, live external integrations and an independent security audit remain outstanding.

The recommended next stage is project-scoped agent identity and supervised delegation, beginning with explicit grants and regression tests against these boundaries. No new agent runtime, remote worker or knowledge subsystem was started.

