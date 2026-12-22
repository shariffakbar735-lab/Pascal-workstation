# PASCAL Workstation

PASCAL is a local technical desktop with Classic and Modern interfaces and a standalone CLI. The Command Center displays measured system resources, detected dependencies, tool shortcuts and local execution history. Use **Ctrl K** to find a tool or **Ctrl + backtick** to open the terminal.

Switch between Classic and Modern in **Settings > Appearance > Interface Appearance** and select **Apply settings**. Use **Experience** for Simple or Advanced mode. See the [workstation guide](docs/WORKSTATION-INTERFACES.md). Read the [desktop architecture assessment](docs/PHASE-13-ARCHITECTURE.md).

## Operations and AI Engineering

The [Phase 15–16 Windows build](dist/Phase-15-16/PASCAL/) and [portable ZIP](dist/Phase-15-16/PASCAL-Windows-x64.zip) are separate from prior builds. Read the [backup and launch guide](docs/OPERATIONS-AND-AI.md) before opening an existing profile. See the [implementation report](docs/PHASE-15-16-REPORT.md) for scope and remaining limitations, [architecture notes](docs/PHASE-15-16-ARCHITECTURE.md) and [verification record](docs/PHASE-15-16-TESTS.txt).

Open **Home → Operations** for scoped evidence, recovery and profile snapshots. Open a project and choose **Development → AI Engineering** for experiments, retrieval and agent development. The [Python example](examples/ai_project/run.py) uses the bundled CLI.

## Defensive security review edition

The separate **dist/Phase-14/PASCAL** build adds local review of saved evidence, independent operator verification, remediation decisions and approved PDF and JSON exports. See the [review guide](docs/SECURITY-REVIEW.md), [implementation report](docs/PHASE-14-REPORT.md) and [verification record](docs/PHASE-14-TESTS.txt). The [portable review edition](dist/Phase-14/PASCAL-Windows-x64.zip) runs without a cloud account. Apex, autonomous testing and sandbox execution are unavailable. The Phase 13 release and its default distribution paths remain intact.

## Run the Phase 13 Windows build

Before upgrading from a previous release, close all PASCAL instances and back up the entire folder shown under **Settings → Storage**. Phase 13 retains schema 12 and extension schema 1. First use of the desktop or CLI upgrades earlier schemas. Keep the backup separate from the application folder. Do not run an older release against upgraded data.

Open **dist/Phase-13/PASCAL/PASCAL Workstation.exe** or extract the complete [Phase 13 portable archive](dist/Phase-13/PASCAL-Windows-x64.zip) into a fresh directory. See the [release report](docs/PHASE-13-REPORT.md) and [test results](docs/PHASE-13-TESTS.txt). The first-launch wizard detects the environment and offers GUI-first, CLI-first and hybrid layouts. **Use defaults** opens the Command Center immediately. The desktop uses Microsoft Edge WebView2.

Open **Extensions > Plugin Marketplace** for the bundled offline catalog and **Plugin Manager** for grants, project settings, logs, sources and backups. **Plugin Workbench** validates, tests and exports a draft without installing it. See the [SDK and repository guide](docs/PLUGIN-SDK.md), [standalone SDK ZIP](dist/Phase-13/PASCAL-Plugin-SDK.zip), [example sources](pascal_sdk/starters.py) and [extension architecture](docs/PHASE-12-ARCHITECTURE.md). Plugins are declarative packages. PASCAL never runs downloaded Python.

Use **Home > Getting started** for the offline tour. Open **AI > AI Provider Setup Center** to choose a model or continue without AI. **Automation > Automation Studio** opens the visual workflow editor. See the [Studio guide, backup instructions and Durable service setup](docs/AUTOMATION-STUDIO.md).

Open **Systems → Infrastructure Workspace** for profiles, reviewed deployments, logs and monitoring. Read the [operator guide](docs/INFRASTRUCTURE-WORKSPACE.md) and [architecture notes](docs/INFRASTRUCTURE-ARCHITECTURE.md) before connecting to infrastructure.

