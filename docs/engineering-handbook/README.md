# PASCAL · Engineering handbook

[Handbook](README.md) · [Next](00-PROJECT-OVERVIEW.md)

PASCAL is a local-first technical workstation. Python supplies the desktop host, CLI, tool registry, authorization, orchestration and SQLite persistence. A local HTML, CSS and JavaScript interface runs inside pywebview or a browser. Follow a harmless operation from click to record before exploring distributed features.

**Start here** — [00 Project Overview](00-PROJECT-OVERVIEW.md) · [28 Developer Learning Roadmap](28-DEVELOPER-LEARNING-ROADMAP.md) · [33 Verification And Limitations](33-VERIFICATION-AND-LIMITATIONS.md)

[TEST VERIFIED] The limited investigation on 22 December 2026 passed 14 focused tests, a local three-node workflow and nine local artifact hash comparisons. [DOCUMENTED] The earlier cumulative regression total was 361. [UNVERIFIED] No fresh full suite, installer trial, web deployment check, external inference, external Durable run or physical worker qualification is implied. [TEST VERIFIED] The Windows installer is unsigned. [SOURCE VERIFIED] The website manifest offers Windows x64 desktops only.

## First session

[INFERRED] Open PowerShell in the editable directory containing workstation.py and pyproject.toml. Use a clean development copy, Python 3.11 or newer and a new environment. Installation can access package indexes. With an existing suitable environment skip its creation and installation. Use the same PowerShell session throughout. The new profile path keeps startup migrations away from the normal workstation database. It does not create a new Windows account or vault. Do not enter credentials for a learning exercise.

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

## Study sequence

1. Read chapters 00, 02, 03 and 04. Find the two entry points and explain which side owns the HTTP server.
2. Pair 20 and 32 with 05. Follow hash.text through the registry and run-result loop.
3. Read 06, 07 and 19 together. Trace a reviewed action and its receipt before changing any handler.
4. Read 08–10 and 15. Run the disposable example in 15. Inspect 17–18 for remote receipts and recovery.
5. Choose a specialist workspace in 11–14 or 16. Try an isolated exercise from appendix G.
6. Read 22–27 and 33 before building or diagnosing a release. Use 01 and 25 for historical context, 28–30 for practice and 31–32 for lookup.

## How to read evidence

Follow a path and line link to the original file. Some offline readers open the file without scrolling. Use the printed line numbers there. Generated examples and exercises are suggestions. Stored reports are historical evidence. [Evidence legend and counting rules](33-VERIFICATION-AND-LIMITATIONS.md). Keep the handbook beside the source so relative links resolve. The main chapters embed Mermaid text and explain the sequence even in a reader without diagram rendering.


## Documentation map

