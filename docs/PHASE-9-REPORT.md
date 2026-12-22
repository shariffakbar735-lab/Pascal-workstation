# PASCAL Phase 9 · Universal Development Workbench

**Windows x64 · implementation and verification, 18–19 December 2026**

The workbench is available from **Development → Development Workbench** and **Projects → Open workbench**. It adds 27 registered tools. The editor, local builds, tests, Git, diagnostics, API and SQL features work without an AI provider. The existing pywebview desktop, project identities, workspace tabs, terminal pane, action review and job engine remain in place.

See the [operator guide and language matrix](DEVELOPMENT-WORKBENCH.md), [architecture and trust boundaries](DEVELOPMENT-ARCHITECTURE.md) and [complete test results](PHASE-9-TESTS.txt).

## Before launching

1. Check the storage path in the previous version's Settings → Storage or check the `PASCAL_DATA_DIR` override. The default on Windows is `%LOCALAPPDATA%\PASCAL`. Identify any separate worker homes.
2. Finish or cancel work, inspect pending operations, save edited files and close PASCAL desktops, CLI processes, listeners and workers. Back up the entire storage directory for each profile to a separate, protected location. Include the SQLite database, sidecars and key files. Retain the OS account and its Credential Manager entries. The preserved Phase 8 application is a program backup only.
3. Use `dist\PASCAL\PASCAL Workstation.exe`, or extract the complete `dist\PASCAL-Windows-x64.zip` to a separate folder. Keep `_internal` and both executables together. Edge WebView2 Runtime is required. First GUI, CLI or worker use migrates that profile to schema 10. The release checks used disposable profiles. They did not migrate the user's live profile.
4. Select a project. For editing, enable individually approved modifications in Project settings before opening the source. For trusted processes, enable project network and modifications and inspect the exact action before approval. Refresh tool discovery after installing a runtime.
5. To revert, stop all processes, preserve the upgraded profile separately and restore the entire matching pre-upgrade backup with `dist\Phase-8`. Never open the upgraded database with a previous release.

## What changed

| Area | Delivered behavior |
|---|---|
| Project Explorer and editor | Breadcrumb directory browsing, recent files, literal name/content search, configuration and lockfile labels, previews, Git status snapshot, creation, rename and confirmed deletion. CodeMirror 6 with 18 syntax modes including TSX, tabs, folding, search and replacement, local completion, multiple selections, shortcuts, saved preferences, syntax indicators and reviewed saves. |
| Toolchains and environments | Detect candidate paths, select per project, verify by running the version command, inspect PATH and selected variables. Create and select a venv, use isolated pip, inspect manifests and run project package managers. Approved project-local changes and the existing system installer entry points are retained. |
| Builds and tests | Named configurations, working directory, tool-specific recipes and direct argument arrays. Capped streams, diagnostic locations, real exit status, discovered artifacts, available Git commit, test case parsing, comparisons and saved summaries. User cancellation and timeouts preserve uncertain outcomes for inspection. |
| Debugging | Python bdb and Node Inspector child adapters controlled from the reviewed desktop job. Breakpoint lines, step over/into/out, pause, continue, simple watches, stack, scoped variables and cancellation. Controls are limited to the live session. |
| Git and GitHub | Shared Git Manager plus fast-forward merge, local rebase/abort, stash/apply, conflicts and configured GitHub transfers. Project vault aliases support separate accounts and service origins. REST views cover issues, pulls, reviews, changed files and CI runs. Comments and COMMENT reviews require approval. |
| API and SQL | Named templates and environment substitutions, all six requested HTTP verbs, JSON formatting, OpenAPI 3 inspection, history and template transfer. SQLite, PostgreSQL and MySQL profiles, schema inspection, SQL editor, read mode, individual reviewed writes, result tables, filtered export and history fingerprints. |
| Diagnostics and AI | Saved syntax findings, process and package issues, missing toolchains, Git snapshots and scoped Phase 8 findings. Explicit dev.context selection of saved lines, report or diff. Existing supervised agents, provider grants, knowledge lookup and guarded edits with diff review. Existing agent identities retain their prior configuration. |
| Machines and future tools | Machine Manager inventory and assessed permissions are visible. The selected execution host is local. The four remote inspection operations remain unchanged. The architecture describes recipe, debugger and hardware capability extension points. |