Open PowerShell in this repository for the standalone CLI.

~~~powershell
.\dist\Phase-13\PASCAL\pascal.exe --help
.\dist\Phase-13\PASCAL\pascal.exe system info
.\dist\Phase-13\PASCAL\pascal.exe run json.format --text '{"project":"PASCAL"}'
.\dist\Phase-13\PASCAL\pascal.exe run hash.text --text PASCAL
.\dist\Phase-13\PASCAL\pascal.exe tools describe api.send
~~~

The two executables share the adjacent **_internal** folder. Keep the entire PASCAL directory together when copying the portable build.

## Workspaces

| Workspace | Operations |
|---|---|
| Development | JSON formatting, Python syntax checks, regex matching with a timeout, snippets, Git repository selection, staging, branches, commits, history and diffs |
| API and databases | HTTP methods, query strings, headers, bearer authentication, bodies, response timing, local collections and exports. SQLite schema inspection, queries, writes and saved connections |
| Development Workbench | Project editor, build and test recipes, interactive Python and Node debugging, Git, API requests, SQL and supervised reviews |
| Security Laboratory | Scoped assessments, reviewed web evidence, passive network correlation, local static analysis, token and key checks, Windows auditing, dependencies and remediation tracking |
| Defensive inspection | Base64, URL, HTML, hex and binary conversion, text transforms, digests, HMAC, password heuristics, randomness, JWT decoding, cookie and security header review, verified TLS inspection |
| Networking | Network Laboratory, seven DNS record types, IPv4 and IPv6 calculations, interfaces, sockets, routes, Wi-Fi, passive discovery, topology, packet metadata, latency, bounded transfers, HTTP and TLS |
| Containers | Docker resources, logs and lifecycle operations. Kubernetes contexts, namespaces, nodes, pods, deployments, services and events |
| System | Processes, CPU and memory, file browsing, previews, checksums, copy-to-new-file, environment variable names, PATH, dependency detection and installation guidance |
| Automation | Named workflows, conditional steps, failure handling, scripts, recurring schedules, execution history and exports |
| AI | Agent Manager, custom Agent Builder, supervised Agent Monitor and project-scoped tools. AI Provider Setup Center for OpenRouter, Groq, Gemini, Cerebras, OpenAI, Anthropic, Ollama, LM Studio and compatible endpoints. Review a model's proposed plan and execute eligible tools or saved workflows |
| Knowledge | Scoped collections and sources, incremental indexing, offline search with citations, optional reviewed vector retrieval and versioned memories |
| Machines | Machine Manager and Remote Worker Monitor for enrollment, approvals, scoped permissions, worker health and execution evidence |
| Extensions | Local manifest import, version replacement, explicit enablement, execution and removal |

The application terminal runs PASCAL commands. The separate **Native shell** tab opens an interactive PowerShell or POSIX shell with the current user's permissions. The standalone CLI works while the desktop is closed.

## Development Workbench

Open **Projects**, select a project and choose **Open workbench**. Global mode provides inventory and project navigation. The editor runs locally without an AI provider. Execution of trusted project code requires project network and modification permissions and individual approval. Use the [workbench guide](docs/DEVELOPMENT-WORKBENCH.md), [architecture](docs/DEVELOPMENT-ARCHITECTURE.md) and [Phase 9 verification report](docs/PHASE-9-REPORT.md).

## Security Laboratory

Open **Cybersecurity → Security Laboratory**. Start with a declared package and numeric version in **Vulnerability Assessment**. The offline database covers two advisories. A separate approved OSV lookup sends one public package coordinate. Open **Findings and history** to inspect evidence, record status, compare assessments, export or approve knowledge publication. The laboratory never applies a hardening change.

See the [operator guide](docs/SECURITY-LABORATORY.md), [security architecture and boundaries](docs/SECURITY-ARCHITECTURE.md) and [Phase 8 verification report](docs/PHASE-8-REPORT.md).

