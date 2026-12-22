# PASCAL Phase 4 implementation and verification report

**15 December 2026 · Windows x64 · Persistent Agent Identity and Supervised Multi-Agent Orchestration**

## Release status

Implemented and packaged the local, supervised milestone. The desktop has persistent identities, seven built-in roles, a custom Builder, explicit grants, a central planner, controlled delegation, review, execution monitoring, recovery and consolidated evidence. The package and tests use the existing Python, pywebview, WebView2, HTML and JavaScript architecture. No additional runtime dependency was introduced.

The model boundary was exercised with deterministic test doubles and an actual HTTP request to a local provider fixture. No live AI provider account, production inference service or live Windows credential vault was used. A Tools only run returns actual local results. It does not produce AI reasoning. The planner is deterministic and bounded. Extending it to open-ended planning, cross-provider model discovery and automatic model optimization remains future work.

| Deliverable | Location |
|---|---|
| Editable project | [Source root](../), [Python services](../pascal/), [desktop frontend](../pascal/ui/) |
| Desktop and CLI | [Windows workstation](<../dist/PASCAL/PASCAL Workstation.exe>), [command line](../dist/PASCAL/pascal.exe) |
| Portable distribution | [Extract the entire archive](../dist/PASCAL-Windows-x64.zip) |
| Instructions | [Using Agent Manager and Agent Monitor](../README.md#agents-and-supervised-objectives) |
| Design and scope | [Consolidated plan](PHASE-4-PLAN.md), [architecture and developer contract](AGENT-ARCHITECTURE.md), [roadmap](EXECUTION-ARCHITECTURE.md#incremental-roadmap) |

Close earlier PASCAL instances and schedulers before upgrading. Back up the data folder shown in **Settings → Storage**, including the SQLite files and private `.approval-key`. The first open upgrades the database. Verification used disposable data directories. The existing user profile was not deliberately opened, migrated or sent to any model. Older builds may reject schema 5. Restore the prior application and compatible data together if a rollback is necessary.

## Implemented architecture and behavior

* **Identity and configuration.** UUIDs are independent of models. Each new version preserves earlier configuration, execution associations and audit records. The registry distinguishes built-in and user-created identities. Built-ins retain their default role and can be disabled. Users can preview and validate settings, save changes, duplicate, export, import, grant, test and retire custom agents. Editing a definition clears previous grants across scopes. Portable definitions include instructions and omit authority, provider credentials and history. Imports and duplicates are initially disabled.
* **Specialization.** Coding uses selected text files, diagnostics and reviewed changes. Research reads local documentation. Testing runs PASCAL assertion suites and syntax checks. Security inspects authorized code and dependency evidence for defensive review. System inspects host data or selected logs. Network uses interface, IP, DNS and TLS tools. Infrastructure inspects selected deployment documents and package manifests. No live web search, cloud administration or remote worker is advertised.
* **Planning and collaboration.** The local coordinator matches objectives to categories, explicit resources and granted tools. An operator can also build a custom graph. Every plan persists before starting. Each task pins an agent version, objective, scope, parent, explicit prerequisites, expected output, inputs, priority and timeout. Cyclic graphs are refused. Independent inspections run in parallel, and ready tasks wait for successful prerequisites. Only the coordinator assigns work. Prerequisite handoffs carry bounded findings and execution references. A task may request clarification or review. The operator can retry eligible failures or reassign them. Opposing verdicts for the same resource require a recorded decision. The consolidated view keeps observations separate from advisory model output.
* **Autonomy and security.** Manual mode requires initiation of each ready task. Supervised mode admits ready operations after explicit plan start. Autonomous mode is rejected. Agents begin with no access. A grant in Global mode does not authorize a project. Per-agent tool selection, scope grants, the project grant map, live policy, the assignment, the registry entry and exact approval all constrain execution. Prompt text supplies no authority. Nested test tools also require grants. Project-only access uses the existing canonical path checks and project-specific credential service. No arbitrary agent shell, extension code, unbounded messaging or credential tool was added.
* **Authorization.** The Phase 2A ledger binds the caller, agent ID and version, objective, task, attempt, project, parent run, tool, target, normalized arguments and policy. The normal local reviewer displays requester and reason. A source or preview read, model transmission, external diagnostic and file replacement each require human review. Additional read-review policy still applies. A model fallback requires its own disclosure approval. Approved work must pass the final dispatch check. Neither the agent nor the coordinator has a review token.
* **Execution and monitoring.** The existing desktop pool executes registered task roots and ordinary registered child calls through Phase 1 and Phase 2B. The monitor shows dependency numbers, attempts, approvals, errors, observed progress and details including CPU time when available. The timeline records signed decisions and run events. Scoped CLI commands show the registry, history and objective graph. Switching projects leaves active work bound to its original scope. Existing workspaces and independent tools remain accessible.
* **Failure and recovery.** A failed test or syntax check cannot be converted into success by model commentary. Pause holds new operations at a tool boundary. Cancellation is cooperative. Shutdown closes outstanding requests. Owner loss interrupts work and stops automatic continuation. Uncertain effects require inspection and reconciliation in Execution History. Applied edits and unresolved operations are ineligible for automatic replay. New eligible attempts retain the original task ID and require fresh approvals.
* **Storage.** Schema 5 adds `agents`, `agent_versions`, `agent_grants`, `objectives`, `agent_tasks`, `agent_edges`, `delegations`, `agent_runs` and `agent_events` in one immediate SQLite transaction. Foreign keys and indexes preserve identity, version, task and run associations. The migration leaves prior signed rows, receipts, projects and run records intact. Task envelopes and consolidated results are encrypted with a key derived separately from the private approval key. Standard events record identifiers and bounded diagnostics. Agent run trees remain linked even when ordinary history is pruned.

## Changed-file inventory

| New files | Purpose |
|---|---|
| [agents.py](../pascal/agents.py) | Registry, role defaults, version validation, grant management, scoped history and encrypted task envelopes. |
| [orchestration.py](../pascal/orchestration.py) | Planning, validation, assignment transactions, dependency scheduling, controls, evidence aggregation and recovery. |
| [agent_runtime.py](../pascal/agent_runtime.py) | Trusted principal, registered task and provider handlers, context projection, signed review handoff, selected source and digest-checked edits. |
| [agents.js](../pascal/ui/agents.js) | Manager, Builder, grant editor, limited tests, assignment forms, live graph and controls. |
| [test_agents.py](../tests/test_agents.py), [agent_smoke.py](../tests/agent_smoke.py) | New agent integration tests and shared real-frontend smoke checks. |
| [Plan](PHASE-4-PLAN.md), [agent architecture](AGENT-ARCHITECTURE.md), [release report](PHASE-4-REPORT.md) | Design, internal interface, delivery evidence and limitations. |

| Modified files | Purpose |
|---|---|
| [store.py](../pascal/store.py), [lifecycle.py](../pascal/lifecycle.py) | Migration, foreign keys, execution linkage, live grant check, tree retention and restart hook. |
| [permissions.py](../pascal/permissions.py), [engine.py](../pascal/engine.py) | Trusted agent caller, approved scope, protected resource checks, hidden internal tools, dispatch recheck and uncertain edit handling. |
| [projects.py](../pascal/projects.py), [engineering.py](../pascal/engineering.py) | Project permission ceiling, active work protection, grant removal and nested test attribution. |
| [assistant.py](../pascal/assistant.py) | Shared provider transport with bounded timeout and existing chat/operator behavior. |
| [desktop.py](../pascal/desktop.py), [cli.py](../pascal/cli.py) | Operator dispatch, existing Jobs integration, shutdown and scoped CLI monitoring. |
| [index.html](../pascal/ui/index.html), [app.js](../pascal/ui/app.js), [projects.js](../pascal/ui/projects.js), [workspaces.js](../pascal/ui/workspaces.js) | AI navigation, project shortcuts, approval attribution and keyboard focus correction. |
| [test_execution_contract.py](../tests/test_execution_contract.py), [test_lifecycle.py](../tests/test_lifecycle.py), [test_projects.py](../tests/test_projects.py) | Expected current and future schema numbers and reconstruction of pre-agent fixtures. Earlier coverage and assertions remain. |
| [desktop_smoke.py](../tests/desktop_smoke.py), [windows_package_smoke.py](../tests/windows_package_smoke.py) | Browser, WebView2 and packaged CLI coverage. |
| [README](../README.md), [execution architecture](EXECUTION-ARCHITECTURE.md), [prior report](PHASE-3-REPORT.md) | Instructions, revised roadmap and historical build annotation. |

Generated outputs include both executables, the adjacent runtime, licenses and portable ZIP. Existing Jobs, host, automation, native terminal, CSS, dependency manifest and build specification were reused.

## Verification evidence

| Check | Observed result |
|---|---|
| Baseline before changes | All 94 earlier tests passed in 153.422 seconds. |
| Full source suite | `python -m unittest discover -s tests -q` passed **122 of 122** in **75.827 seconds**. The suite included the 94 earlier cases and 28 new agent cases. An independent rerun after packaging passed **122 of 122** in **82.643 seconds**. |
| Identity and policy | Create, edit, duplicate, enable or disable, version preservation, retirement, restart, invalid tool/provider/policy combinations, limited tests and empty imported grants passed. |
| Scheduling | Real parallel rendezvous, sequential and review dependencies, graph validation, prerequisite blocking, assignment changes, manual start, pause, resume, individual and objective cancellation, timeout and aggregation passed. |
| Security | Forged caller, changed parent and changed target failed against a live approved row. Restricted tool, attempted profile switching, self-review, unauthorized nested tests, stale versions, wrong project, outside path and disabled network checks passed. Identical credential identifiers used the scoped keyring fixture. |
| Model integration | The local HTTP fixture received a real reviewed request over the configured Local transport. A controlled proposed change went through distinct source, model and edit approvals. The final file hash and a dependent source check passed. Replacing source content before dispatch refused the write and prevented retry. Simulated response tests covered malformed replies, failure, timeout, fallback with preserved context, conflicting findings, clarification, review and injected tool fields. |
| Migration and restart | Schema 4 conflict injection produced rollback. Repeating initialization preserved prior project, activity, run, document and approval fixtures and passed the foreign-key check. Earlier migration, receipt and concurrency tests passed. Synthetic process loss exercised uncertain-outcome reconciliation. Shutdown settled a pending review. |
| Independent interruption check | A disposable child process exited abruptly during a real Research Agent file review. Reopening the database preserved objective, task and both execution IDs. The parent was interrupted, the pending request was cancelled and no action was replayed. |
| Independent seven-role check | A single Tools only graph completed seven tasks and 15 linked runs, including a nested assertion. It verified project inventory, dependency manifest, syntax, test result, SHA-256, system information and network interfaces. SQLite integrity and foreign-key checks passed. |
| Source browser | Installed Chrome passed all workspace navigation, compact Command Center layout, palette, setup, terminal, workflow, approval, history, progress, cancellation, limits, project discovery, import, settings, file access and Global return. It also approved a project Research Agent read, built a custom agent, checked its digest and completed a two-agent system/network objective. |
| Windows package | PyInstaller 6.22.3 with Python 3.11.9 built the x64 release after successful source verification. Native WebView2 passed the same new agent checks. The packaged CLI observed eight agents and two completed Global objectives, matched the desktop digest, required approval for copy, rejected replay, reported byte progress and denied a path outside the project. Project opening and Global return passed. Embedded PowerShell returned 2954. |
| UI preservation | The Phase 3 and current stylesheet, icon script and two SVG assets matched byte-for-byte. The Command Center render function also matched after newline normalization. |
| Static verification | Ruff E9, F and I passed. All 28 Python source and test files passed the formatting check. Node syntax checks passed for the four changed JavaScript files. `pip check` found no broken requirements. |
| Package integrity | Verified all 171 previous files against the Phase 3 archive before replacing the build. The Phase 4 archive passed CRC verification. All **172 files** matched the tested directory byte-for-byte. Every bundled UI file matched its source. The compiled code objects for all 18 application package modules in each executable matched a fresh compilation of the source. |

Additional checks above are separate from the 122-test count. During development a shutdown callback outlived a temporary workspace, a test environment restore interfered with Git, and concurrent file monitoring exposed races around transient SQLite sidecar files. The fixes included draining worker futures, scoping environment restoration to the test data directory, comparing filesystem identities without separate existence probes and keeping the journal open for the duration of a worker. A palette focus issue and an ambiguous browser selector were also corrected. The final browser and packaged checks used the corrected paths.

| Artifact | SHA-256 |
|---|---|
| Windows workstation | `E499CF0D69325F281685861CAD4F012CF06052EA9E10BD2B6F455437B103530E` |
| CLI | `1CC3A678FF27CC6020B873D88B059AE86E51F7C8D2DB0F9E0154CBCBDC70BBDD` |
| Portable ZIP, 29,447,239 bytes | `27A15E1269342ADEF3D17343D5D826038FE9BAEA2078E66F9FFEF84E26617633` |

## Limitations, risk and deferred work

* **Qualified locally.** Tests used this Windows host. PyInstaller issued warnings for `pycparser.lextab`, `pycparser.yacctab` and two OpenConsole references to `ext-ms-win-uiacore-l1-1-0.dll` and `ext-ms-win-uiacore-l1-1-1.dll`. Native smoke tests passed here. Clean-machine, cross-platform, real cloud and live credential-vault verification remain open. No independent security audit was performed.
* **Bounded planning.** Up to 16 nodes per objective. Routing recognizes selected English terms and categories. An authorized subset may be suggested. Inspect the plan for missing work or add assignments explicitly. Completion certifies the recorded tasks only. No arbitrary code runner, unrestricted model tool selection, independent agent delegation or guaranteed natural-language understanding is included. The test runner covers declarative PASCAL assertions. Agent edits cover one supported existing UTF-8 project file up to 24,000 bytes per task.
* **Partially implemented provider automation.** Preferred model and optional fallback use the one configured provider endpoint in the current scope. Model compatibility is checked by the text response contract at invocation. Fallback is visible, separately reviewed and recorded. An unavailable provider or missing credential fails closed. Automatic cross-provider routing, capability discovery, live failover and provider-specific performance tuning remain unverified or deferred.
* **Security and operational limits.** Local checks depend on the trusted OS account and application. The process is not an OS sandbox. Approving disclosure can send selected contents to a provider. Review every payload and keep secrets out of labels, instructions, input files and free text. Closing or cancelling cannot retract a request already sent. File identity checks cannot eliminate all races with external writers. Keep backups. Linked execution and agent records are retained and can increase database size. Use the originating desktop for active controls. Model findings and review decisions require human judgment.
* **Deferred.** Persistent agent memory, complete knowledge management, remote agents, distributed workers, unrestricted autonomy, third-party code loading, marketplace, external SDK and production cloud orchestration remain out of scope.

**Recommended next milestone** is local project knowledge and memory with explicit source permissions, provenance, revocation and scope-filtered retrieval. Before expanding model access, qualify one user-selected live provider and the Windows vault in a disposable project. No next-milestone implementation was started.