### Integration and persistence

The dispatcher handles GUI, CLI and project-console requests. Only direct operators can launch development processes. Agent evidence requires a specific grant. The desktop queues the same jobs, streams lifecycle events and issues session-bound debug controls. There is no second shell, scheduler, provider login or worker execution path. Project files use the existing canonical path checks and additional sensitive-path exclusions. Signed reviews include operation-specific identity. Source saves check the original digest and use a same-directory replacement. Debugger and credential entry are desktop-only.

SQLite schema 9 → 10 adds `dev_profiles`, `dev_reports` and the `dev_history` index in the existing immediate transaction. The first table stores revision-checked settings, the second holds bounded evidence by run. Both are scoped to local identity, project and host with sealed JSON. Clear History removes saved development evidence. Removing a project removes its development records. Profile names, operation metadata and scope identifiers remain visible. Passwords use the OS vault. No existing tables were dropped in the production migration.

## Verification

**244/244 tests passed in 432.161 seconds, with zero failures, errors or skips. All 215 Phase 8 test names passed again, alongside 29 new workbench tests. The isolated Phase 8 baseline passed 215/215 in 191.598 seconds.** The detailed evidence file contains the complete baseline, final run, native and browser results, auxiliary checks, build warnings, migration logs, release checks and hashes. Smokes and repeated tests are counted separately.

| Check | Actual evidence |
|---|---|
| Editor | Loaded the staged offline bundle in Chromium. All 18 languages produced highlighted tokens. Tested fold/unfold, jump, indentation, multiline replacement, undo, read-only enforcement and JSON diagnostics. Chrome and WebView2 also opened two files, found text, showed an edit diff, approved a save and verified CRLF bytes. |
| Real Python | Python 3.11.9 compilation and execution, unittest discovery, an individual test, intentional failures/errors, skip and comparison. Created disposable virtual environments and inspected packages and conflicts. Installed pytest 8.4.2 via a local wheelhouse, obtained one pass and one intentional skip in a fixture suite, ran a single node ID and removed pytest. The skip belongs to the sample project. |
| Real JavaScript and TypeScript | Node 24.22.3 ran scripts and a TAP test. pnpm 11.25.0 ran a build script and generated an output artifact. Project-local TypeScript 5.9.3 compiled a valid program, Node executed the output and a bad type produced TS2322. CodeMirror was bundled locally using esbuild and a locked dependency graph. |
| Real debugging | Real Python and Node sessions paused, stepped, inspected a stack and watch and completed with expected output. Checked session mismatch, invalid controls, pause and termination. A separate TypeScript fixture ran directly in Node and stopped on source lines with a watch. Python stepping was verified in WebView2. Node's repeated post-fix collection checks passed six times. |
| Local Git | Git 2.56.0.windows.4 initialized a temporary repository, staged and committed, created a branch, read history, inspected working differences, stashed and restored changes and associated a run with a commit. |
| Network and GitHub | Loopback HTTP server received GET, HEAD, POST, PUT, PATCH and DELETE with query substitution. Validated header filtering, origin-only history, secret rejection and offline OpenAPI parsing. GitHub REST and transfer calls used deterministic fixtures. No live GitHub credentials, publication, fetch, pull, push or CI request was used. |
| Databases | Real SQLite writes, constraint failure, schema, indexes, rows, masked values, read-only restrictions, filtered history and packaged CLI reopening. PostgreSQL and MySQL driver connections were mocked. Verified connection arguments, read-only transaction, rollback and closing. Live Windows Credential Manager tested with a temporary database credential, cross-project denial, plaintext scan and deletion. |
| Supervised AI | Exercised grant denial, authorized evidence, selection digest, oversize refusal and disallowed process access. A loopback model fixture proposed a replacement. Inspected the actual before/after diff prior to approval and confirmed the dependent task ran. No external model was invoked for qualification. |
| Desktop regressions | Existing Chrome desktop checks, native WebView2 and CLI parity, interactive PowerShell, Windows vault, knowledge interruption/recovery, project scope, agents, both laboratories and worker enrollment passed. Command Center render code, base CSS, icons and workstation SVGs matched Phase 8. |
| Upgrade safety | A real Phase 8 CLI fixture contained a project, network report and security findings. A forced schema collision rolled back. Two starts with the extracted CLI preserved all 54 old tables, integrity and foreign keys. Prior reports were readable. Separate tests preserved enrolled worker state, reconnected with the same key and tested revocation. The Phase 7 fixture also upgraded and retained its 51 old tables. |
| Packaging | PyInstaller 6.22.3, pywebview 6.2.1. Both workstation executables matched 45 compiled project modules each. The 20 UI assets and two adapters matched source. The Windows workstation ZIP matched all 815 files, bytes and CRCs. The Windows worker ZIP contained 128 entries and matched 25 modules. The Linux source archive had 31 files. Both the native worker and source worker ran on Windows with a loopback controller using independent identities, approvals and concurrent digest results. |

