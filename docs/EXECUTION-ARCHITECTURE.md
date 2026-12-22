# PASCAL execution architecture

The current local runtime integrates [project management and isolation](#phase-3-project-management-and-isolation) with the [Phase 2B lifecycle](#phase-2b-execution-lifecycle), Phase 2A approval ledger and Phase 1 dispatcher. Earlier sections record the original design decisions. Current workspaces use schema 8 with [supervised agents](#phase-4-supervised-agents), [knowledge and memory](#phase-5-knowledge-and-memory), [authenticated workers](#multi-machine-operations) and the [Network Laboratory](NETWORK-ARCHITECTURE.md). The optional activity log remains separate from the durable run timeline.

## Decision and Phase 1 boundary

Keep the Python registry, local SQLite store, native webview, and existing workspaces. A typed request enters the same synchronous engine from every caller. A run gets an engine-issued identifier, source and parent correlation. The engine preserves existing return values and exception behavior for legacy callers. Recorded failures receive stable categories without storing arguments or results. History remains optional. A storage error after dispatch is reported through application logging so it cannot turn a completed mutation into an apparent retryable failure.

Future requests can carry an authenticated principal reference, project scope and target reference. These must be resolved at trusted adapters and checked against policy before dispatch. An execution profile is a server-side policy selection. A caller label or user-supplied target never grants authority. Keep approvals bound to the tool version, normalized arguments, principal, target, expiry and nonce. Manual requires direct user intent, supervised pauses at configured gates, and autonomous is restricted to explicitly delegated low-risk capabilities.

Use the run identifier for a future queued/running/terminal lifecycle and monotonic per-run event sequence. Progress and cancellation belong to an execution context passed through a handler adapter. Cancellation is cooperative until an adapter establishes termination, and an interrupted mutation can have an unknown outcome. Persist attempt identifiers separately from logical runs before adding retries. Route by target and handler capability only after enforcing policy locally. Keep deterministic workflow state behind an adapter whose recovery semantics must be verified against the actual Durable project.

## Phase 2 authorization and review

### Trust boundary

The desktop, embedded terminal, CLI and automation adapters enter the same dispatcher in `engine.py`. Each attempt gets a new run ID. The dispatcher validates fields and defaults, creates a private snapshot, resolves a caller and asks `permissions.py` to describe and authorize the action. Only an authorized snapshot reaches the handler. Desktop-only and CLI-only operations use private descriptors through this dispatcher so opening a shell cannot become an automation tool.

The local account comes from the operating system. GUI and embedded terminal identities also include an unpredictable desktop session ID. CLI invocation across processes uses the same OS account and workspace. A delegated invocation carries its workflow, schedule, script, extension or AI session identity. The active run and caller travel with the synchronous context. A child cannot promote itself to a direct caller. The AI-to-workflow transition retains restricted capabilities and uses the reviewed snapshot of the workflow. Scheduled workflows and their steps have linked parent and child runs.

| Decision | Policy for this release |
|---|---|
| Allow | Registered local reads and transforms. Network tools require network access. Delegated steps require the registry's automation flag and the restricted capability set. Extensions are limited to local transformations. |
| Review | Copying a file, native file exports, repository and database writes, container control, package installation, mutating HTTP methods and opening a native shell require modification permission. AI plan execution, clearing history and CLI or terminal replacement of existing workflows or scripts require separate review. |
| Deny | Unknown profiles, unavailable capabilities, privileged delegated steps, protected internal state, disabled operations and mismatched approvals stop before dispatch. There are no grants for arbitrary file deletion, process control, service management, administrative elevation or arbitrary remote commands. Phase 6 permits four read-only worker operations with explicit grants and one-use review. |

The existing network and modification settings default to enabled for compatibility. Enabling modifications still requires a direct review for mutations. The network preference controls registered network tools, installation guide links and cloud provider requests. The existing local model adapter can use a loopback service. Shell input checks live modification permission. UI settings, local document management, status polling and terminal transport remain adapter functions. In browser mode the browser manages its own downloads. The native save dialog supplies the export path and the service binds it to the exact content. No profile grants OS privileges.

### State and persistence

SQLite initialization runs the version 0 → 1 legacy upgrade and the version 1 → 2 migration under one immediate transaction. Existing settings, documents, schedules and activity remain in place. Older activity rows receive a nullable `approval_id`. Newer unsupported schemas are refused. A failed migration rolls back its DDL and version change.

* `authorization_state` stores a monotonic revision. A network or modification setting change increments it in the same transaction as the settings write. The policy identifier also contains a code version and the effective flags. Re-enabling an option cannot revive a grant.
* `approvals` stores the request ID, request run, optional parent, execution run, tool and version, caller type and identity, target, capabilities, argument fingerprint, policy version, timestamps, decision identities, status, outcome, temporary encrypted preview and row signature.
* `approval_receipts` uniquely binds a consumed ID to one execution run and timestamp. Restoring just an older signed approval row cannot bypass a surviving receipt. The ledger remains active if activity recording is disabled or cleared.

The first request creates a random 32-byte key in the private workspace. HMAC-SHA256 authenticates canonical arguments and separately authenticates each record. For filesystem tools the fingerprint includes the resolved path arguments, file and parent object identities where available. A new destination requires a fresh review if another file appears there. Docker control also binds the selected context or endpoint digest and container name. Review previews use AES-GCM from `cryptography` with a derived key, random nonce and approval ID as associated data. HTTP tokens, header contents and query values are hidden in previews but bound by the fingerprint. Reviewers can see request bodies, SQL and workflow text. Paths and other target metadata remain readable in SQLite. Terminal transitions clear the preview field. SQLite pages, logs and backups can retain old data.

### Decision and consumption

1. A reviewable operation creates a **pending** row with a five-minute lifetime. The engine commits the request before reporting `approval_required`. A missing UI never implies consent. A standalone CLI invocation exits with code 3. A rejected policy check fails without issuing a grant.
2. Inspection requires the requesting local account and a trusted reviewer outside an executing tool. The authenticated desktop session or interactive CLI issues a review token tied to the inspected signed state. An explicit decision records **approved**, **rejected** or **cancelled**. An unused approved request may be cancelled. A stale or foreign review token fails.
3. The inline desktop flow resubmits after approval. A CLI or embedded terminal caller repeats the command with its ID. The service recomputes the binding, validates the signed row and receipt, and checks current policy and time. A changed request cannot consume another action's approval. Open requests become **expired** on access after the deadline or a backward clock jump before creation. Policy changes invalidate open rows and mark them **cancelled** on refresh.
4. A SQLite `BEGIN IMMEDIATE` transaction inserts the unique receipt and changes the signed row to **consumed** with outcome **unknown**. Both changes commit before dispatch. Storage failure blocks dispatch. A final check re-evaluates target identity, parameters, expiry and policy after commit. Rejection at this boundary leaves the approval consumed.
5. The engine records success or a failure category against the execution run. A crash, interruption or failure to finalize may leave **unknown**. Never restore the approval or automatically retry. Inspect the target first. Normal activity uses the existing failure categories and links request and execution via the approval ID. Pending requests use the existing permission-denial category in activity.

### Limits and next checks

The desktop session, OS account, application code, registered handlers and local data directory form the trust boundary. Review tokens prevent stale or cross-session decisions but cannot establish human presence in a compromised desktop or terminal. Protect the key and database together. The key uses private creation permissions on POSIX and inherited profile ACLs on Windows. Losing the key blocks validation of existing records. A process controlling the account or rolling back the entire workspace can subvert local controls. The list shows up to 200 records with open requests first. There is no background expiry worker or ledger retention policy.

SQLite cannot transact with filesystem operations, network services or external programs. An object can change after the last check, including in-place file edits, a Git working tree, DNS resolution or an external context definition. File identity binding does not freeze file contents. Existing native shell processes act with the user's privileges. Revoking permissions cannot undo an operation already dispatched. These boundaries need separate controls before untrusted executable plugins, unattended privileged actions or privileged worker operations can be considered.

For future adapters, authenticate principals separately and intersect the parent's delegated capabilities with the recipient's allowed set and the target's policy. A new caller type must be explicitly mapped. Keep reviewer authority outside the execution context.

## Phase 2B execution lifecycle

The desktop queues a typed request through `jobs.Jobs`. A local bounded thread pool invokes the same prepared dispatcher used by synchronous clients. The CLI, embedded terminal, scheduled jobs, scripts, AI plans and workflows keep their existing return and error contracts. Private desktop actions enter the dispatcher from the authenticated HTTP request thread. The service creates an attempt before validation. A context variable carries the current attempt, owner, inherited deadline and parent relationship into nested calls. Sequential children share their root slot. The scheduler retains its existing due-time claim transaction.

### Persistence and transitions

The existing immediate migration transaction upgrades versions 0, 1 and 2 through to schema 3. It adds `runs` for snapshots, `run_events` for ordered changes and `run_keys` for compact durable intent reservations. No original table is replaced. Earlier activity and signed grants keep their original IDs. Pre-upgrade history has no fabricated progress or execution events. Version 4 and above are rejected. Run snapshots retain only redacted input field names, the output type or error category, and operational metadata. Payloads stay with the caller. The optional activity log and signed approval ledger remain independent.

| Current state | Legal next states |
|---|---|
| Created | Queued, failed, interrupted |
| Queued | Validating, cancelling, failed, interrupted |
| Validating | Running, awaiting approval, approved, cancelling, failed, interrupted |
| Awaiting approval | Approved, cancelled, failed |
| Approved | Running, completed on handoff, failed, cancelled, cancelling, interrupted |
| Running | Cancelling, completed, failed, interrupted, unknown outcome |
| Cancelling | Cancelled, completed, failed, interrupted, unknown outcome |
| Interrupted | Unknown outcome when effects may have occurred |
| Unknown outcome | Recovery required |
| Recovery required | Completed or failed following explicit operator reconciliation |
| Cancelled, completed or failed | No further transitions |

Each transition verifies the previous state under the SQLite write lock. Its event and snapshot commit together. A retry has its own ID, a unique predecessor and an attempt number. The parent chain, step position and previous sibling identify the sequence order. A global cursor orders changes across a run tree. Each attempt also has a contiguous event sequence. Event readers can request changes after a cursor in batches of 300. The desktop uses authenticated polling on the existing loopback transport. The CLI can follow events from a second process. Tools can call `lifecycle.progress` and `lifecycle.checkpoint`. Only measured bytes, items or steps are reported. The worker CPU measurement is thread CPU time, including nested work on that thread.

### Authorization and stop semantics

Signed review writes update associated attempts inside the same SQLite transaction. The original request waits for approval and releases its slot. A grant leaves it waiting for explicit resubmission. On consumption the original request records an authorization handoff and links to the distinct execution attempt. The handoff does not imply that the handler succeeded. The execution attempt records the consumed grant and an effect fingerprint in the receipt transaction. A cancellation before consumption invalidates the associated open review. A cancellation after consumption cannot restore the grant. Authorization, current policy and dispatch checks still precede the actual handler.

The database bounds concurrent roots and waiting work across processes using the same local workspace. Queue time and retry backoff count against an attempt's monotonic budget. Child deadlines cannot extend the parent deadline. Cancellation walks the descendant tree and retry chain. The scheduler stops claiming work on shutdown. The desktop signals owned jobs, cancels its open reviews and waits for cooperative cleanup. Blocking libraries and interactive installers may still need to return or reach their own timeout. The engine does not forcibly stop arbitrary Python threads. Host commands poll their owned process and attempt bounded descendant cleanup. A native interactive shell remains under its separate session lifetime.

### Recovery and duplicate prevention

Startup and periodic recovery compare the owner PID and process birth time. An inaccessible owner is treated conservatively as alive. Dead owners leave interrupted attempts. A started, approval-protected action also records unknown outcome and recovery required. CLI requests can still be explicitly reviewed within their original lifetime. Abandoned desktop reviews are cancelled. Recovery never automatically dispatches. No existing tool supplies a durable resume checkpoint. An interrupted read can be retried explicitly with a matching request. A verified reconciliation records the operator and outcome without changing the original signed approval or starting another operation.

An optional per-account key reserves an intent in the local workspace. SHA-256 digests and the originating run ID survive run-history retention. A matching signed approval can complete its handoff using the same key. Protected operations also check a keyed fingerprint of the tool, target and normalized values to block an identical active or unresolved action. Different spellings or semantic equivalents can produce different fingerprints. There is no distributed exactly-once guarantee.

The safe retry allowlist covers specific transforms, checksums, file inspection and selected local reads. Retry binding checks the caller, tool version and input fingerprint. Automatic retries require a connection or timeout exception from eligible handler work. User cancellation, expired budgets, nested actions and approvals are excluded. Automatic retries default to zero and are limited to five with exponential backoff capped at 30 seconds. Manual retry chains are limited to six attempts. Retention removes finished trees together and keeps unresolved work. See [the Phase 2B report](PHASE-2B-REPORT.md) for verification and known limitations.

## Phase 3 project management and isolation

### Identity and trusted entry points

One local SQLite database retains the shared scheduler, capacity controls, recovery and signed receipts. A project has a server-issued UUID, owner OS identity, canonical directory, filesystem device and object identifiers, profile revision and timestamps. A root cannot contain PASCAL data, overlap another registered root or be a link. The empty scope represents Global mode. An archived ID cannot dispatch. Restoring checks root identity. Removing and re-registering creates a distinct identity.

The standalone CLI enters an explicitly selected project for one invocation. Each authenticated desktop keeps a selection and a generation counter. Old requests are rejected after switching. A document reload discards UI buffers. Native shells must close before switching. The embedded terminal cannot select another scope or expand host environment variables inside a project. A submitted job captures its original context even if the user changes projects. Only the original desktop and matching project may collect results or use its retry cache.

The project context flows through the existing dispatcher, run context, policy, tools and store. Project identity never comes from tool arguments. Nested handlers cannot enter a different scope. A background schedule carries the owning project ID and executes through the same workflow entry point. The scheduler excludes archived projects. Global and project jobs continue to share workspace admission limits. Activity, durable history, review queries, retry authority, idempotency keys and run controls include the selected scope.

### Schema 4

The immediate upgrade transaction runs after the earlier migrations. The new `projects` table stores identity, ownership, profile JSON, revision and recent use. `project_activity` records user and time for lifecycle changes. The migration adds an indexed `project_id` with an empty Global default to `activity`, `runs` and `approvals`. It rebuilds `docs` and `schedules` under composite primary keys, copying the original rows before dropping the old tables. The previous nullable activity correlations, event sequence numbers, authorization state, consumption receipts and idempotency digests remain intact.

Nonempty project IDs participate in the approval signature and action binding. Global signatures retain their original canonical representation. The policy version combines Global authorization revision and flags with the selected ID and profile revision. Changes invalidate open project reviews. The authorization and dispatch checks re-read the current scope and validate root identity. A project can narrow Global access but cannot enable a disabled Global operation. New projects default to no network, no modifications and no operator tool grants. Optional review covers registered file, directory and network reads. When required, unreviewable delegated steps fail closed.

### Files, repositories and credentials

Project paths resolve from the registered root. Reject traversal, outside absolute paths, links, junctions, shared hard-linked files, non-regular destinations and Windows stream syntax. Check SQLite sidecar paths and constrain Git to its associated local directory. Scoped Git uses a reduced child environment, disabled hooks and global configuration, literal path handling and restrictions on external references. Linked worktrees, custom execution configurations and machine-wide operations require Global mode. Path checks reduce escape risks but cannot lock the entire file tree against concurrent changes.

Saved requests, bookmarks, workflows, scripts, local extension manifests, provider configuration and token metadata use scoped document keys. Existing Global provider keys keep their original service name. Project AI and named API credentials use a project-specific OS credential service. A bearer alias is bound to a specific HTTPS origin. The project context supplied to AI is explicit profile text. The built-in operator requires an explicit local tool list. The agent grant context also travels into reviewed workflow children. A name in the future-agent mapping does not create an agent or a new caller role.

The existing workspace renderer provides the project catalog and Engineering surface. File exploration, Git, terminals, API and database tools reuse the registry. Dependency inspection reads manifests and local package-directory names. Syntax checks parse supported files. Assertion suites use the shared execution engine and nested run IDs. Discovery examines bounded marker names under the chosen directory. It never invokes repository code or registers a result automatically.

### Lifecycle and future use

Archive invalidates pending reviews and suspends scheduling. Active or unresolved work blocks archive and removal. Deletion requires archive and exact ID confirmation. It removes registered settings, scoped documents, schedules and tracked credentials, while preserving independent audit evidence and every source file. The OS credential store and SQLite cannot commit as one transaction. Keep the workspace and its backups private. Portable exports contain selected non-secret labels, package names, Git association and relative references. They exclude the original identity, absolute root, grants, agent context, schedules, saved documents and credentials. Import explicitly selects a root and assigns a new ID.

Future agent memory and knowledge collections should key records by project and authenticated principal. GitHub credentials should additionally bind the account and organization. Plugin tools should declare required capabilities and resolved resources before dispatch. Phase 6 verifies the worker identity and requires a local project mapping on each worker. The operator establishes correspondence between the two roots.

## Phase 4 supervised agents

The [agent architecture and internal contract](AGENT-ARCHITECTURE.md) describes the implemented local registry, reviewed provider transport, immutable definitions, task graph, lifecycle, isolation and recovery rules. The [release report](PHASE-4-REPORT.md) identifies simulated and deferred capabilities. Schema 5 adds agent tables only. Project profile tool grants remain a separate restriction. The current operator-authorized planner routes by category and grants. Model interpretation and edits always require review. Manual and Supervised are available.

## Longer-term hybrid multi-agent design

The following design remains a target where broader than the implemented boundaries above.

The primary orchestrator owns the user's task, budget, delegation graph and review gates. Specialized agents have persistent identities and versioned role profiles, with bounded tasks for development, documentation, or defensive inspection. Delegation carries task and parent IDs, assigned agent, allowed tools, project reference, input artifact references, budget and deadline. Responses carry status, output references, evidence and a correlation ID. Separate trusted control fields from model-generated text. Only the orchestrator may extend the graph within policy, and agents cannot expand their own privileges.

Resolve model assignment from an agent override, project default, then user default. Enforce provider restrictions, data locality and budget before sending context. All invocations use the shared registry and approval boundary. Maintain an execution monitor showing tasks, tools, pending approvals and error states. Agent notes are private by default and promoted to shared memory through an explicit, attributable write. Restrict automated operations to approved administrative and defensive capabilities.

## Phase 5 knowledge and memory

[Knowledge and memory](KNOWLEDGE-ARCHITECTURE.md) uses the workstation database, registered source references, local FTS5 and optional vector profiles. Operator metadata edits use the desktop adapter. The shared dispatcher runs knowledge.sync, knowledge.search, knowledge.embed, knowledge.semantic and knowledge.accept. Long operations reuse Jobs, lifecycle, schedule claims, recovery and execution monitoring. Scope checks precede retrieval, delayed desktop delivery and model transmission.

Agents need current tool grants plus explicit collection or memory access. A completed task may propose a private lesson. Only the owner can approve it for indexing. Citation IDs, reasons and run references support inspection. See the [Phase 5 report](PHASE-5-REPORT.md) for qualification boundaries.

Future extensions include controlled discovery, OCR, change notifications and optional encrypted synchronization. Cross-machine synchronization would need device keys, deletion propagation, explicit conflict handling and independent consent.

## Extensions

Publisher manifests declare a stable ID, version, SDK compatibility, tool schemas, entry points, permissions, dependencies and artifact digest. Support marketplace listings, GitHub releases pinned by digest, local packages and private feeds. Verify signatures against publisher identities, display the actual requested grants, and distinguish verified publishers from user-trusted local packages. Keep the current declarative extension format supported.

Load executable extensions out of process within a platform-appropriate sandbox. Mediate file, credential and network access through a capability broker. Expose registered handlers via typed messages, timeouts and bounded output. Track installed, approved, enabled, disabled and revoked states. Stage updates, reapprove expanded permissions, drain active jobs before removal and support rollback to the previous verified version. A signed extension still runs under isolation.

## Multi-machine operations

Phase 6 registers remote.run with the existing engine. GUI, CLI, supervised agent assignments and eligible saved single-step workflows share the controller review and run ledger. The headless worker accepts signed requests during authenticated outbound polling. It dispatches a permitted operation through the same engine in a separate private profile. Each project requires worker-side registration of an existing directory. No worker is required for local use.

Schema 7 adds identity, group, invitation, scoped grant, revocation, heartbeat, delivery, audit and receipt records. A run retains its controller identity when the worker disconnects. Uncertain deliveries require reconciliation. The controller never automatically retries them or switches machines. See the [protocol and security model](REMOTE-ARCHITECTURE.md), [setup guide](WORKER-SETUP.md) and [test and release report](PHASE-6-REPORT.md). Windows loopback qualified multiple processes. Verification on separate hosts and Linux is outstanding.

## Network Laboratory

The Phase 7 Network Laboratory brief sets the current milestone. The desktop and CLI dispatch registered lab tools under the existing project, agent and approval policies. The only new table holds encrypted, bounded diagnostic snapshots keyed by existing run IDs. Knowledge publication is a separate reviewed local operation. No networking capability was added to the remote protocol. See [architecture and verification boundaries](NETWORK-ARCHITECTURE.md).

## Incremental roadmap

| Milestone | Depends on | Modules | Acceptance and regression | Risk |
|---|---|---|---|---|
| 1A Execution contract | Current registry | engine, CLI, desktop, automation | Existing results, permission denials and errors remain compatible. Typed and legacy requests use one dispatcher. | Entry-point behavior drift |
| 1B History migration and correlation | 1A | store, engine | Concurrent upgrade preserves current and legacy records. Nested calls correlate. Privacy settings and payload redaction hold. | Write contention and retry ambiguity |
| 2A Action-scoped policy, implemented | 1B | permissions, engine, store, desktop, CLI, automation | Changes to caller, arguments, target or policy, stale decisions, expired grants and replay are rejected. Race tests allow one dispatch. Legacy upgrades and rollback preserve data. | Trust in the local account and external target changes |
| 2B Run lifecycle, implemented | 2A | lifecycle, jobs, engine, permissions, automation, host, store, desktop, CLI | Persistent transitions, observable progress, bounded admission, cancellation and crash recovery. Interrupted mutations reconcile without silent repeats. | External effects can outlive the local process |
| 3 Project management and isolation, implemented | 2A, 2B | projects, engineering, store, permissions, engine, lifecycle, desktop, CLI | Existing Global data remains usable. Project paths, credentials, schedules, approvals, retries and execution controls resolve within scope. Archive, export and removal preserve source files. | Host-level access, stale selections and external file changes |
| 4 Persistent identity and supervised orchestration, implemented locally | 2B, 3 | agents, agent_runtime, orchestration, assistant, store, lifecycle, engine, permissions, desktop, CLI | Scope grants, exact reviews, version pinning, DAG scheduling, linked evidence, cancellation, interruption and migration tests pass. Live provider qualification remains open. | Untrusted model content and external effects |
| 5 Knowledge and memory, implemented locally | 2A, 2B, 3, 4 | knowledge, documents, memory, retrieval, embeddings, permissions, UI and agent runtime | Scope filters and deletion propagate across keyword and semantic retrieval. Offline retrieval works. | Cross-scope leakage |
| 6 Authenticated workers, Windows loopback verified | 2A, 2B, 3, 4, 5 | machines, trust, transport, remote, worker, permissions, lifecycle, projects, orchestration, CLI, UI | Independent profiles pass enrollment, denial, scoped actions, cancellation, revocation and recovery. Qualify on two hosts and on Linux before deployment. | Replay, stale identity and incomplete evidence |
| 7 Network Laboratory, implemented locally | 2A–6 | lab, netobserve, netprobe, packets, desktop, CLI, knowledge and agents | The workbench preserves scoped history, reviews active requests and keeps worker authority unchanged. | Sensitive observations and platform variability |
| Future durable adapter | 2B and external source review, 6 for distributed work | automation, store | Recovery and retries pass interruption tests and retain workflow compatibility. | Incompatible semantics |
| Future extension SDK and distribution | 2A, 2B | registry, extension manager and isolated host | Existing manifests work. Tampered packages and unapproved permissions are rejected. | Supply-chain and sandbox escape |
