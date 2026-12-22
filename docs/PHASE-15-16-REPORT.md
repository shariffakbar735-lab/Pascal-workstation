# PASCAL Phase 15–16 implementation and qualification

## Release decision

**Integrated Windows build delivered with partial qualification.** Both workstreams are in one editable application and one distribution. Local operations, project experiments and the tested recovery paths are available. The full product definition remains open for the limitations below. In particular, offline fixture responses establish adapter behavior only. They cannot certify real model support, cost reporting, inference quality or hardware capacity. This work does not start Phase 17, publication or a website.

[Operating guide and backup instructions](OPERATIONS-AND-AI.md) · [Architecture, inspection inventory and schema](PHASE-15-16-ARCHITECTURE.md) · [Named tests, desktop output and checksums](PHASE-15-16-TESTS.txt)

## Changes in the workstation

- **Operations** is in Home and the project page. Its twelve sections cover Overview, Platform Health, Live Activity, Logs, Execution Traces, Diagnostics, Incidents, Dependencies, Performance, Recovery, Backup and Restore, and Environment Checks. The seven top-level groups and both visual systems remain. The Command Center renderer and desktop framework are unchanged.
- The operational view reads existing lifecycle rows and supplements them with scoped run metadata. It links approvals, retries, agent objectives, Studio flows, remote machine IDs and plugin events where those links exist. Operators can follow a development report or trial into its trace, search and filter by text, severity and lookback, and export the visible rows. Preview the reduced diagnostic bundle before exporting.
- Health uses SQLite quick checks, local process and host measurements, scheduler state, dependency detection, machine heartbeat evidence, configured model metadata, plugin validation and observed service responses. Provider discovery is explicit. The Durable status comes from the real API response including worker state. Performance shows completion counts, failure and retry counts, timing, CPU, RSS change, queue, memory and disk data. These are bounded observations.
- Diagnostics use observed states, failure codes, references, investigation guidance and unconfirmed hypotheses. Repeated failures share an incident and retain related evidence. Approved verification checks for subsequent evidence and resolution checks again. The opt-in Operational Intelligence Agent uses the existing supervised framework with an explicit ops.report grant. Its report runs offline.
- Recovery supports Monitor, Supervised and a narrow Policy mode. Operators can reload the plugin registry, revalidate a configured provider, refresh local measurements and revert a settings revision. Existing retry, cancellation, workflow reconciliation, plugin and worker management stay in their original tools. Policy allows one measured recheck at a time without replaying external operations.
- Global supports manual and scheduled encrypted snapshots, selectable versions, preview, integrity verification, pre-restore safety backups, selective presentation settings and full restore into an isolated folder. The restored scheduler starts paused. Back up the original profile and key securely before first use.
- **Development Workbench** adds References and Definitions to project search, direct execution trace links, detection of extra toolchains and recipes for Python lint, formatting checks, coverage, web formatting checks and Bash syntax. It keeps existing Git/GitHub, CI, PR and issue access, task profiles, virtual environments, terminal, test comparisons, reviewed diff/save and debugging. No language-server integration is implied.
- **AI Engineering** uses ordinary projects, saved scoped connections and explicit model versions. Prompt Studio supports system text, variable interpolation, model settings, immutable version history, diffs, cases, expected values and JSON object checks. Evaluation runs a case or a series, reviews each network request and compares private results. The model adapter records returned token and cost fields, stream metrics and errors where supplied. Tool experiments validate an echo call without running proposed commands.
- RAG Studio uses existing authorized sources, extraction and chunking settings, embedding profiles, FTS and semantic/hybrid retrieval. Trial evidence includes references, excerpts and scores. Ground truth allows exact document-set precision and recall. Without labels, results are diagnostic. Phrase coverage, cited-path membership and word overlap are indicators only. Agent Engineering uses Agent Manager, version history, Agent Monitor, memory, knowledge, workflow and permission controls.
- Seven starters create editable application configurations, agent plans and a Studio workflow. The included Python example uses the public CLI to save and run a retrieval experiment. It requires Python only if running the example separately. The workstation executable includes its own runtime.