### Corrections during qualification

- A preliminary regression run overlapped the first CLI edit and failed one shell exit-code check. A separate baseline reconstructed the original modules, compared compiled code to Phase 8 and passed 215/215. The final run includes those original tests.
- Early test assumptions about overlapping roots, cancellation, immediate retries and SQLite fixture cleanup were corrected. The application denies overlapping registrations and requires reconciliation after uncertain effects. The tests check both the underlying cancellation or timeout code and blocked duplicates.
- The large-output stress test exposed a slow credential-pattern search. The stalled run was stopped. The search now starts once per scheme-like sequence and overly long output lines are withheld. Added credential and long-line regressions.
- The Node test read a finished ledger row before the job future exposed its result. It now waits for the same ready flag as the UI. An earlier session ended mid-suite. Only the complete rerun is counted. Native qualification also required refreshing a stale project revision after the test directly changed two vault entries. The staged editor test checks the EOF point diagnostic and its visible gutter marker.

## Release files

| Path | SHA-256 |
|---|---|
| `dist/PASCAL/PASCAL Workstation.exe` | `2911EA397340BCA324E39C55E195C579135F97F00E93529B5BAF3500601147A9` |
| `dist/PASCAL/pascal.exe` | `6E8BDEB54C783D535216D73FEC444C5D19897910C3BE2AB5FC4E775B069D7EF3` |
| `dist/PASCAL-Windows-x64.zip` | `2B39B579DFB7056F7D736D004A5A83DC095AB1442929DC3888F6BF39F818D87B` |
| `dist/PASCAL-Worker-Windows-x64.zip` | `DB6F1159B97228D782F5F250FEDAD5AF027E03594B75DE076FB79F1CDD2A8CAF` |
| `dist/PASCAL-Worker-Linux-source.tar.gz` | `4D7EEC92B415C562408A9B7EA56A7551E36D3165B407F97A1A76E6405999147A` |

The published launch folder and archives match all 946 files in `dist/Phase-9` by relative name and SHA-256. The update added 634 files and replaced 15. Most new files are timezone database resources used by the packaged dependencies. The complete previous release remains in `dist/Phase-8` with 312 files. Its workstation ZIP SHA-256 is `F922E24B1BA61B7F34E94E61D0FD3F89CFE7F79271F389FD25E30272ADAEEA9E`.

## Known limits and remaining qualification

