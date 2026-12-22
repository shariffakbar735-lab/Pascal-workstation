# PASCAL Phase 2B release report

This historical report records the schema 3 release. The shared distribution paths now contain [Phase 3](PHASE-3-REPORT.md). The checksum below belongs to the earlier build.

15 December 2026 · Local execution infrastructure · Windows x64

The [consolidated plan](PHASE-2B-PLAN.md) preceded source changes. The [architecture and transition table](EXECUTION-ARCHITECTURE.md#phase-2b-execution-lifecycle) document the implemented decisions. The [operator guide](../README.md#monitor-and-control-executions) covers commands, limits and recovery.

## Source and distribution inventory

| Files | Responsibility |
|---|---|
| [lifecycle.py](../pascal/lifecycle.py), added | Guarded state machine, attempt identity, queue admission, deadline and stop propagation, progress and event cursors, owner checks, recovery, reconciliation, idempotency and retention. |
| [jobs.py](../pascal/jobs.py), added | Bounded desktop scheduling with private result collection, temporary retry inputs and shutdown. |
| [engine.py](../pascal/engine.py) | Prepare typed requests, share dispatch with synchronous adapters, classify results, enforce eligible retries and preserve exception behaviour. |
| [store.py](../pascal/store.py) | Transactional schema 3 migration and startup recovery. |
| [permissions.py](../pascal/permissions.py) | Couple signed approval decisions and receipts to the corresponding attempt events. Guard unresolved effects before consumption. |
| [automation.py](../pascal/automation.py) | Step counts, dependencies, cooperative checks, child outcomes, scheduler stop handling and maintenance. |
| [host.py](../pascal/host.py) and [toolkit.py](../pascal/toolkit.py) | Byte progress, partial-file cleanup, owned command termination, SQLite interruption and network time budgets. |
| [desktop.py](../pascal/desktop.py) and [cli.py](../pascal/cli.py) | Use the authenticated local transport and existing command parser to submit, inspect, follow, cancel and reconcile attempts. |
| [app.js](../pascal/ui/app.js) and [workspaces.js](../pascal/ui/workspaces.js) | Background result polling, live monitor, details, limits, retry and recovery controls within Execution History. No CSS, palette, terminal renderer or framework replacement. |
| [test_lifecycle.py](../tests/test_lifecycle.py), added | New lifecycle, concurrency, cross-process, recovery, cleanup, permission and migration cases. |
| [test_execution_contract.py](../tests/test_execution_contract.py) | Advance current and unsupported schema assertions from 2 and 3 to 3 and 4. Existing tests and assertions remain active. |
| [desktop_smoke.py](../tests/desktop_smoke.py) and [windows_package_smoke.py](../tests/windows_package_smoke.py) | Verify live progress, cancellation and settings on the actual frontend and cross-check the packaged CLI with the native desktop. |
| [README](../README.md), [architecture and roadmap](EXECUTION-ARCHITECTURE.md), [Phase 2A report](PHASE-2-REPORT.md), [plan](PHASE-2B-PLAN.md) and this report | Usage, architecture, transition rules, previous-release annotation, plan and evidence. |
| [Desktop](<../dist/PASCAL/PASCAL Workstation.exe>), [CLI](../dist/PASCAL/pascal.exe), supporting files in [dist/PASCAL](../dist/PASCAL/) and [portable ZIP](../dist/PASCAL-Windows-x64.zip) | Rebuilt Windows distribution. Keep the entire extracted folder together. |

## Operator decisions and limits

* Run the CLI and desktop from the same build against a private local workspace. Close older processes and back up the full data directory, including the approval key, before upgrade. The first launch migrates schema 2 to 3. The tests use temporary workspaces and leave the live profile untouched.
* Four root executions and 32 waiting jobs are allowed by default across local processes in the workspace. Nested workflow steps execute sequentially on their parent slot. Queue order is best effort under contention. The 1,800-second default budget includes queue time. Lower tool-specific timeouts still apply. Thread CPU time is measured per attempt and includes synchronous children. There are no per-job hard CPU or RAM quotas.
* The authenticated desktop uses a bounded pool and short polling. Synchronous callers keep their original result contracts. Events survive a disconnect. Full results are collected once by the originating desktop and uncollected results expire after five minutes. Up to 32 eligible failed requests can be held temporarily for desktop retry. Only redacted metadata and result type or error category persist.
* Run controls trust the local OS user and authenticated desktop. This boundary does not protect against malicious in-process code, a compromised local account or full database rollback. The snapshot and event tables are operational records. Signed approvals and receipts remain the authority for protected actions.
* Progress is cooperative. A blocked library call may not yield until its timeout. Cancellation signals a stop and preserves evidence of completed effects. Process-tree cleanup is best effort, particularly for detached children. Opening a native shell still authorizes a shell session. Its commands are outside the registered-tool lifecycle.
* Recovery checks process identity and birth time on this machine. Live owners are preserved. A lost owner never causes automatic redelivery. No current handler has a verified resumable checkpoint. An interrupted protected operation is held for operator review. A confirmed outcome is recorded on the attempt and never restores its consumed approval. A full local process or power failure cannot atomically roll back an external effect.
* Automatic retry is opt-in for allowlisted read or transformation operations and selected transient exceptions. The initial backoff is 250 ms. A unique predecessor prevents multiple retries of one attempt. Manual retries require matching inputs, caller and version. An unresolved matching action blocks another consumption. Keys are workspace-local and retained independently of the default 2,000 finished run trees. They do not provide exactly-once execution across machines or differently encoded equivalent actions.
* The next recommended stage is **Phase 3 — Project scope and workspace isolation**. Define project ownership and scope files, secrets, runs and approvals before introducing additional principals. No Phase 3 work, autonomous agents, remote workers, marketplace or full knowledge system was started.


## Verification evidence

| Check | Observed result |
|---|---|
| Original Phase 2A baseline | All 50 tests passed in 31.203 seconds. The existing desktop smoke test passed before changes. |
| Final source suite | `python -m unittest discover -s tests -q` passed all **73 tests** in **85.812 seconds**. This includes 50 original cases and 23 new lifecycle cases. |
| State and migration | Legal and invalid transitions, event cursors, redaction and persistent snapshots passed. An injected schema 2 migration conflict rolled back. After the conflict was removed, signed rows and consumption receipts matched their originals and a consumed grant still rejected replay. Concurrent legacy initialization and rejection of a future schema passed. |
| Queue and failure isolation | Five jobs under a two-worker limit reached a measured peak of two handlers. One worker completed a two-step nested workflow. A saturated queue refused excess work. A handler exception did not prevent a subsequent job. |
| Cancellation and cleanup | Queued and running cancellation, child propagation despite a continue-on-error step, stop during retry backoff, cleanup of a partial copy, shutdown of owned work and cross-process CLI cancellation passed. A test process sleeping for 45 seconds was terminated under a 2.5-second execution budget. The process ID was absent on return. |
| Recovery after process loss | A disposable subprocess wrote a real file and deliberately exited with code 77 before reporting the result. Startup recorded interruption, unknown outcome and recovery required. A second recovery produced no extra events. Equivalent dispatch was denied until reconciliation. The consumed receipt remained consumed. A separate read process exited with code 67, stayed interrupted and retried only on explicit request. |
| Retry and duplicate protection | Five concurrent submissions sharing an idempotency key produced one admitted attempt. Repeating the key after reinitialization was refused. Matching-key approval handoff succeeded once. Backoff, retry limits, changed-input rejection, private result collection, prior-run uniqueness and unresolved external outcomes passed. |
| Approval and policy | Pending, rejected, approved, transferred and consumed events were exercised. Revoking permission while queued prevented dispatch. Cancelling just after consumption left the grant spent. The original exact-action, spoofing, expiry, replay, concurrency and integrity tests also passed. |
| Browser smoke | Actual application frontend in installed Chrome passed hash parity, embedded terminal, workflows, palette, setup, inline file review, desktop review of a CLI request and audit checks. A controlled slow handler reported 1 of 3 items. The monitor showed its progress, cancelled it and applied a two-worker limit. All workspaces and the compact layout passed. |
| Static and dependency checks | Ruff E9, F and I checks passed. Ruff reported 20 Python files formatted. Node syntax checks passed for both modified JS files. `pip check` found no broken requirements. No new runtime dependency was added. |

The first combined 73-test run exposed an issue in the new test fixture. Restoring the entire Windows environment discarded an inherited empty Git configuration value, causing the disposable-repository test to fail. A standalone reproduction confirmed the cause. The fixture now restores only `PASCAL_DATA_DIR`. The original Git test was unchanged and passed in the final full run.

Tests used local fixtures for Docker, Kubernetes, installation and cloud services. Native filesystem exports used a simulated save dialog in the automated suite. Other operating systems, detached external installers, hardware power loss, large-scale load and malicious local-account compromise were outside the verification scope.


## Windows package verification

The earlier distribution matched its original 170-file archive before replacement. The rebuild ran after the source suite and browser smoke test passed. PyInstaller 6.22.3 completed under Python 3.11.9. The packaged smoke test then launched the Windows CLI and native WebView2 desktop in a disposable workspace.

* Both programs returned the same SHA-256 result for the fixture.
* A CLI file copy with the legacy approval switch returned exit 3. The native desktop reviewed it. No file appeared until the exact approved retry. Replay returned exit 1 and a consumed message.
* The packaged CLI run list and the native monitor showed the completed file copy and measured byte count. The approved interactive PowerShell session returned 2954 for 211 × 14.
* The archive was regenerated after the packaged test passed. It contains **170 files**, measures **27.9 MiB** and passed ZIP CRC verification. Its SHA-256 digest is `5F705A87FC81D25286FE94ADF1330FECE610D3C04542F3AC0C832DC8A6713667`.

PyInstaller reported unresolved `pycparser.lextab` and `pycparser.yacctab` hidden imports, plus `ext-ms-win-uiacore-l1-1-0.dll` and `ext-ms-win-uiacore-l1-1-1.dll` for OpenConsole. No failure was observed in the native shell or desktop checks on this host. A clean-machine compatibility test and an independent security audit remain outside these results.