## Isolation, migration and compatibility

The shared dispatcher, review ledger and project revision checks remain authoritative. Private prompts, datasets, configurations and results are encrypted with scope-bound envelopes. Provider secrets remain in the existing vault. The projection excludes raw request and result bodies and does not copy exception text. Configuration exports intentionally contain user-authored prompts and test data. Keep exported configurations private.

The database retains core version 12 and extension version 1. The new op_schema marker is version 1. Four operational data tables and two AI data tables store scoped state. Existing run tables remain authoritative. The migration uses the original write transaction and an encrypted pre-change backup for existing profiles. The rollback test intentionally raised after DDL and verified removal of the new schema and preservation of old data. A second test used the actual Phase 14 executable to create a disposable profile and the new packaged CLI to upgrade it. Agent identities, registered project and original run ID survived, and integrity and foreign-key checks passed. The snapshot held the old schema.

Testing used disposable PASCAL_DATA_DIR directories, temporary project roots and synthetic provider responses. The native vault test created and deleted its own test credential. No paid API or normal-profile model request was made.

## Acceptance evidence

| Scenario | Exercise | Evidence boundary |
| --- | --- | --- |
| A · Development | Registered an isolated project, edited a Python function via reviewed saves, found its definition and references, ran it to a real assertion failure, matched process_exit to the execution ID, corrected the file and ran successfully. | Actual Python process and SQLite records. Additional real Git and editor tests in the existing suite. |
| B · AI application | Configured a scoped loopback endpoint, versioned a prompt with variables, ran a labeled dataset repeatedly, exercised an expected mismatch, compared model IDs, inspected traces and verified cross-project rejection. | Real bridge, HTTP, policy, database and UI. Synthetic model output, usage, tool calls and stream data. |
| C · Retrieval | Indexed a temporary Markdown document with 800-character chunks and 60-character overlap. Compared two retrieval limits and verified the citation, precision and labeled history. The Python starter ran via the packaged CLI. An approved full restore reopened its encrypted dataset, prior trial and citations, then ran a new evaluation without changing the original history. | Actual document extraction and local FTS. No external embedding endpoint was used. |
| D · Diagnostics | Induced two invalid JSON errors, verified one incident and duplicate count, inspected the report and trace, checked Monitor denial, approved a settings change and verification, corrected the request and resolved against new evidence. Separate tests covered remeasurement, rollback, policy idempotency and revocation. | Real local dispatcher, single-use approvals and persistent state. No external system was reset. |
| E · Integration | Ran a scoped intelligence agent, then a Studio graph with an authorized agent and hash tool. Checked objective, child, caller and flow correlation, revoked the tool, checked Global isolation and returned to the saved project. | Existing coordinator, agent runtime, registry, local Studio and SQLite. The separate Durable runs used real local services. |

## Verification ledger

| Category | Result | What ran |
| --- | --- | --- |
| Complete unittest discovery | **361/361 passed in 380.995 seconds** | All 347 earlier module, class and method identities matched. All 14 additions passed. Zero skipped, failed or errored. |
| Existing test groups | 16 modules | Includes 29 Development, 29 permission, 28 agent, 25 knowledge, 25 Studio and provider, 24 plugin, 23 lifecycle, 21 project and 21 remote tests. See the ledger for every module. |
| Browser desktop | 2/2 runs passed | Headless Chrome, Classic and Modern, actual desktop backend with disposable projects. Includes editor, CLI, local workers, test vaults and model fixtures. |
| Browser switching | 1/1 passed | Four theme and experience combinations at five viewport sizes, shortcuts, workflow draft, unsaved project state and editor continuity. |
| New browser project journeys | 2/2 passed | Classic Simple and Modern Advanced, operational reports, scoped filters, downloaded JSON, reviewed save, retrieval and linked traces. |
| Additional browser fixture journey | 1/1 passed | Modern. Created and previewed a backup, staged an approved restore, opened the four experiment starters, executed two separately reviewed synthetic model cases and compared them, saved a workflow template, planned both agent templates and created the opt-in agent. |
| Cross-version and example CLI | 2 separate checks passed | Phase 14 profile migration and the bundled Python starter using the packaged CLI, signed save and real indexed Markdown. |
| Native Windows desktop | Both appearances passed | Classic passed on the first run. Modern passed on its isolated rerun. Both exercised WebView2, native PowerShell, disposable Windows vault credentials, local TLS worker enrollment, approvals, project controls, the new AI and Operations journey and the existing desktop workspaces. |
| Native switching | 1/1 passed | WebView2, both appearances and experience modes, five layouts, preserved unsaved work. |
| Local Durable | 2/2 integrated executions passed | Durable API, fresh PostgreSQL, actual worker, reviewed bundled template, history, reimport and packaged CLI timeline. See evidence below. |
| Live cloud or local language models | 0 | No paid requests. No Ollama or LM Studio listener was detected on the standard ports. The HTTP fixture has no inference engine. |
| Archive and static checks | Passed | ZIP CRC/content comparison, module and interface comparison, worker/SDK checks, pip dependency consistency, Ruff E9/F/I and Node syntax checks for all 18 top-level UI scripts. |

