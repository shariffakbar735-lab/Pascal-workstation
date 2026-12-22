# Development Workbench

## Launch and first use

1. Close all copies of PASCAL, including CLI processes and workers. Before either upgraded executable runs, back up the **entire** storage directory displayed by Settings → Storage. The Windows default is `%LOCALAPPDATA%\PASCAL`. If configured, `PASCAL_DATA_DIR` takes precedence. Keep the backup private and separate from the application and projects. Retain the old application as well. Vault entries remain tied to the existing OS account.
2. Extract the complete portable archive to a new directory or use the current installed folder. Keep `_internal` beside the GUI and CLI. Microsoft Edge WebView2 Runtime is required. Open **PASCAL Workstation.exe**. First startup upgrades the local SQLite schema to 10. If reverting, close all processes and restore the previous data backup with its matching executable. Never point Phase 8 at an upgraded profile.
3. In **Projects**, create or register a project using a directory you control. Open it and select **Open workbench**, or use **Development → Development Workbench**. Recent projects remain in Projects. Global mode offers toolchain inventory and standalone utilities.
4. Inspect files before trusting a repository. Edits require individually approved modifications. For trusted local processes, enable both network and modifications under **Project settings**, subject to the workstation's own policy. Even a local version check can run project-provided code. PASCAL cannot confine a subprocess to the project root or prevent it accessing data your OS account can read. Use a separate restricted account or VM for unfamiliar projects.
5. **Terminal** toggles the existing PASCAL console. In project mode use registered commands, such as `dev.tree` or `dev.history`. The unrestricted native shell retains its existing Global-mode restriction. Close or save modified editor tabs and end active jobs before switching projects.

## Explorer and editor

Choose a directory to descend and a breadcrumb to return. Search finds literal names or text across supported project files. The ellipsis opens file preview, rename and permanent delete. Only empty directories can be renamed or removed here. Files cannot be moved between folders. Use **Git status** for a refreshed short status, unstaged diff and file markers. Markers are a snapshot and may omit quoted paths or renames. **Diagnostics** lists root configurations. **Packages → Inspect manifests** reads declared dependencies through the existing project inspector.

Open several files and switch tabs. An asterisk marks unsaved text. Use Ctrl+S to request a save, Ctrl+F for search and replacement, Ctrl+Space for completion, Ctrl+Alt+G for line navigation and Ctrl+Z for undo. Tab indents. Fold, Unfold and Review edits are in the editor toolbar. Editor settings store font size, indentation and wrapping per project and computer. Completion uses local words and available syntax modules. There is no language server, cross-file rename or semantic index.

Save compares the original SHA-256, preserves BOM and consistent line endings and replaces a sibling temporary file atomically. If the disk copy changed, copy your pending edits to a safe place, close and reopen, then compare before saving. The operation does not merge conflicts or retain a backup. Save before exiting the native application. Unsaved buffers are memory-only.

Files are limited to 512 KiB. UTF-8 and BOM-marked UTF-16/32 are supported. Mixed line endings and legacy Windows-1252 fallback are read-only. Binary files, protected names, hidden state, aliases and Git internals are restricted. Search stops at 1,500 visited entries, 8 MiB of content or 150 matches. One directory page covers at most 1,000 entries. Some generated and hidden directories are skipped.

## Toolchains and installation

**Toolchains** lists candidates, PATH, selected runtime variables and project choices. A detected executable may be an alias, an incomplete installation or a wrapper. Select a path, save project paths and use **Verify** for a real version command. Blank selects automatic discovery. If a saved path disappears, choose another explicitly. Check the execution result and the executable path in the approval. Verification is specific to that command. Compiling and running a test project is a stronger check.

For Python and Git, the existing Windows dependency installer is available in Global mode where Windows Package Manager is available. For other system SDKs use their official installer or OS package manager, then reopen PASCAL to inherit PATH and verify again. System upgrades and uninstall remain external. The workbench never edits the global PATH. Only native executables and known JavaScript entry points are launched. Shell-only .cmd/.bat shims can require installation of the underlying CLI.