| Chapter or appendix | Use it for |
|---|---|
| [00 Project Overview](00-PROJECT-OVERVIEW.md) | Scope and editable source |
| [01 Project History](01-PROJECT-HISTORY.md) | Phase reconstruction and missing history |
| [02 Tech Stack](02-TECH-STACK.md) | Language, package and host requirements |
| [03 System Architecture](03-SYSTEM-ARCHITECTURE.md) | System and trust boundaries |
| [04 Application Startup](04-APPLICATION-STARTUP.md) | Desktop transport and native shell |
| [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) | Tool dispatch and run persistence |
| [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) | Capability decisions and approval receipts |
| [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) | Scope and project membership |
| [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) | Agent identities and graph scheduling |
| [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md) | Model configuration and inference clients |
| [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) | Knowledge publication and retrieval |
| [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) | Development and host integrations |
| [12 Network Laboratory](12-NETWORK-LABORATORY.md) | Network observations |
| [13 Security Laboratory](13-SECURITY-LABORATORY.md) | Defensive findings and decisions |
| [14 Infrastructure Workspace](14-INFRASTRUCTURE-WORKSPACE.md) | Infrastructure target adapters |
| [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) | Versioned local and external workflows |
| [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) | Extension installation and runtime |
| [17 Remote Workers](17-REMOTE-WORKERS.md) | Controller and worker trust |
| [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) | Telemetry and recovery |
| [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) | Profile and schema |
| [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) | Desktop views and navigation |
| [21 Command And Script Reference](21-COMMAND-AND-SCRIPT-REFERENCE.md) | PowerShell and CLI parser |
| [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) | Suite entry points and assertion inventory |
| [23 Build Packaging And Release](23-BUILD-PACKAGING-AND-RELEASE.md) | Bundle, installer, verification and rollback |
| [24 Website And Deployment](24-WEBSITE-AND-DEPLOYMENT.md) | Static site, GitHub and distribution |
| [25 Engineering Decision Register](25-ENGINEERING-DECISION-REGISTER.md) | Trade-offs and evidence |
| [26 Security Threat Model](26-SECURITY-THREAT-MODEL.md) | Assets, actors and residual risk |
| [27 Troubleshooting Runbook](27-TROUBLESHOOTING-RUNBOOK.md) | Symptoms, diagnosis and prevention |
| [28 Developer Learning Roadmap](28-DEVELOPER-LEARNING-ROADMAP.md) | Eight practical stages |
| [29 Resume And Interview Guide](29-RESUME-AND-INTERVIEW-GUIDE.md) | Project narrative and 53 interview questions |
| [30 Glossary](30-GLOSSARY.md) | Plain-language definitions |
| [31 Source File Index](31-SOURCE-FILE-INDEX.md) | Per-file dependency and consumer map |
| [32 Api And Component Reference](32-API-AND-COMPONENT-REFERENCE.md) | Desktop operation branches |
| [33 Verification And Limitations](33-VERIFICATION-AND-LIMITATIONS.md) | Current evidence and open questions |
| [A All Scripts](appendices/A-ALL-SCRIPTS.md) | Runner inventory and annotated full entries |
| [B All Important Commands](appendices/B-ALL-IMPORTANT-COMMANDS.md) | 85 grouped commands with safety and provenance |
| [C Database Schema](appendices/C-DATABASE-SCHEMA.md) | Fresh SQLite DDL and external model definitions |
| [D Environment Configuration](appendices/D-ENVIRONMENT-CONFIGURATION.md) | Environment variable references |
| [E Dependency Inventory](appendices/E-DEPENDENCY-INVENTORY.md) | Dependencies and observed versions |
| [F Historical Test Results](appendices/F-HISTORICAL-TEST-RESULTS.md) | Cumulative historical evidence |
| [G Change And Extension Examples](appendices/G-CHANGE-AND-EXTENSION-EXAMPLES.md) | Worked maintenance exercises |
| [H Symbols](appendices/H-SYMBOLS.md) | Python declaration and call index |
| [I Tool Catalogue](appendices/I-TOOL-CATALOGUE.md) | Built-in tools, input fields and handlers |
| [J Ui Bindings](appendices/J-UI-BINDINGS.md) | JavaScript functions and listeners |
| [K Service Contracts](appendices/K-SERVICE-CONTRACTS.md) | Action routers and external service routes |


## Architecture at a glance

[SOURCE VERIFIED] Arrows show requests, dispatch, state access and separate service boundaries. An arrow to the ledger signifies a local record. It cannot prove that an external effect completed. See [03 System Architecture](03-SYSTEM-ARCHITECTURE.md) for the module map.

[Diagram source](diagrams/system-architecture.mmd)

```mermaid
flowchart TD
    GUI[Classic or Modern DOM] -->|POST /api| D[Desktop and local server]
    CLI[CLI main] --> E[Registry and execution engine]
    D --> J[Jobs and live results]
    D --> M[Settings and scope managers]
    D --> O[Coordinator and Studio]
    O --> J
    J --> E
    E --> P[Authorization and review]
    E --> L[Run lifecycle]
    E --> H[Authorized handler]
    H --> X[OS tools and optional service adapters]
    H --> A[Knowledge and model clients]
    H --> W[Remote dispatch]
    W --> T[Authenticated worker polling]
    H --> B[Durable HTTP API]
    B --> PG[External PostgreSQL and workers]
    M --> S[(Profile SQLite)]
    O --> S
    L --> S
    P --> S
    H --> S
    M --> K[OS vault]
    A --> K
```