The first Modern native run timed out at a remote worker approval when the button detached during the click. An isolated rerun completed the same test without modifying the assertions. The exact cause of that timing issue remains unconfirmed. The final runs verified live worker status and actual output propagation from `pAsCaL` through `PASCAL` to `PASCAL!`. The Classic Durable run ID was `4d23d968-9107-4165-81f9-6ddbe65d5978` and the Modern run ID was `1f163c6c-7a7e-4a88-ab8a-9698144dad00`. These two Durable checks ran within the native desktop tests and are listed separately for clarity.

The new service tests include three loopback model-fixture cases, one simulated disconnected-machine/plugin fixture and one injected migration failure. Other cases use disposable local resources and service calls. The existing suite mixes unit, fixture and real integration tests within individual modules. The per-module ledger preserves those identities and avoids presenting the discovery count as a count of real provider or desktop integrations.

The first discovery run exposed a project-column fixture conflict with a new index. The index now uses account and creation time, leaving the existing scope index intact. A later run exposed two Git errors after whole-environment restoration in the new profile test dropped empty inherited Windows variables. A standalone reproduction confirmed that behavior. The new test restores only its profile variable. An extra packaged restore test initially expected an AI trial count in the preview. The preview summarizes AI definitions. The test now checks the version count there and verifies the trial count and citations by opening the restored library. Browser checks caught a project-page function collision and an in-flight save interaction. The UI now uses a distinct function name and disables busy actions. Existing regression assertions remain in place.

### Reproduction

Use the project's Windows build environment with its existing dependencies. Set PASCAL_DATA_DIR to an isolated location for each invocation and PASCAL_DIST_DIR to the absolute dist/Phase-15-16 directory. The second appearance runs set PASCAL_TEST_INTERFACE to Modern. The WebView2 Durable tests use the existing isolated Durable interpreter, backend checkout and disposable PostgreSQL cluster.

```text
python -m unittest discover -s tests -p "test_*.py" -v
python tests/desktop_smoke.py --browser <chrome.exe>
python tests/interface_smoke.py --browser <chrome.exe>
python tests/operations_smoke.py --browser <chrome.exe>
python tests/ai_engineering_smoke.py --browser <chrome.exe>
python tests/ai_project_smoke.py
python tests/operations_upgrade.py
python tests/windows_package_smoke.py --durable-python <durable-python.exe>
python tests/windows_package_smoke.py --check-switching
python tests/verify_distribution.py
```

## Release files

All new binaries are in [dist/Phase-15-16](../dist/Phase-15-16). Earlier distributions were retained. The package uses the existing PASCAL identity. Select the new folder explicitly.