| Editor language | Required local tools and project actions | Interactive debugger |
|---|---|---|
| Python | Python 3, venv, pip, py_compile, run, wheel, unittest, optional pytest | Python bdb |
| JavaScript | Node.js, check, run, Node tests and available npm/pnpm/Yarn scripts | Node Inspector |
| TypeScript, TSX | Node.js and TypeScript CLI, tsconfig, optional Vite build script | Only files loadable by the selected Node runtime. Use emitted JavaScript for TSX |
| C, C++ | GCC or G++, optional Clang via Custom, CMake, Make, CTest | Native adapter unavailable |
| Rust | Rust compiler and Cargo for build, tests and dependency tree | Native adapter unavailable |
| Java | JDK with javac, Maven or Gradle | Unavailable |
| C# | .NET SDK with build, test, clean and rebuild | Unavailable |
| Go | Go SDK with build and verbose tests | Unavailable |
| HTML, CSS | Editor, project build scripts | Unavailable |
| SQL | Editor, SQLite or configured PostgreSQL/MySQL | Unavailable |
| JSON, YAML, Markdown | Editor and applicable syntax checks | Unavailable |
| PowerShell, Bash | Editor only | Unavailable |

The matrix states prerequisites. Installation varies by machine. Prefer the official [Python distributions](https://www.python.org/downloads/), [Node.js](https://nodejs.org/en/download), [TypeScript](https://www.typescriptlang.org/download/), [Rust](https://www.rust-lang.org/tools/install), [Go](https://go.dev/dl/), [.NET SDK](https://dotnet.microsoft.com/download), [JDK](https://jdk.java.net/), [CMake](https://cmake.org/download/), [LLVM](https://releases.llvm.org/) or an approved compiler distribution for the target OS.

## Environments and dependencies

- Use **Packages → Create .venv** in the project. Set **Project settings → Environment directory** to `.venv`. Clear any conflicting saved Python selection, verify the new path, then use pip list and pip check. Install, update or remove one package by name. A pin can use `name==version`. Use pip requirements for requirements.txt or pip project for a trusted local package. These actions require a selected project venv. The child's PATH and VIRTUAL_ENV apply only to the child process.
- For a directory containing package.json choose the matching npm, pnpm or Yarn operation. Restore installs the declared dependencies, list inspects them, and script runs a named script. Install a project TypeScript compiler with a pinned package, refresh Toolchains, then verify tsc. Review overlapping lockfiles, changes to transitive dependencies and conflicts after every update. Command compatibility depends on package manager version.
- Cargo dependencies uses offline metadata. Maven and Gradle dependency reports may download dependencies or execute build scripts. Use manifest inspection first. Environment and package changes appear in Reports when history is enabled. After failure or interruption inspect the environment and lockfiles. No automatic rollback or blind retry is attempted.

## Builds, tests and debugging

**Build & Test** has recipes for compilation, packaging, clean/rebuild and test runners. Set the project-relative working directory and, for file actions, the project-relative source. Use `.` for the project root. Named recipes select their own toolchain. **Custom** starts the selected executable with a JSON array of individual arguments, without shell expansion. Review the full command, working directory, machine and code privileges. Save a named task profile to reuse the configuration.

For unittest, an empty argument list runs discovery. `["test_math.Arithmetic.test_sum"]` runs an individual case. pytest accepts a node ID such as `["tests/test_math.py::test_sum"]`. Node tests accept test file paths and runner options. Rust and Java filters depend on their native runner. Outputs include live progress at known boundaries, duration, exit code, captured streams, parsed case counts where recognized and changes from the last matching task. Compiler warnings and failures link to files where possible. Artifacts cover common output folders and may omit nested files. Results are bounded. Truncation can affect counts. Treat the process exit and raw runner report as authoritative.

For **Debug**, save a Python or Node-compatible file, specify breakpoint line numbers and simple variable names and start a reviewed session. Step over, into or out while stopped. Continue to the next breakpoint or pause running code. Inspect the selected file's stack, local values and watches. Cancel execution terminates the session. No arbitrary expression evaluation, attach, remote debugging or source-map translation is offered. Some native calls cannot pause until the runtime returns to the script.

Use **Execution History → Execution limits** in Global mode to control time and concurrency. A cancelled command can still change files or a remote service. Inspect artifacts and external state before reconciling an uncertain result. An equivalent operation remains blocked until reconciliation.

## Git and GitHub

Configure a repository directory, GitHub owner/repository and account label in Project settings. Git requires an independent repository. Inspect status and working or staged differences. Stage one file at a time. Configure a repository-local author identity before committing if required. Branch creation, switching, history and commits reuse Git Manager. Additional actions include fast-forward merge, local rebase or abort, stash/apply, list remotes, add an associated GitHub remote and inspect conflicts. Resolve conflicts manually in the editor, stage resolved paths and review the staged diff. Complex rebases and custom Git transport or hook configurations may need external resolution.

For Git transfers create a project token bound to `https://github.com`. For REST requests use a separate alias bound to `https://api.github.com`. Select the appropriate authorized alias for each request. The selected project and exact service determine which OS vault entry can be used. Fetch a named branch, pull fast-forward only, or push HEAD to that branch. REST inspection includes the first response page of issues, pull requests, review comments, changed files and CI runs. Publication is limited to issue comments or a COMMENT review. Confirm the target and text. There is no automated merge, review approval or CI administration.

## API

Choose an HTTP method, URL without query string, one query pair per line (`name=value`), one header per line, body and optional JSON environment values. `{{host}}` substitutes a named non-secret value. Use **Credentials** to set a project HTTPS bearer token. Reference it using `@project:name`. Never enter passwords or keys in requests, paths, query values, headers, scripts, templates or arguments. TLS verification stays on. Redirects are not followed. Response inspection includes status, timing, filtered headers and a bounded body. JSON bodies are formatted for review.

Save each environment variant as a named profile. Export collection writes saved templates without bearer references. Import a JSON collection and review each profile individually. Imports may partially complete. Inspect JSON or YAML OpenAPI 3 paths, methods and direct parameters offline. External references are never fetched. Request history retains the origin, method, status and duration.

## Databases

Save a named connection with read-only access first. SQLite requires a project-local .sqlite, .sqlite3 or .db filename. For PostgreSQL or MySQL specify the server, port, database and least-privileged user. Load the saved connection and store its password in the OS vault. Server connections require verified TLS and a trusted CA. Forget the password before replacing or removing a profile. Check the selected saved connection before every query.

Use Tables, Columns, Indexes or Rows with a simple identifier. Select SQL for a single read statement. **Review and commit SQL** runs one reviewed write on a write-enabled profile. SQLite can create a missing file on a write. Each operation closes its connection. Server reads use a read-only transaction. Drivers, server privileges and database-specific DDL behavior still apply. Avoid side-effecting functions and procedures. No multi-command console or long-lived transaction is provided. Query history retains a fingerprint and verb. Check displayed data before exporting results. Automated masking cannot identify all sensitive values, particularly under aliases.

## Diagnostics and assistance

Diagnostics combines root configuration syntax, missing tools, multiple lockfiles, recent process diagnostics, the active source's saved diagnostics, current security findings and a Git snapshot when requested. Review the source evidence and dates. No AI provider is needed for these results.

Select saved lines and choose **Assistant**, or explicitly choose a report or working diff. Grant `dev.context` to a selected project agent in Agent Manager. Existing identities retain their grants. Add the tool to the definition first if necessary. A configured project model and `agent.model` grant are required for generated analysis. Optional knowledge retrieval needs its own grant. Review the evidence and plan, then review and start it in Agent Monitor. The context limit is 4,800 serialized characters. Choose a smaller selection if refused. For reviewed changes use the existing Coding Agent's guarded project edit workflow. Inspect its diff and approve the exact change. Reopen externally changed editor tabs. Generated findings never replace recorded diagnostics.

**Machines** shows the local selection and available worker inventory. Builds, packages, tests, debugging and credential access stay local. Enrolling a worker never copies projects or enables development commands.
