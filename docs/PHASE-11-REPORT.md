# PASCAL Phase 11 · Consolidated implementation report

**Release update.** See the [Phase 11.1 correction and verification report](PHASE-11.1-REPORT.md) for the current download, workflow fix and release checks. The original results and hashes below describe the archived Phase 11 build.

**Windows x64 · Automation Studio, Durable integration, provider setup and onboarding**

Read the [backup and operator guide](AUTOMATION-STUDIO.md) before running either executable. The packaged application was exercised using isolated test profiles. Your live projects, SQLite store and worker registrations were not upgraded during verification.

## What to open

1. Close PASCAL, CLI sessions, listeners and workers. Copy the entire data directory shown under **Settings → Storage** to a private backup. On Windows this normally means `%LOCALAPPDATA%\PASCAL` unless `PASCAL_DATA_DIR` is set. Back up each worker home, normally `%USERPROFILE%\.pascal-worker`, any separate project files and any external Durable database. Retain Windows vault access and the private approval key. See the guide for a copy-and-hash example.
2. Open `dist\PASCAL\PASCAL Workstation.exe` or extract the complete `dist\PASCAL-Windows-x64.zip` to an empty directory and launch the executable inside PASCAL. Keep `_internal` beside it. The desktop requires Microsoft Edge WebView2. The desktop, CLI and worker automatically migrate their selected stores to schema 12 on first use.
3. Open **Help → Getting Started Center**, **Automation → Automation Studio**, or **AI → AI Provider Setup Center**. No AI service is needed to run the first template. The optional Durable service is installed separately.
4. For rollback, close all processes and keep a copy of the upgraded store. Restore the complete verified old data backup with the matching `dist\Phase-10` release. Never mix the old binary with the upgraded database. Restoring SQLite cannot reverse external effects.

## Delivered functionality

- **Automation Studio** includes a drag-and-drop canvas, dependent and independent steps, branch checks, waits, bounded repeated transforms, validation, variables, vault references, real agent assignments, reviewed registered operations and manual debugging. Templates include a health check, parallel work, data formatting and a native Durable chain. Users can validate, import, export, duplicate and save new versions. History and Monitor surface task IDs, child runs, approvals, attempts, progress, errors and results.
- **Scheduling** attaches interval and project-file change triggers to saved local versions. The existing scheduler and coordinator handle execution. Trigger status records claimed or skipped work. Legacy Workflow Builder and CLI scheduling remain available independently.
- **Durable** owns native linear workflows, definitions, PostgreSQL state, leases, attempts, failure recovery, idempotent start and history. PASCAL checks health and compatibility, publishes a verified definition, records a scoped submission receipt, requests review and reads the timeline. Unknown start outcomes are reconciled using the original key. The native API has no trusted PASCAL callback, recurring scheduler or parallel graph facility. Local graphs continue through the existing supervised coordinator.
- **Provider setup** offers maintained definitions for OpenRouter, Groq, Gemini, Cerebras, OpenAI, Anthropic, Ollama, LM Studio and configurable local or public compatible servers. Users can open official guides, test connections, browse model metadata, replace and remove credentials, enable or disable connections, select chat and draft models, assign agent models and explicitly choose a fallback. Existing model credentials stay in the same OS credential service. Catalogue and price details depend on what the service reports.
- **AI drafts** use a reviewed model call with role and registry details. The resulting graph must pass structural checks and assignment validation. It remains editable until the user saves and starts it. Requests do not grant new permissions.
- **Getting Started Center** includes a skippable nine-topic tour, 27 searchable offline articles, contextual Help links and direct workspace navigation. The original Command Center renderer, workstation stylesheet, icons and SVGs were compared against Phase 10.

![Studio builder running in the isolated browser test](PHASE-11-BUILDER.png)

## Architecture, data and security

[Initial audit and plan](PHASE-11-PLAN.md) · [Detailed contracts, source references and limits](PHASE-11-ARCHITECTURE.md) · [Full verification transcript](PHASE-11-TESTS.txt)

The shared engine and signed authorization ledger remain authoritative for PASCAL operations. A retired internal assignment record lets local nodes use the pre-existing objective, task, dependency and execution tables without granting ordinary agents extra tools. A node claim is limited to its registered operation. Reviewed Workbench and infrastructure operations still go through their dedicated policies. Real agent tasks require explicit current grants. Remote tasks retain machine-specific authorization. Project path checks, disabled networking and credential scope apply at the service boundary.

The SQLite 11 → 12 migration adds `studio_versions`, `studio_receipts` and `studio_triggers` in one immediate transaction. Existing rows require no conversion. Graphs, native request payloads and watcher paths use the existing sealed envelopes. A unique scoped nonce protects local submissions. The native start receipt is committed before dispatch. Monitor data for native runs comes from Durable. The provider catalogue and preferences use existing project-scoped documents. No new runtime package was added to PASCAL. The independent Durable test environment installed upstream requirements and pgserver 0.1.4.

## Verification results