- Run only trusted project code. PASCAL checks paths and permissions, but local executables run with the OS account's privileges. Approved scripts may access other resources. Cancellation cannot guarantee rollback or stop detached descendants. Time, concurrency and captured output are bounded. There are no hard process CPU or memory quotas.
- .NET host discovery returned no installed SDK. GCC, G++, Clang, CMake/CTest, Make, GDB, Cargo, Rust, JDK, Maven, Gradle, Go, npm and Yarn were unavailable to these adapters. Their recipes or parsers are not evidence of successful execution. The tested TypeScript CLI was project-local. Tool availability in the desktop launched from Explorer may differ from the development session's PATH.
- C/C++ and Rust interactive debugging remain unavailable. Node can debug only sources it can load directly. No source-map or cross-file step guarantee is made. Watches are variable names. Python and Node verification covered common step-over and continuation paths. Step-into and step-out were not independently qualified across runtimes.
- Editor completion is local. No language-server semantic navigation is provided. The editor caps files at 512 KiB, handles mixed line endings and legacy fallback as read-only, and restricts directory mutation to empty folders. Reopen tabs after external changes. Save before closing the app. Native shells remain Global-only.
- Structured test parsing depends on runner output and may miss custom formats. Artifact enumeration, root diagnostics, repository markers and history are bounded. Commit association currently handles detached or loose HEAD refs. Only filtered excerpts of failed/test output persist. History omits raw request and SQL bodies.
- GitHub supports one association at a time per project with separately selected account aliases. Git transfers, server database interoperability, live provider behavior, advanced branch operations, unsupported package managers and system installer changes need additional live qualification. No global SDK installer was added. Existing Global installation options, project package changes and external vendor installers cover different cases.
- Redaction detects known patterns and credential fields. Inspect exports, filenames, logs and AI evidence for private values. A database alias can obscure the nature of a returned column. Server account privileges and server-side limits still matter. Hostname changes can hide local settings and history under their old namespace.
- PyInstaller warned about optional pycparser table modules and two Windows UI Automation API-set DLL references from OpenConsole. Embedded PowerShell passed here. Clean Windows installations, Linux execution and two physical computers were not qualified. Remote development operations, device programming and unrestricted autonomous editing remain disabled.

## Changed-file inventory

The workspace had no Git history available for a commit diff. This inventory tracks the edited sources, test fixtures, packaging inputs and documents. Generated build caches and dependency trees are excluded. Verified binaries and release directories are recorded above.

### Controller and runtime integration

- `pascal/agents.py`
- `pascal/cli.py`
- `pascal/desktop.py`
- `pascal/documents.py`
- `pascal/engine.py`
- `pascal/host.py`
- `pascal/permissions.py`
- `pascal/projects.py`
- `pascal/store.py`

### Workbench services and child adapters

- `pascal/development.py`
- `pascal/dev_state.py`
- `pascal/dev_files.py`
- `pascal/dev_process.py`
- `pascal/dev_debug.py`
- `pascal/dev_services.py`
- `pascal/adapters/node_debug.cjs`
- `pascal/adapters/python_debug.py`

### Workspace and editor

- `pascal/ui/app.js`
- `pascal/ui/index.html`
- `pascal/ui/projects.js`
- `pascal/ui/workspaces.js`
- `pascal/ui/development.js`
- `pascal/ui/development.css`
- `pascal/ui/vendor/editor.js`
- `pascal/ui/vendor/EDITOR-LICENSES`

### Editor build and application packaging

- `packaging/editor/build.mjs`
- `packaging/editor/editor.js`
- `packaging/editor/package.json`
- `packaging/editor/pnpm-lock.yaml`
- `packaging/portable.py`
- `packaging/workers.py`
- `PASCAL.spec`
- `PASCAL-Worker.spec`
- `pyproject.toml`
- `requirements.txt`

### Verification and schema fixtures

- `tests/development_distribution_smoke.py`
- `tests/development_editor_smoke.py`
- `tests/development_smoke.py`
- `tests/development_toolchain_smoke.py`
- `tests/test_development.py`
- `tests/desktop_smoke.py`
- `tests/windows_package_smoke.py`
- `tests/legacy_schema.py`
- `tests/security_distribution_smoke.py`
- `tests/test_agents.py`
- `tests/test_execution_contract.py`
- `tests/test_knowledge.py`
- `tests/test_laboratory.py`
- `tests/test_projects.py`
- `tests/test_remote.py`
- `tests/test_security.py`
- `tests/verify_distribution.py`

### Operator, architecture and qualification records

- `README.md`
- `docs/WORKER-SETUP.md`
- `docs/DEVELOPMENT-WORKBENCH.md`
- `docs/DEVELOPMENT-ARCHITECTURE.md`
- `docs/PHASE-9-REPORT.md`
- `docs/PHASE-9-TESTS.txt`

## Recommended next work

Use a separate authorized test repository and least-privileged PostgreSQL and MySQL test servers to qualify each account, TLS failure path, transaction and recovery behavior. Follow with clean-host compiler and debugger tests before expanding the advertised matrix or granting any worker new capabilities.
