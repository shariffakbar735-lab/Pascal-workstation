# PASCAL agent architecture and internal contract

**Implemented in Phase 4 · 15 December 2026**  
See the [operator guide](../README.md#agents-and-supervised-objectives) and the [verification report](PHASE-4-REPORT.md).

## Control and execution

The authenticated desktop passes a local operator intent to `agents.manage` or `Coordinator.handle`. These entry points reject nested execution. A scoped desktop epoch protects stale requests. CLI catalog, history and graph commands use the same scoped reads. The monitor polls the SQLite snapshot and renders a dependency table, task evidence, approvals, progress when measured, CPU milliseconds when available, and an ordered journal.

1. The registry seeds seven definitions once per OS account. Each definition has a UUID, owner, home scope, built-in key or custom type, creation and update timestamps and current immutable configuration version. The configuration stores name, description, role, specialization, instructions, provider, model, optional fallback, categories, tools, permission profile, autonomy, output preference and enabled state. The original built-in role remains fixed. A duplicate gets a new identity and no grants.
2. The local planner maps recognized objectives and a selected resource to available specialists by category, built-in role and effective tools. Users can instead compose explicit assignments. A planned objective is inspectable before execution. Each node pins an agent version, tool, inputs, description, expected output, parent, prerequisite IDs, priority, review flag, scope and timeout. Dependency numbers are converted into stable task IDs. Topological elimination rejects cycles and invalid references before the transaction commits.
3. A desktop owns a running objective through its session, process ID and process creation time. An immediate transaction claims ready nodes and inserts an attempt per delegation. Independent inspections can run concurrently. A write runs alone within its objective. Cross-objective races are handled by the existing effect checks and source digest verification. No agent may add work or delegate directly. Failed prerequisites block descendants. The operator can reassign eligible tasks to a compatible agent.
4. The coordinator uses the existing Jobs pool and the existing registry. Each assignment calls `engine.execute_request` on the registered internal `agent.task`. It creates an ordinary lifecycle root with an idempotency key per task and attempt. File, transformation, diagnostic, model and edit requests are registered children. Declarative tests create grandchildren with the same principal. The root budget limits its children. The shared limits govern concurrent roots, queueing and timeouts. Dedicated coordination metadata records why these tools ran.
5. A frozen claim travels with the worker context. It binds scope, desktop, agent ID, configuration version, objective, task and delegation attempt. Its session string becomes part of the signed caller identity. Lifecycle insertion links the durable attempt before dispatch. The live claim, selected project and effective grants are checked when attaching a run, describing an action and entering the handler. A GUI request cannot supply a claim. Internal tools are excluded from ordinary command and workspace catalogs. Authorization independently rejects direct invocation.
6. A tool result must validate and have a completed execution. Failed assertions and invalid diagnostics fail the task even if the diagnostic tool ran successfully. The result separates observation and execution ID from model commentary. Raw source and previews are omitted from stored evidence. The coordinator reports task counts, failures, evidence and advisory findings. Opposing structured verdicts for one resource produce a conflict requiring an operator decision. A requested review or clarification stops dependent work. Clarification can be supplied on an eligible retry. A recorded review preserves the initial findings. Start a new plan for any follow-up action.

## Roles and limits

| Role | Available evidence and responsibilities |
|---|---|
| Coding | Directory list, source read, syntax checks, hashes and reviewed single-file replacement with a configured model. |
| Research | Selected documents, local inventory and hashes. No general web search. |
| Testing | Local declarations in PASCAL assertion suites, syntax checks, selected tests and approved transformations. Each nested case needs its own grant. |
| Security | Defensive review of selected code, hashes, manifests and syntax. Severity and remediation can be requested from a model. |
| System | Local system information, interfaces and a user-selected project log preview. |
| Network | Local interfaces, IP calculation and reviewed DNS or TLS diagnostics for a specified host. |
| Infrastructure | Selected deployment documents, directory and dependency inventory. No live cloud or cluster control. |

The tool allowlist in `agents.py` is a ceiling. Built-in descriptions and prompts confer no rights. Tools-only agents return actual observations without generating simulated model prose. All built-ins start with no grants. Global agents need separate grants inside each project. A project-local custom definition is visible only in its own scope. Project assignments must pass the Phase 3 project grant map as well as the per-agent scope grant and configured tools. Agent Manager updates the project ceiling and grant rows atomically. Changes invalidate reviews. Retiring an agent revokes access and leaves all version and audit records intact.

Manual mode requires an operator start for each task. Its fixed nested steps cannot be expanded by the model. Supervised mode schedules ready tasks within the inspected plan. A Manual agent remains manual inside a Supervised objective. The unavailable Autonomous mode is rejected by the backend. The coordinator can request a permitted action and has no approval credential of its own. Workstation and project network and modification switches remain upper bounds. Agents cannot issue arbitrary shell commands, execute source code, choose arbitrary URLs, run unrestricted workflows, read the credential store or direct another agent.

## Human decisions and provider boundary

Phase 2A signs the normalized argument fingerprint, target, filesystem identity where relevant, caller, tool version, parent run, project and current policy. Display metadata is resolved from the request run and immutable configuration. Reviews are decided with the existing local Reviewer. A worker waits cooperatively and hands the same arguments back under the original parent only after approval. Settings and CLI reviewers work with the same ledger. Agents never receive review tokens. Rejection, expiry, scope changes, cancellation and stale configuration stop dispatch. Approval always precedes a provider request, DNS or TLS action, source or preview read and file edit. Other project reads respect the project's read-review setting.

Provider selection is explicit. The existing AI Providers UI configures one endpoint per scope. A model-backed definition pins a provider kind, preferred model and optional different fallback model on that endpoint. The provider must exist in that scope. The runtime uses the existing OpenAI-compatible, Anthropic or Gemini text transports and obtains credentials only from the selected scope. No cross-scope credential fallback exists. Local model use also requires network permission for agents. Compatibility is validated at invocation by parsing a constrained JSON text contract. No native function calling is assumed. No full model catalog, cost optimizer or automatic cross-provider routing is implemented.

The context is limited to the objective, assigned task, specific resource, project name, short prerequisite findings and run references, explicit clarification and bounded tool evidence. Instructions are separate from user context. Source text is included only for the selected read. A human reviews the complete provider payload before disclosure. The model can return a finding, a pass, concern or unknown verdict, an optional review or clarification request, and only on an assigned edit, replacement text. Extra fields are rejected. The model cannot select a different tool or path. A fallback makes a new reviewed request with identical task context. The journal records both selections and the original diagnostic. Provider HTTP failures, timeouts and malformed outputs are reported using bounded diagnostics. Model text is advisory. It never certifies an action.

Edits apply to an existing supported, non-hidden, project-relative UTF-8 file up to 24,000 bytes. The signed input contains the absolute normalized path, original digest and proposed full replacement. The handler checks the original digest twice, writes a sibling temporary file, flushes it, replaces the target and verifies the final SHA-256. Keep backups. A concurrent external writer can still race these checks. Replacement can change filesystem metadata, and concurrent observers can see intermediate states. A stopped operation gives no rollback guarantee.

## Persistence and recovery

Schema 5 adds nine tables inside the existing `BEGIN IMMEDIATE` migration. SQLite foreign keys are enabled per connection. Older signatures, rows and receipts are left intact. No project grant is inferred from earlier operator permissions.

| Tables | Contract |
|---|---|
| `agents`, `agent_versions`, `agent_grants` | Stable account identities, unique built-ins per owner, immutable version snapshots, explicit agent / project / tool key. |
| `objectives`, `agent_tasks`, `agent_edges` | Indexed scope and creation time, encrypted objective title and final result, ordered tasks referencing version and optional parent, unique prerequisites. |
| `delegations`, `agent_runs`, `agent_events` | Assignment attempts, state, timing, encrypted results, links to actual lifecycle runs and indexed event sequence per identity and objective. |

Private task inputs, results, decisions and objectives use AES-GCM with a distinct derived key and row-specific associated data. Approval previews use the existing encrypted preview mechanism. Inputs, file contents, model messages and provider responses are excluded from event details. Configuration and audit metadata including labels, tool IDs, model identifiers, approved resource paths, project IDs and caller identities are local application data. Never put secrets in configuration, instructions, labels or free text. The OS credential store is separate. Loss of the private approval key can prevent use of existing protected records. Linked execution trees are retained beyond ordinary history pruning. Account and project restrictions are application-level. They do not defend against a compromised OS account or application. Archiving an active project is blocked. Removing a project retains historical evidence, which becomes inaccessible through the removed project scope.

Pausing holds dispatch at the next boundary. A running tool can finish. A pending review can expire and wall-clock deadlines continue. Cancellation propagates through the lifecycle run tree. Desktop shutdown revokes pending reviews, closes admission, cancels in-flight trees and waits a bounded time for workers. External calls may outlive the stop request. On restart, the lifecycle checks process birth and owner, closes abandoned agent reviews and marks uncertain effects for reconciliation. The graph records interrupted tasks and refuses replay of uncertain work. Unclaimed work needs explicit resume. Retries and reassignments require an eligible state, no unresolved run, no previously applied edit, and fewer than six attempts. Each new attempt preserves the original task and obtains fresh approvals. Check Execution History to reconcile uncertain actions. Resolution never invokes a tool.

## Internal developer interface

| Entry point | Responsibility |
|---|---|
| `agents.manage(action, data)` | Local operator registration, preview, version-checked edit, enable, scope grants, export, import, retirement and history. |
| `orchestration.suggest`, `create`, `inspect` | Local plan suggestion, DAG validation and snapshots. A task supplies agent_id, tool and args, plus optional depends, parent, review, description, expected, priority and timeout. |
| `Coordinator.handle` | Only the trusted adapter controls plan start, initiation, pause, resume, cancellation, retry, reassignment and resolution. |
| `agent_runtime.Claim`, `_context`, `invoke` | Internal principal, minimum task context and shared execution adapter. Future context providers must return explicit authorized references. No arbitrary code is loaded from a definition. |
| `agent_runtime.task`, `_evidence`, `TaskError` | Structured result submission and bounded failures. Commands from a model are never executed. |
| `lifecycle.progress`, `checkpoint`, `events`, `cancel` | Existing measured progress, cancellation, stream of ordered events and shared monitoring. |
| `orchestration.recover_locked` | Reconcile graph ownership within Phase 2B recovery. |

Persistent knowledge, agent memory, external SDKs, third-party agent code, remote machines, distributed scheduling and unrestricted autonomy remain future work.