## Network Laboratory

Open **Networking → Network Laboratory**. Run **Interface Monitor** and select an adapter. Use its assigned IPv4 network for a reviewed cache lookup or a logical topology view. **Diagnostic history** lists recent reports in this workspace when history is enabled. The existing DNS, IP, HTTP and Network Diagnostics pages remain available. Core operations work without AI. A selected worker exposes only its existing authorized Phase 6 tools.

~~~powershell
.\dist\Phase-13\PASCAL\pascal.exe lab.interfaces
.\dist\Phase-13\PASCAL\pascal.exe lab.subnet --address 192.168.1.10/24
.\dist\Phase-13\PASCAL\pascal.exe lab.history
~~~

See the [tool and setup guide](docs/NETWORK-LABORATORY.md), [architecture](docs/NETWORK-ARCHITECTURE.md) and [Phase 7 results](docs/PHASE-7-REPORT.md). No driver, elevation or background capture is enabled by setup. Windows live packet inspection requires preinstalled authorized Npcap access.

## Optional workers

Local execution works with no workers or listening service. To use a worker, follow the [deployment and enrollment guide](docs/WORKER-SETUP.md). In Global mode open **Machines → Machine Manager** and start the controller explicitly. Downloading or starting a worker by itself grants no tools. Verify the fingerprint, configure permissions at both ends and approve each operation in **Remote Worker Monitor**.

The [Windows worker ZIP](dist/Phase-13/PASCAL-Worker-Windows-x64.zip) and [Linux source archive](dist/Phase-13/PASCAL-Worker-Linux-source.tar.gz) are independent of the desktop. Windows loopback testing covered separate worker processes. Linux, clean installations and communication across hosts remain unverified. Only system information, bounded CPU samples, short test-label digests and mapped project file checksums are eligible. The [architecture and CLI reference](docs/REMOTE-ARCHITECTURE.md) covers the trust boundary and how to reconcile interrupted runs. See the [Phase 6 report](docs/PHASE-6-REPORT.md) for the release evidence and limitations.

~~~powershell
.\dist\Phase-13\PASCAL\pascal.exe machines list
.\dist\Phase-13\PASCAL\pascal.exe machines pending
.\dist\Phase-13\PASCAL\pascal.exe machines runs
.\dist\Phase-13\PASCAL-Worker\pascal-worker.exe --version
~~~

## Knowledge and memory

1. Choose **Projects** to open a project, or stay in Global for unrelated references.
2. Open **Knowledge → Collections → New collection**. Leave the access list empty for operator-only access.
3. In **Knowledge Sources**, register a local file, directory, project, associated Git working tree or permitted public HTTPS page. Inspect the exclusions and choose **Synchronize**. Open Execution History for progress and cancellation.
4. Use **Knowledge Search** for words and quoted phrases. Inspect citations and filters. Offline search requires no provider. Vector builds transmit the scope's active text and memories to a separately selected embedding endpoint after review.
5. Use **Memory Manager** to save decisions, edit, disable, review suggestions, export or delete. Store credentials in the operating system vault. Treat the index and backups as private data.

~~~powershell
.\dist\Phase-13\PASCAL\pascal.exe knowledge home
.\dist\Phase-13\PASCAL\pascal.exe knowledge.search --text "architecture"
.\dist\Phase-13\PASCAL\pascal.exe knowledge memories
.\dist\Phase-13\PASCAL\pascal.exe knowledge check
~~~

Use `--project <id>` before the command for a registered project. To refresh a registered source, run `knowledge.sync --source <id>`. The [architecture guide](docs/KNOWLEDGE-ARCHITECTURE.md) describes agent grants, boundaries, supported formats, schedules, provider setup and backup. See the [Phase 5 report](docs/PHASE-5-REPORT.md) for verification and limitations.

## Source installation

Use Python 3.11 or later, create a virtual environment and install the project in it.

~~~text
python -m venv .venv
~~~

