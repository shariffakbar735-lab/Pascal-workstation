# Operations and AI Engineering architecture

## Inspection and reuse inventory

The starting point was the editable workstation containing the Phase 14 defensive review edition. The distribution at the root of dist predates it. The inspection covered the registration imports, runtime call paths and database tables as well as tests and distribution scripts.

| Area | Existing capability and gap | Decision and integration point |
| --- | --- | --- |
| Desktop | WebView2 and the browser use the authenticated local desktop bridge and project epochs. The seven navigation groups have Simple and Advanced projections. | Extend Home and Development, add AI links and preserve the two existing visual systems. Use the established asynchronous run and approval dialogs. |
| Dispatcher | The CLI registration imports populate one engine registry with local and contributed tools. Lifecycle already owns queues, parent IDs, cancellation, recovery, deadlines, retries and redacted arguments. | Register ops.* and experiment.* there. Collect supplementary metadata after actual handler invocation. Use the existing run tree rather than reconstructing executions by timestamp. |
| Authorization | Permission descriptions, capabilities, single-use signed approvals, project revision and agent claims are enforced before a handler runs. | Add narrow descriptions and capabilities. Direct sessions only except for the authorized ops.report assignment. Save and recovery use modification approval. Model and semantic requests require network policy and review. |
| Projects | Existing registration, selection, filesystem boundaries and credential identities provide user and project separation. | An AI project is an ordinary project with saved experiments. Use the selected account, project ID and machine for new private rows. Keep full-profile backup in Global. |
| Providers | The existing manager supports local, compatible, official and plugin endpoints, model metadata and scoped key lookup. The normal chat path returns text. | Reuse provider selection and request construction. Add explicit experiment parameters, optional event-stream parsing and provider usage projection. No connection or billing fallback. |
| Agents | Existing identities, version history, grants and the supervised coordinator are usable. Built-in count and identity are relied on by older profiles and tests. | Offer an opt-in tools-only Operational Intelligence Agent. Use Agent Manager to save, grant, export and version. Link objective IDs through agent_runs and agent_tasks. |
| Knowledge | Existing loaders, configurable sources, citations, FTS, embedding indexes and memory authorization support retrieval. No experiment history or labeled retrieval checks existed. | Save filters and the selected source revision and embedding index. Use existing retrieval and embedding verification. Revalidate chunk access when opening private results. |
| Automation | Studio saves versions and receipts, compiles DAGs and delegates supervised tasks. External Durable owns its worker and PostgreSQL service. | Join local workflow receipts to objectives. Project Durable health responses and submission nonces. Keep reconciliation, retry and cancellation in the original controls. Avoid claiming process ownership of external services. |
| Plugins | Declarative packages already expose validation, compatibility checks, publisher evidence, explicit grants and late-bound registry tools. | Reuse these checks against the selected installation. Reload reads the live registry and validates enabled contributions without granting permissions. |
| Development | The editor already has tabs, explorer, syntax support, reviewed editing, formatting, debugging, environments, command history, test reports, Git and GitHub issues, PRs, CI and approved transfers. | Extend the existing bounded project search and toolchain manager. Add recipes and links from build reports to the operation trace. |
| Network, defensive review and infrastructure | Network Laboratory and Security Laboratory retain scoped reports. Infrastructure Workspace already handles host and integration inspection. Machine Manager owns authenticated workers and grants. | Reuse executions, restricted registry metadata, worker heartbeats and the latest relevant results. Avoid automatic network actions. Report unknown when there is no qualifying evidence. |
| Persistence | SQLite core schema 12 and extension version 1 have a shared transaction. Earlier rollback tests depend on removing the project_id column. | Introduce an additive schema marker in the same transaction. Keep the original project index. Index run reads by account and creation time. Verify the previous profile and rollback with real SQLite. |
| Delivery | The desktop and CLI share a PyInstaller build. Worker bundles have a smaller import graph. | Add no third-party runtime dependency. Keep desktop tools outside the worker source package. Package the guide and Python example in an independent directory. |

## Data paths