| Item | File |
| --- | --- |
| Workstation | [PASCAL Workstation.exe](<../dist/Phase-15-16/PASCAL/PASCAL Workstation.exe>) |
| Standalone CLI | [pascal.exe](../dist/Phase-15-16/PASCAL/pascal.exe) |
| Portable | [PASCAL-Windows-x64.zip](../dist/Phase-15-16/PASCAL-Windows-x64.zip) |
| Optional workers | [Windows](../dist/Phase-15-16/PASCAL-Worker-Windows-x64.zip) · [Linux source](../dist/Phase-15-16/PASCAL-Worker-Linux-source.tar.gz) |
| Plugin SDK | [PASCAL-Plugin-SDK.zip](../dist/Phase-15-16/PASCAL-Plugin-SDK.zip) |

The portable ZIP contains 2,941 files and 65,774,073 bytes. Its SHA-256 is `222E1E1C6998A1BDCC9355390383299E04437C4BCCEE125D8EA10FA0CD47A752`. CRC, paths and contents matched. Verification compared 65 compiled modules in each executable with the editable source, 32 UI assets, two debugger adapters, the SDK and 12 example packages. The worker and SDK archives were verified separately. The guide and sample also matched. Build warnings concerned pycparser parser-table imports and two Windows UI Automation API-set names for OpenConsole. These warnings are recorded for testing on other systems.

## Changed-file inventory

| Area | Files relative to repository root |
| --- | --- |
| New services | pascal/operations.py, pascal/snapshots.py, pascal/ai_lab.py |
| Shared infrastructure | pascal/store.py, pascal/engine.py, pascal/permissions.py, pascal/cli.py, pascal/desktop.py, pascal/automation.py |
| Agents and providers | pascal/agents.py, pascal/assistant.py, pascal/providers.py |
| Development | pascal/development.py, pascal/dev_files.py, pascal/dev_process.py |
| Desktop | pascal/ui/index.html, app.js, interface.js, intelligence.js, projects.js and development.js in the same directory |
| Packaging | packaging/portable.py, packaging/workers.py |
| Verification | tests/test_operations.py, tests/operations_smoke.py, tests/ai_engineering_smoke.py, tests/ai_project_smoke.py, tests/operations_upgrade.py, tests/windows_package_smoke.py |
| Sample | examples/ai_project/run.py, retrieval.json and release.md |
| Guides and evidence | README.md, docs/OPERATIONS-AND-AI.md, docs/PHASE-15-16-ARCHITECTURE.md, docs/PHASE-15-16-REPORT.md, docs/PHASE-15-16-TESTS.txt |

Generated artifacts are in dist/Phase-15-16 and build. The latter includes the PyInstaller work directory, diagnostic screenshots, local logs and the evidence consolidation helper.

## Remaining limits

1. No Ollama or LM Studio executable or default listening endpoint was available. No real inference, GPU utilization, model-residency detection or paid-provider result was qualified. The lab reports available RAM, logical CPU count and advertised metadata. Actual context capacity depends on the loaded server and model. Streaming and echo tool-call experiments require compatible endpoints. Provider-wide health cannot be inferred from a saved key.
2. Operations is a bounded projection of instrumented executions, local measurements and recent integration results. It cannot provide complete spans for legacy chat, all desktop calls or out-of-process services. Deployment-wide bottleneck analysis, remote resource attribution and complete root-cause attribution are not implemented. Incident verification for some tools is tool-level. Review external effects independently.
3. Recovery does not manage arbitrary OS services, restart external Durable workers, flush third-party caches or automatically repair external configuration. The policy action is limited to local remeasurement and evidence checks. Startup failures can only be recorded when local storage remains usable.
4. The backup size limit is 256 MiB. The complete restore target is a fresh profile. Preferences are the selective live-restore category. External project files, vault contents, models and independently hosted service databases require separate backups. Secure offline copies of the profile and its keys are essential.
5. References and definitions use saved-text patterns. Optional toolchains and live GitHub writes were not all tested. No new full language server or deployment service was added. RAG evaluation checks retrieval and literal overlap. It cannot certify factual accuracy. Automatic answer generation from retrieved content, standalone reranking and subjective quality scoring are outside this implementation.
6. No physical second machine, Linux runtime, clean Windows installation without development tools, production cloud or real Kubernetes cluster was used for this release qualification. Loopback, native local processes, generated fixtures and archive verification have different coverage.