After activating the environment, install and launch PASCAL with these commands.

~~~text
python -m pip install .
pascal gui
pascal tools list
~~~

For source development, install with **python -m pip install -e .** and use **python -m pascal** from this directory. **python -m pascal gui --browser** runs the same local interface in a browser. Stop its host with Ctrl+C. Linux desktop builds require a supported GTK/WebKit or Qt webview backend. macOS uses WKWebView. Consult the [pywebview installation guide](https://pywebview.flowrl.com/guide/installation.html) for platform prerequisites.

## Local data and permissions

Settings, saved items, schedules and bounded execution history live in **workstation.sqlite3** under the current user's application data directory. **Settings → Storage** displays its resolved location. Set **PASCAL_DATA_DIR** to select a separate workspace. The desktop communicates with a randomly authenticated loopback server. Its graphical assets, terminal renderer and tools ship with the app.

History stores tool IDs, source, time, duration, outcome and error class. Disable it or clear it in Storage. Saved requests include their URL, query and body. PASCAL removes the dedicated token field and standard authentication headers before saving. Provider keys use the OS credential store. The local AI option can run without a key.

Network access and system modifications each have a local permission setting. Changing a repository, writing a database, controlling a container, installing a dependency or sending a mutating HTTP request requires confirmation. Package installation in the app uses Windows Package Manager on supported systems. Docker and kubectl require an installed client and a working engine or cluster. Security inspection includes local listening sockets and single-service health diagnostics.

### Review an operation

The desktop shows the requesting caller, operation, target, capabilities and arguments before a protected action. Choose **Approve and run**, **Reject** or **Cancel request**. **Settings → Permissions** lists recent requests, decisions and outcomes, including requests from the CLI and embedded PASCAL terminal. Open **Details** to see the request and execution run IDs. An unused approval can be cancelled. Each request expires five minutes after creation.

For example, a standalone CLI copy to a new destination has three steps. Replace `<id>` with the returned approval ID.

~~~text
pascal run files.copy --path notes.txt --destination notes-copy.txt
pascal approvals review <id>
pascal run files.copy --path notes.txt --destination notes-copy.txt --approval-id <id>
~~~

The first command returns JSON on stderr and exit code 3. Review in an interactive terminal or in **Settings → Permissions**. An approval from the queue leaves the operation waiting for the original caller to resubmit it. Run the exact command from the same directory and account. Embedded terminal requests must be retried in the same desktop session. The legacy `--approve` flag supplies no authority. Workflows, schedules, scripts, model steps and declarative extensions have restricted profiles and cannot approve actions.

Changing network or modification permissions invalidates outstanding grants. If a consumed request has an **unknown** outcome, inspect the real target before requesting another attempt. The original approval cannot be used again. Opening a native shell authorizes a session with your OS account privileges. Commands inside the shell run directly.

The first launch upgrades the local database automatically. Back up the data directory with PASCAL closed before upgrading. Keep **.approval-key** private alongside the database in any backup. It authenticates requests and protects review previews. A missing or damaged key can block further approvals. Approval metadata, including targets, identities and outcomes, persists independently of optional execution history. Do not share this directory between accounts. See the [Phase 2 design and limits](docs/EXECUTION-ARCHITECTURE.md#phase-2-authorization-and-review) for details.

## Projects and Engineering

Use **Home → Projects** or the Projects toolbar button. **Create project** assigns a permanent ID to a directory you select, including an empty folder. It stores its profile in PASCAL data. **Discover** searches only the specified directory tree, for up to four levels, 500 directories and 100 results. It skips common dependency, cache and build directories and checks for markers such as Git, Python, Node.js, Rust and Go files. Choose **Import** to register a result. Discovery never runs project code or writes project files.

Opening a project brings up **Engineering**. The project name appears in the title bar and workspace tree. Switch projects there or choose **Global mode** for independent tools and the original saved data. Switching reloads the local interface to discard cached forms and terminal output. Save any edits first. Already submitted work keeps its original scope. Close a native shell before switching.

* **Project settings** records a description, runtime label, optional environment folder, package names, pinned paths, Git folder and GitHub owner/repository and account labels. Pinned paths and the Git folder must stay inside the project. Credentials belong in the OS credential store. Keep names, environment labels and references free of secrets.
* **File explorer**, **Git Manager**, **Database Explorer**, **API testing**, **Workflows**, **Execution history** and the **PASCAL terminal** reuse the existing tools. Relative paths begin at the registered root. Select the Git directory relative to this root. Nested or overlapping project registrations and shared Git worktrees are refused. Native shells, machine-wide installation and container or cluster controls require Global mode.
* **Dependencies** inspects Python and Node manifests and, when configured, inventories a local environment such as `.venv` without running its interpreter. **Diagnostics** checks Python, JSON and TOML files and reports syntax locations or Python definitions. **Testing** runs up to 32 assertions against supported local transformations. It does not launch arbitrary test framework commands or a native debugger.
* Project network access and modifications start disabled. Enabling either is subject to the Global settings. Mutations retain one-use approval. You can also require review of registered file, directory and network reads. Use **Settings → Permissions** to inspect the selected project's grants.
* **Project tokens** saves a named bearer token for one HTTPS origin. Enter `@project:service` in the API tester's bearer field to use a token named `service`. Configure AI Providers inside each project. The project AI context is supplied with prompts to that configured provider. No project files are automatically sent. The optional operator starts with no tool grants. Use an explicit mapping such as `{"operator":["hash.text","json.format"]}` to allow those steps.
* In Global mode, **Export** saves portable metadata. **Import project profile** requires a selected destination. Imported profiles receive a new ID and restrictive defaults. Archive suspends schedules and invalidates open grants. Restore makes the registration available again. Removing requires an archived profile and exact ID confirmation. It removes its local settings, saved items, tracked credentials and schedules. Project files stay on disk. Audit evidence is retained.

Each standalone CLI invocation selects its project explicitly. Replace `<id>` with the ID from the project listing. The embedded terminal inherits the open project.

~~~text
pascal projects discover "C:\Work"
pascal projects create Example "C:\Work\Example"
pascal projects list
pascal projects show <id>
pascal --project <id> files.list
pascal --project <id> git.status
pascal --project <id> project.dependencies
pascal --project <id> project.debug --path app.py
pascal --project <id> project.tests --path pascal-tests.json
pascal --project <id> runs list
pascal --project <id> approvals list
pascal --project <id> approvals review <approval-id>
pascal projects activity <id>
~~~

For a test file named `pascal-tests.json`, this example checks the SHA-256 digest of an empty string.

~~~json
[
  {
    "tool": "hash.text",
    "args": {"text": ""},
    "expected": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  }
]
~~~

See the [project architecture](docs/EXECUTION-ARCHITECTURE.md#phase-3-project-management-and-isolation) and [Phase 3 report](docs/PHASE-3-REPORT.md) for migration, security limits and verification.

## Agents and supervised objectives

Open **AI → Agent Manager** or use **Ctrl K**. Built-ins are available with no initial grants. **Tools only** runs registered tools locally and presents evidence. Choose a configured provider, an explicit model and optional fallback in the Builder to add AI analysis.

1. In Global mode choose **System Agent**, select `system.info` and apply grants. Choose **Network Agent** and grant `network.interfaces`.
2. In **Agent Monitor** enter “Diagnose system and network”, choose **Plan objective**, inspect the two assignments, then **Start objective**. The two inspections can run concurrently. Use **Inspect** to see evidence and correlated runs. No model or network request is needed for this example.
3. For project work, open the project and grant tools there. Try Research with `files.list`, Infrastructure with `project.dependencies`, Coding with `project.debug`, and Security with `files.hash`. Enter “Review project structure and dependencies” and select a project-relative Python file. Confirm that the proposed plan covers your intent. Use **Add assignment** to build an explicit plan with task numbers as prerequisites.
4. **New agent** opens the Builder. Validate and preview the configuration, save it, then grant selected tools in this scope. **Limited test** exercises one local inspection. Duplicated and imported definitions start disabled. Editing a definition clears all its previous grants. Personal definitions created in Global mode are shared across the owner's projects. Project-local copies are edited in their own project.
5. For model-assisted changes, configure AI Providers in the project and enable network access and modifications there and in Global settings. Duplicate Coding into that project or create a custom agent with the coding category. Select the configured provider, model and Reviewed edits profile. Grant `project.source`, `agent.model` and `project.edit`. Use **Add assignment** with `project.edit` and a single existing UTF-8 file. Review the read, the exact model disclosure and the proposed replacement separately. Keep a backup or commit the original file first. Check the result and rerun appropriate tests.

Manual mode waits for **Run task** on each ready assignment. Supervised mode schedules authorized tasks after **Start objective**. Autonomous operation is unavailable. Pausing holds new operations at the next tool boundary. Review changes carefully, especially when a provider requests code. Keep secrets out of labels, instructions, objectives and shared files. Save the SQLite database together with its private `.approval-key` before upgrading. Losing that key makes encrypted objectives and approval evidence unreadable.

For read-only CLI monitoring use `pascal agents list`, `pascal agents history <id>`, `pascal objectives` and `pascal objectives <id>`. Prefix with `--project <id>` for a project. Use the originating desktop for control and the normal local reviewer for approval. See the [agent architecture and internal interface](docs/AGENT-ARCHITECTURE.md) for scope, provider and recovery limits.

## Monitor and control executions

Open **Home → Execution History**. The execution monitor lists active jobs and recent attempts. Use **Details** for the event timeline, caller, approval, elapsed time, worker CPU time, retry links and child steps. Use **Cancel execution** to request a stop. The **Execution limits** dialog sets concurrent jobs, queue size, timeout in seconds, retry count, initial backoff and retention. The defaults are four concurrent root jobs, 32 waiting, 1,800 seconds per attempt, zero automatic retries, 250 ms initial delay and 2,000 finished run trees.

The monitor updates while work runs. File copies and checksums report bytes. Sequences report steps. A dash means no measured progress is available. Cancellation is cooperative. A late successful operation can complete after a cancellation request. A timeout is recorded separately from a user cancellation. Closing the desktop requests cancellation of its jobs and pending reviews. The CLI can monitor and cancel work in the same local workspace.

~~~text
pascal runs list
pascal runs show <run-id>
pascal runs events <run-id> [cursor]
pascal runs watch <run-id>
pascal runs cancel <run-id>
pascal runs limits
pascal run files.hash --path notes.txt --timeout 30 --idempotency-key notes-check-001
pascal run files.hash --path notes.txt --retry-of <failed-run-id>
~~~

CLI execution remains synchronous. Use a second terminal to watch or cancel an active run. Supply a unique idempotency key for each new intent. Repeating a reserved key reports the original ID. Carry the key through an approved resubmission. A retry uses the original arguments and the failed run ID. Only eligible read and transformation tools allow this. The desktop temporarily holds eligible retry inputs in the originating session. They expire after five minutes.

After an interruption, look for **recovery required**. Check the affected file, repository or external service independently. If you can verify the result, record **Confirmed applied** or **Confirmed not applied**, or use `pascal runs reconcile <run-id>` in an interactive terminal. Leave unresolved actions open when the result is unclear. Recording an outcome never runs the action. A new protected operation still requires new approval.

Schema 5 retains project scopes for the redacted execution timeline separately from the optional activity log. Clearing that log does not remove recovery evidence, approval records or idempotency reservations. See the [execution architecture](docs/EXECUTION-ARCHITECTURE.md#phase-2b-execution-lifecycle) for recovery rules and the limits of local execution.

## Workflows and scheduling

**Automation → Automation Studio** adds versioned visual graphs, existing agent assignments, supervised run controls, interval and project file triggers, and reviewed submission of native sequential chains to an optional Durable service. Studio triggers require the desktop. Read the [operator guide](docs/AUTOMATION-STUDIO.md) and [architecture notes](docs/PHASE-11-ARCHITECTURE.md).

In **Automation → Workflow Builder**, the initial two-step example compacts JSON and hashes the compact text. Set a name, enter input, then choose **Save and run**. Each step accepts literal strings, **$input** for the starting text or **$previous** for the last result. A step can require a substring in the previous output, and its failure policy can stop or continue the sequence.

~~~text
pascal workflow import checksum steps.json
pascal workflow run checksum --text "{}"
pascal schedule list
pascal scheduler
~~~

For these legacy sequences, the desktop and the standalone scheduler share SQLite claims so a due job is picked up by one runner. Leave either process running to execute recurring tasks. A missed interval runs once when a runner next starts. A crash after a claim can skip that occurrence. Schedules support their own saved input.

PASCAL scripts contain one registered tool ID and JSON argument object per line. Native shell execution is interactive. The automated operator supports a bounded set of registered diagnostic and transformation tools. Review the exact inputs in the plan before approving it. Tool results remain local until you choose to send them to a provider.

## Legacy Community Plugins recipe

Install this JSON under **Extensions → Community Plugins**, then enable it. Use **extension.run** from the CLI or the extension's workspace. To update an extension, import a manifest with the same ID and a new version, review it and enable it again.

~~~json
{
  "id": "local.checksum",
  "name": "Text checksum",
  "author": "Local",
  "version": "1.0.0",
  "permissions": ["transform"],
  "steps": [{"tool": "hash.text", "args": {"text": "$input", "algorithm": "sha256"}}]
}
~~~

The manifest SDK accepts local data transformations. The engine validates every step and its fields. Host code, native libraries and remote extension execution are outside this contract.

## Build and verify

~~~text
python -m unittest discover -s tests -v
python -m pip install pyinstaller playwright
python tests/desktop_smoke.py --browser "path/to/chromium"
python tests/vault_smoke.py
python -m PyInstaller --noconfirm PASCAL-Worker.spec
python -m PyInstaller --noconfirm PASCAL.spec
python tests/windows_package_smoke.py
python tests/knowledge_recovery_smoke.py
python packaging/portable.py
python tests/verify_distribution.py
python packaging/workers.py
python tests/worker_distribution_smoke.py
~~~

Build both specifications in the same directory. For an alternate staging folder set PASCAL_DIST_DIR to its absolute path for the package scripts and smoke tests, and pass the same path to PyInstaller with --distpath. The distribution smoke test extracts both worker archives and runs the native executable and the source package under Windows with isolated profiles.

The vault and package checks use real Windows credentials generated for disposable test projects, then remove them. The Windows package smoke test requires the built Windows directory and WebView2. It launches the native desktop, compares a GUI digest to the packaged CLI result, reviews a pending CLI copy, checks replay rejection and executes an arithmetic expression in embedded PowerShell. Integration tests use disposable repositories and databases, a local HTTP server and provider fixtures. Container orchestration and cloud AI also require user-supplied live environments for deployment verification.

Windows 11 x64 is the verified release target for this build. Windows 10, macOS and Linux require independent native qualification. Port inspection covers OS-visible TCP and UDP endpoints and explicit localhost service checks. Remote port-range scanning, signed installers, a public plugin catalog and an automatic updater remain outside this release.

The product and design requirements are in [docs/PRODUCT.md](docs/PRODUCT.md). PASCAL source uses the [MIT license](LICENSE). The bundled terminal renderer carries the [xterm.js license](pascal/ui/vendor/XTERM-LICENSE).

The [execution architecture and roadmap](docs/EXECUTION-ARCHITECTURE.md) describes the shared execution contract, action-scoped authorization, the supervised agent runtime, the knowledge and memory system, authenticated workers and future extension boundaries.