A command from the desktop enters the existing job queue. CLI commands enter the same dispatcher. Authorization and lifecycle assign the run, caller, scope, root, parent and signed decision. The handler returns data to the caller. A best-effort observer captures a small set of additional fields for model, Durable and selected target-sensitive commands. The observer cannot grant access or change the handler result.

Operations queries the owning account and current project only. It appends correlated identifiers from existing agent, remote, extension and Studio tables where present. The trace key is the agent objective for related assignments or the lifecycle root for other work. The original run ID remains available. Local Studio flow IDs and Durable submission nonces have different meanings. External systems can continue after a local failure. Inspect their timeline before considering replay.

The log projection excludes request bodies, full errors, command lines, provider URLs, headers, prompts, responses and raw approval previews. Provider and model identifiers appear where captured. Execution status and evaluation status remain distinct. For example, a completed request may fail its expected-output check. Uninstrumented internal calls and services outside PASCAL have no invented spans. Interactive legacy chat is not a fully instrumented dispatcher execution.

## Persistence and migration

Initialization checks the existing core version inside BEGIN IMMEDIATE. For an existing database without op_schema it uses a separate SQLite read connection to back up the pre-change image while the migration holds the writer lock. A new profile needs no pre-change copy. A failed snapshot or migration stops the upgrade. SQLite rolls back DDL and version changes together. The authenticated pre-change file is external to the transaction and survives failure. Original core and extension version numbers are retained.

| Table | Key and content | Bound |
| --- | --- | --- |
| op_schema | Single supported version 1 | One marker |
| op_config | Account, project, machine, revision and settings | Latest 20 revisions |
| op_samples | Scope, timestamp and numeric process, host and queue measurements | 30–1,000 rows per scope |
| op_links | Run ID, scope, time and additional approved metadata | Three times configured evidence window |
| op_incidents | ID, scope, signature, status, last occurrence and structured history | Configured evidence window, 20 related references and 32 recent actions per record |
| ai_versions | Scope, name, version, timestamp and authenticated encrypted definition with dataset | User-created versions persist. Library lists latest 500 entries. |
| ai_trials | Run ID, scope, time and authenticated encrypted evidence | 5–500 trials per scope |

Retention pruning happens on subsequent writes. The pre-existing lifecycle, execution and audit ledgers have their own retention rules. Changing an Operations setting does not erase those ledgers. The diagnostic and dependency views are computed from scoped observations. Snapshot metadata is obtained from authenticated files on preview. File listing timestamps alone are not proof of integrity.

## Security boundaries and failure behavior

- The same profile key service used by agent and development evidence seals trial and definition content. Authenticated associated data binds a row to its scope and version or run ID. The experiment stores a connection fingerprint. A changed endpoint needs a new version. Provider credentials stay in the existing vault.
- The signed control action binds the reviewed arguments and scope. Settings edits check the expected revision. Monitor blocks recovery. Policy rechecks current modification rights and refreshes at most one eligible local observation per inspection. No automatic external retries occur.
- Incident signatures group tool and failure category, adding a private binding where captured. Re-reading a historical failure does not increment its count. A later failure returns a verified record to monitoring. Some operations only have tool-level correlation. A person should compare actual targets and effects before resolution. The confirmed-cause slot remains empty without independent confirmation.
- Snapshots seal the SQLite image and its local ledger key using a separate random AES-GCM key. File identities are generated locally. Restore validates authentication, database integrity and the current preview binding, then creates a safety backup. A full restore never overlays the running database. Schedules are paused in the new folder. Old approvals, references and identities are historical state and should be reviewed before using a recovered profile.
- An OS account with unrestricted local storage access can read local key files. Protect the profile and offline copies with OS permissions and encrypted storage. Do not export a snapshot alongside its key in an unprotected location. The snapshot excludes external vault secrets and does not revoke or rotate them.
- A database outage can prevent the dispatcher itself from starting. The database probe distinguishes unavailable from a failed integrity check, but the desktop cannot always report its own failure. Startup recording is best effort when SQLite can still write.

See [Operating guide](OPERATIONS-AND-AI.md) for user workflows, CLI examples and backup instructions.
