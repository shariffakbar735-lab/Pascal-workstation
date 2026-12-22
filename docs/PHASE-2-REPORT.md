# PASCAL Phase 2 implementation report

This is the historical Phase 2A verification record. The shared distribution paths now refer to the [Phase 2B release](PHASE-2B-REPORT.md). The digest below applies only to the earlier archive.

**15 December 2026 · Windows x64**

This release implements the centralized authorization and action-scoped approval foundation, milestone 2A on the [execution roadmap](EXECUTION-ARCHITECTURE.md#incremental-roadmap). The desktop framework, tool registry, Command Center, workspaces, terminal renderer, stylesheet and palette are preserved. No remote execution, multi-agent runtime or new autonomous capability was added.

## Release and upgrade

Open [PASCAL Workstation.exe](<../dist/PASCAL/PASCAL Workstation.exe>) with its adjacent `_internal` folder, or extract the entire [portable ZIP](../dist/PASCAL-Windows-x64.zip). The [source and CLI instructions](../README.md#review-an-operation) include an approval walkthrough. The release archive contains 170 files and is 27.8 MiB. Its SHA-256 digest is `9132B167689BF60453F6AA3D340381D08CB7861415BA9CB7AC44462CFD613130`.

Close PASCAL and its standalone scheduler before backing up the application data folder shown in **Settings → Storage**. The first new launch migrates the selected workspace. Do not run an old executable against an upgraded workspace. Restore a pre-upgrade backup separately if a downgrade is necessary. Treat any backup with approval records and the private key as sensitive.

## Changed files

| Source | Responsibility |
|---|---|
| [permissions.py](../pascal/permissions.py), new | Resolve caller identities, profiles, capabilities and targets. Bind exact actions, authenticate records, protect previews, validate decisions, commit consumption and record outcomes. |
| [engine.py](../pascal/engine.py) | Keep the existing registry and typed request/result interface. Dispatch registered tools and private adapter actions through the same validation and authorization steps. Correlate runs, callers and approval IDs. |
| [store.py](../pascal/store.py) | Upgrade SQLite, version permission changes atomically and link optional activity to the persistent approval ledger. |
| [automation.py](../pascal/automation.py) | Enforce restricted steps, bind reviewed AI plans to saved definitions and give each scheduled workflow a parent run. |
| [assistant.py](../pascal/assistant.py) | Check centralized network policy before retrieving cloud provider credentials. |
| [desktop.py](../pascal/desktop.py) | Resolve trusted session identities and expose queue, inspection and decision operations. Route native export, shell opening, history clearing, guide links and plan execution through the engine. |
| [cli.py](../pascal/cli.py) | Add review and list commands, structured pending responses, exact retries and protected workflow or script replacement. |
| [app.js](../pascal/ui/app.js) and [workspaces.js](../pascal/ui/workspaces.js) | Reuse existing dialogs, tables and Settings → Permissions. Show review details, decision controls, outcomes and run correlation. |
| [requirements.txt](../requirements.txt) | Declare `cryptography>=43` for authenticated encryption of pending review previews, using the project's existing dependency loader. |
| [test_permissions.py](../tests/test_permissions.py), new | Cover 29 approval, policy, concurrency, failure, migration and adapter scenarios. |
| [test_execution_contract.py](../tests/test_execution_contract.py) and [test_workstation.py](../tests/test_workstation.py) | Update the expected schema and exercise previously confirmed operations through actual pending, review and retry steps. Keep the existing success, error and legacy-data assertions. |
| [desktop_smoke.py](../tests/desktop_smoke.py) and [windows_package_smoke.py](../tests/windows_package_smoke.py) | Exercise browser and native WebView2 approval flows, including a packaged CLI request reviewed in the desktop. |
| [README](../README.md), [execution architecture](EXECUTION-ARCHITECTURE.md) and this report | Document usage, design, trust boundaries, migration, regression evidence and next milestone. |
| [Windows distribution](../dist/PASCAL/) and portable ZIP | Rebuild both executables, supporting libraries, UI assets and licenses from the updated project. |

## Decision model and data

The [implementation design](EXECUTION-ARCHITECTURE.md#phase-2-authorization-and-review) describes the complete decision and persistence boundaries. Trusted adapters resolve the OS account and caller type. Desktop and embedded terminal requests also bind the session. An engine-issued run enters validation, then policy returns allow, review or deny. Disabled capabilities and restricted automation cannot be overridden by user approval. The previous boolean flag and CLI `--approve` provide no authority.

SQLite schema 2 adds `activity.approval_id`, `authorization_state`, `approvals`, an index on status and creation time, and `approval_receipts`. Initialization upgrades the legacy schema through version 1 within the migration transaction. A failed upgrade rolls back. Existing settings, workflows, schedule inputs and activity are preserved in migration fixtures. The tests used disposable profiles and did not migrate the user's live data.

The request row binds the tool and version, normalized argument fingerprint, target, capabilities, caller, parent and original run, policy revision and five-minute expiry. A keyed signature covers the row. A separate session-bound review token authenticates the inspected state. An approved action must be resubmitted by the original caller. Changed arguments or target, altered state, stale review and changed policy are checked before execution.

**Pending** can become **approved**, **rejected**, **cancelled** or **expired**. An unused approved request can also be cancelled or expire. A matching approved retry atomically becomes **consumed** with a unique receipt and execution run. The transaction commits before the handler is called. A final check covers changes during commit. The ledger then records success or a failure category. A crash or lost outcome write can leave a consumed action **unknown**. Inspect the target before considering a new request. No consumed ID is restored.

## Verification

| Check | Observed result |
|---|---|
| Before modification | All 21 original tests passed in 13.049 seconds. The original desktop smoke test passed. |
| Final `python -m unittest discover -s tests -q` | All 50 tests passed in 28.004 seconds. The 21 original cases and 29 new cases ran. |
| Binding and abuse tests | Changed inputs, target path, replaced file, account, session, caller type, tool, version and capabilities were refused. Unknown IDs, forged flags, stale reviewer tokens, invalid rows, expiry, revocation, policy revision changes and restored approval rows with existing receipts were refused. |
| Concurrency and failures | Eight threads competed for one approval. Exactly one handler call was observed. Injected SQLite issuance and consumption failures blocked dispatch. Handler failure, simulated interruption and failed outcome persistence did not restore a consumed grant. |
| Migration | Legacy and Phase 1 fixtures retained prior data. Concurrent initialization, repeat initialization, an injected DDL conflict with rollback and rejection of a future schema passed. |
| Browser desktop smoke | The actual UI passed launch, hash parity, embedded terminal, workflow, command palette, setup, rejection and approved copy, CLI queue review, outcomes, workspace navigation and compact layout checks. |
| Packaged Windows smoke | CLI and native WebView2 digests matched. A packaged CLI copy returned exit 3 despite `--approve`. Desktop approval alone created no file. The exact retry succeeded and replay failed with exit 1 and a consumed message. The authorized embedded PowerShell session returned 2954 for 211 × 14. |
| Static checks and build | Ruff checks E9, F and I passed for changed Python files. `pip check` reported no broken requirements. PyInstaller completed and the portable ZIP passed CRC verification. |

## Known limits and unresolved risks

* This is a local application boundary. It assumes trusted in-process code, an uncompromised desktop or interactive CLI and a private OS account. An attacker who controls the account, key or whole workspace can undermine local checks. A full database rollback can also restore older state. Review tokens cannot prove human presence on a compromised client.
* The private `.approval-key` file uses inherited Windows profile ACLs. Its loss can block review and further issuance. Targets, caller identities and outcomes remain readable in SQLite. The optional activity setting does not erase the approval ledger. Request bodies, export contents and SQL can be visible to the reviewer. The queue displays up to 200 entries and refreshes expiration on access. There is no automatic retention or key recovery service.
* Filesystem object checks and the final policy recheck narrow the race before dispatch. They cannot freeze file contents, external service state, Docker context definitions, Git working trees or DNS. There is no atomic transaction across SQLite and an OS or network side effect. Native shell approval covers opening a session. Individual shell commands run under the user's account. Revocation cannot undo dispatched work.
* Windows x64 was exercised locally. Native export tests used a simulated save dialog. CLI interactive review used simulated terminal input, with actual CLI subprocesses covering pending, retry and replay. The tests used fixtures for Docker, Kubernetes, installation and cloud providers. Live external systems and other operating systems were not qualified.
* PyInstaller warned about missing `pycparser.lextab`, `pycparser.yacctab` and two `ext-ms-win-uiacore` dependencies of OpenConsole. Native desktop and PowerShell tests passed on this host. Independent verification on a clean Windows installation is still needed. These checks do not constitute an independent security review.

## Recommended next milestone

**2B — Run lifecycle and recovery.** Persist run attempts, report progress, support cooperative cancellation and record interrupted work during shutdown. Reconcile unknown outcomes before authorizing retries. Require regression coverage for cancellation before and after consumption, interrupted writes, restart recovery, linked workflow steps and duplicate dispatch prevention. Keep privileged unattended execution and remote workers outside that milestone.
