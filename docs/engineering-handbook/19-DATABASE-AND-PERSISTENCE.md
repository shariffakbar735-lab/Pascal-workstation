# 19 Database and Persistence

[Handbook](README.md) · [Previous](18-OPERATIONS-AND-OBSERVABILITY.md) · [Next](20-UI-AND-FRONTEND-ENGINEERING.md)

[SOURCE VERIFIED] Start at store.data_dir, then db. SQLite uses workstation.sqlite3, row objects, foreign key enforcement and a ten-second connection timeout. initialize retries a busy WAL transition and enters BEGIN IMMEDIATE before schema changes. This serializes competing migration writers. The context releases the transaction before lifecycle recovery. Unsupported future versions abort. [pascal/store.py L13](../../pascal/store.py#L13) [pascal/store.py L26](../../pascal/store.py#L26) [pascal/store.py L39](../../pascal/store.py#L39) [pascal/store.py L145](../../pascal/store.py#L145).

### Upgrade ledger

Versions 1–4 introduce core documents/activity, approvals, lifecycle and project scope including scoped document and schedule keys. Versions 5–7 add agent graph state, knowledge and remote workers. Versions 8–12 add network evidence, security assessments, development, infrastructure and Studio. extension_schema and op_schema are independently versioned within the same transaction. For eligible existing databases without op_schema, inspect the migration snapshot path before opening. Compare [pascal/store.py L61](../../pascal/store.py#L61), [pascal/store.py L178](../../pascal/store.py#L178), [pascal/store.py L153](../../pascal/store.py#L153), [pascal/knowledge_schema.py](../../pascal/knowledge_schema.py) and [pascal/remote_schema.py](../../pascal/remote_schema.py).

### Recovery and confidentiality

A failed transaction can roll back SQL changes. It cannot undo file writes or remote activity. No general downgrade runner exists in this path. Stop all users, preserve the entire profile and matching key files privately, verify an isolated copy, use the matching previous application against its compatible backup, and reconcile external effects. Avoid copying only the live main database while WAL is active. SQLite data is not universally encrypted. Protected values, .approval-key, snapshot.key, OS keyring and worker identities have different recovery requirements. Snapshot backup is capped at 256 MiB. [pascal/snapshots.py L59](../../pascal/snapshots.py#L59) [pascal/snapshots.py L82](../../pascal/snapshots.py#L82) [pascal/permissions.py L572](../../pascal/permissions.py#L572) [pascal/providers.py L322](../../pascal/providers.py#L322).

Retention differs by domain. Lifecycle prunes finished trees, telemetry prunes bounded samples, knowledge publication replaces document material and project removal has explicit deletion logic. Treat removal as destructive. [pascal/lifecycle.py L171](../../pascal/lifecycle.py#L171) [pascal/operations.py L149](../../pascal/operations.py#L149) [pascal/knowledge.py L491](../../pascal/knowledge.py#L491) [pascal/projects.py L472](../../pascal/projects.py#L472).

### Maintenance exercise

[INFERRED] Compare a fresh schema with legacy_schema and the rollback assertion in the migration tests. Follow the project key migration before changing docs or schedules. Verify both user_version and the two auxiliary versions in a disposable copy.

**Tests to read**  [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/legacy_schema.py](../../tests/legacy_schema.py), [tests/operations_upgrade.py](../../tests/operations_upgrade.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


[C Database Schema](appendices/C-DATABASE-SCHEMA.md) includes all observed DDL, index definitions and physical relationships. See [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) for snapshot recovery.


## Physical references

Child columns point to referenced tables. Scope identifiers without declared foreign keys are absent from this graph. [Diagram source](diagrams/database-relationships.mmd)

```mermaid
flowchart LR
    agent_versions -->|agent_id| agents
    agent_grants -->|agent_id| agents
    agent_tasks -->|agent_id| agent_versions
    agent_tasks -->|version| agent_versions
    agent_tasks -->|parent| agent_tasks
    agent_tasks -->|objective| objectives
    agent_edges -->|prerequisite| agent_tasks
    agent_edges -->|task| agent_tasks
    delegations -->|agent_id| agent_versions
    delegations -->|version| agent_versions
    delegations -->|task| agent_tasks
    agent_runs -->|task| delegations
    agent_runs -->|attempt| delegations
    agent_runs -->|run_id| runs
    agent_events -->|task| agent_tasks
    agent_events -->|objective| objectives
    agent_events -->|agent_id| agents
    kb_access -->|collection| kb_collections
    kb_sources -->|collection| kb_collections
    kb_source_versions -->|source| kb_sources
    kb_documents -->|source| kb_sources
    kb_sync -->|source| kb_sources
    kb_errors -->|run| kb_sync
    kb_memory_versions -->|memory| kb_memory
    kb_chunks -->|memory| kb_memory
    kb_chunks -->|document| kb_documents
    kb_vectors -->|chunk| kb_chunks
    kb_vectors -->|profile| kb_profiles
    rm_machines -->|group_id| rm_groups
    rm_grants -->|machine| rm_machines
    rm_dispatch -->|machine| rm_machines
    security_findings -->|assessment| security_assessments
    security_changes -->|finding| security_findings
```

---

[Handbook](README.md) · [Previous](18-OPERATIONS-AND-OBSERVABILITY.md) · [Next](20-UI-AND-FRONTEND-ENGINEERING.md)