| Diagram file | Read alongside |
|---|---|
| [`application-startup.mmd`](diagrams/application-startup.mmd) | [04 Application Startup](04-APPLICATION-STARTUP.md) |
| [`execution-lifecycle.mmd`](diagrams/execution-lifecycle.mmd) | [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) |
| [`permissions-lifecycle.mmd`](diagrams/permissions-lifecycle.mmd) | [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) |
| [`project-context.mmd`](diagrams/project-context.mmd) | [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) |
| [`agent-orchestration.mmd`](diagrams/agent-orchestration.mmd) | [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) |
| [`agent-tool.mmd`](diagrams/agent-tool.mmd) | [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) |
| [`agent-dependencies.mmd`](diagrams/agent-dependencies.mmd) | [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) |
| [`ai-request-lifecycle.mmd`](diagrams/ai-request-lifecycle.mmd) | [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md) |
| [`rag-pipeline.mmd`](diagrams/rag-pipeline.mmd) | [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) |
| [`development-build.mmd`](diagrams/development-build.mmd) | [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) |
| [`durable-workflow.mmd`](diagrams/durable-workflow.mmd) | [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) |
| [`plugin-architecture.mmd`](diagrams/plugin-architecture.mmd) | [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) |
| [`remote-worker-architecture.mmd`](diagrams/remote-worker-architecture.mmd) | [17 Remote Workers](17-REMOTE-WORKERS.md) |
| [`operations-diagnostic.mmd`](diagrams/operations-diagnostic.mmd) | [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) |
| [`backup-restore.mmd`](diagrams/backup-restore.mmd) | [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) |
| [`interface-switch.mmd`](diagrams/interface-switch.mmd) | [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) |
| [`frontend-backend-communication.mmd`](diagrams/frontend-backend-communication.mmd) | [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) |
| [`database-relationships.mmd`](diagrams/database-relationships.mmd) | [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) |
| [`system-architecture.mmd`](diagrams/system-architecture.mmd) | [03 System Architecture](03-SYSTEM-ARCHITECTURE.md) |
| [`packaging-pipeline.mmd`](diagrams/packaging-pipeline.mmd) | [23 Build Packaging And Release](23-BUILD-PACKAGING-AND-RELEASE.md) |
| [`website-download.mmd`](diagrams/website-download.mmd) | [24 Website And Deployment](24-WEBSITE-AND-DEPLOYMENT.md) |


## Coverage and limits

| Measured inventory | Count |
|---|---|
| First-party source and test paths | 175 |
| All first-party text inputs including those sources | 262 |
| Adjacent service files inspected separately | 22 |
| Runnable entries, helpers, browser modules and recipes | 100 |
| Test-area files | 52 |
| Command entries in appendix B | 85 |
| Major systems A–Q | 17 |
| Decision entries | 26 |
| Bridge operation literals | 54 |
| Built-in registered IDs | 147 |
| Python class, function and method declarations outside tests | 1054 |
| Named JS declarations detected | 437 |
| Listener or timer lines | 130 |
| Separate Durable route decorators | 32 |
| Mermaid files | 21 |
| Interview questions with follow-ups | 53 |
| Runbook scenarios | 29 |
| Markdown documents including index | 46 |


[UNKNOWN] No desktop Git history was found. The separately versioned website and shallow external service checkout cannot establish desktop commits or authorship. [DOCUMENTED] Phase 14 delivered defensive review. Phase 15–16 has partial qualification. See [01 Project History](01-PROJECT-HISTORY.md) and [33 Verification And Limitations](33-VERIFICATION-AND-LIMITATIONS.md) before citing claims publicly.

---

[Handbook](README.md) · [Next](00-PROJECT-OVERVIEW.md)