| Check | Actual outcome |
| --- | --- |
| PASCAL discovery suite | 298/298 passed in 601.586 seconds. 276 existing cases and 22 new cases. No skipped unit tests. |
| Real Durable project | 34/34 upstream tests passed in 40.17 seconds at commit `7b8d9f454310d444782f248b041ab909f465364d`. |
| Live Durable integration | Real PostgreSQL, API and worker on Windows loopback. Redis unavailable, polling fallback verified. Signed browser submission, native output, API and worker hard restart, expired lease recovery, dropped response injection, repeat key, conflict, service outage, retry, pause, resume and cancellation passed. |
| Browser and native desktop | Chrome and packaged WebView2 passed Studio drag, saved versions, run results, offline search, context help, generated draft and approval. The first-launch tour was also exercised in Chrome. Legacy workspaces, command palette, projects, shell and CLI checks passed. |
| AI providers | Local HTTP fixtures covered model selection, generated workflow and chat. Mock responses covered provider-specific formats, rate limits, failure, pricing and capability handling. Windows Credential Manager passed disposable replacement, isolation and removal. No real cloud generation, paid calls or live Ollama or LM Studio inference. |
| Migration and recovery | Earlier schemas 8, 9, 10 and 11 preserved 51, 54, 56 and 58 existing tables respectively across injected rollback and two extracted launches. SQLite integrity and foreign keys passed. Packaged knowledge recovery resumed 181 files with no partial publication. |
| Remote workers | Enrolled controller and worker upgraded from 11 to 12 and reconnected with the same certificate. Two independent workers completed concurrent loopback digests and selective revocation. The source worker ran on Windows. No Linux or physical two-machine qualification. |
| Infrastructure and development | Real loopback SSH/SFTP with a test key, 24 offline AWS SDK stub calls, 18 editor modes, TypeScript debugging, disposable Python package management and pytest ran. The separate pytest fixture deliberately contained one pass and one skip. No live cloud infrastructure changes. |
| Static and visual checks | Ruff passed across 98 Python files. JavaScript syntax checks passed. Phase 10 Command Center render function, workstation CSS, icons and two SVGs matched. |
| Packaging | ZIP CRC, member names and byte comparisons passed for 2,900 workstation files, 26 UI assets and both debugger adapters. Both desktop and CLI matched 56 compiled modules each. Windows worker verified 26 modules and 129 archive members. Linux source archive verified 32 files. |

**Earlier results retained for transparency.** A 276-case run had a loopback workflow failure. Three immediate focused repeats passed. A later 298-case run encountered a Windows sharing violation during temporary SQLite cleanup after a worker disconnect test. The final unchanged application passed all 298. The new checks also found an unsupported wait progress unit, which was corrected to the existing steps contract. During Durable qualification a legacy compatibility subprocess held a temporary log open. The final harness disables that optional subprocess. The UI harness waits for onboarding dismissal and uses a longer cancellable job after a short job completed before cancellation and returned HTTP 409. No existing test was dropped or relaxed. PyInstaller warned about optional pycparser lexer/parser tables and two Windows UI Automation API-set DLL names used by OpenConsole. The packaged terminal and PowerShell operation passed on this host. The SSH fixture recorded a socket close during teardown, with verified transfer and successful exit.

## Files changed

| Area | Inventory relative to the project folder |
| --- | --- |
| New backend | `pascal/studio.py`, `pascal/durable.py`, `pascal/providers.py` |
| Execution and storage | `pascal/automation.py`, `pascal/orchestration.py`, `pascal/agent_runtime.py`, `pascal/agents.py`, `pascal/assistant.py`, `pascal/cli.py`, `pascal/desktop.py`, `pascal/permissions.py`, `pascal/development.py`, `pascal/infrastructure.py`, `pascal/projects.py`, `pascal/store.py` |
| Desktop assets in `pascal/ui` | New `studio.js`, `studio.css`, `providers.js` and `guide.js`. Updated `index.html`, `app.js`, `workspaces.js` and `agents.js`. |
| Test additions in `tests` | `test_studio.py`, `studio_smoke.py`, `studio_durable_smoke.py` |
| Smoke and migration fixtures in `tests` | `desktop_smoke.py`, `windows_package_smoke.py`, `vault_smoke.py`, `legacy_schema.py`, `development_distribution_smoke.py`, `security_distribution_smoke.py`, `infrastructure_distribution_smoke.py` |
| Existing schema assertions in `tests` | `test_agents.py`, `test_development.py`, `test_execution_contract.py`, `test_infrastructure.py`, `test_knowledge.py`, `test_laboratory.py`, `test_projects.py`, `test_remote.py`, `test_security.py`. The future-schema rejection case now checks 13. |
| Packaging | `PASCAL-Worker.spec`, `packaging/portable.py`, `packaging/workers.py`. New `dist/Phase-11` release and corresponding updates to `dist`. |
| Documentation | `README.md`, `docs/WORKER-SETUP.md`, `docs/AUTOMATION-STUDIO.md`, `docs/PHASE-11-PLAN.md`, `docs/PHASE-11-ARCHITECTURE.md`, `docs/PHASE-11-BUILDER.png`, `docs/PHASE-11-TESTS.txt` and this report. |

## Release and limits

The current distribution matches all 3,032 staged files after 20 updates. The 3,027-file Phase 10 copy remains available separately. The Windows workstation ZIP SHA-256 is `AFCB929B010F2525CB41559F07A2C6E028B8AE99A208038EC00D914C0B2B3871`. The transcript includes hashes for the desktop, CLI, worker and archives.

The native API is unauthenticated and limited here to a trusted loopback port. Durable retains data independently of PASCAL. The desktop does not install or launch it. Use non-sensitive native inputs. Native submissions are interactive. Trigger polling may miss very short file changes or skip an occurrence during a crash. There are no incoming webhooks, universal provider guarantees or exactly-once external effects. Model selections can be billable. The client uses text responses and returns the provider's first catalogue page. Provider availability, trial eligibility and pricing require confirmation at the service.

Recommended next qualification is a non-production trial with the intended cloud or local model runtime, followed by Linux and a second physical worker. Verify provider-specific limits before any paid use. Extend Durable beyond trusted loopback only after authenticated, scoped service access is available.
