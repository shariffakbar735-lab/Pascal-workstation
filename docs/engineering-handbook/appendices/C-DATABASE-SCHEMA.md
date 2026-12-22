# C Database Schema

[Handbook](../README.md) · [Previous](../appendices/B-ALL-IMPORTANT-COMMANDS.md) · [Next](../appendices/D-ENVIRONMENT-CONFIGURATION.md)

[SOURCE VERIFIED] Generated from sqlite_master and foreign_key_list after store.initialize on a fresh disposable workstation. SQL below is descriptive. Do not paste the DDL into an existing profile. Automatic indexes from PRIMARY KEY or UNIQUE are implicit. sqlite_sequence and FTS5 auxiliary tables are SQLite-owned. Other relationships may be enforced by code. Direct references are lexical and exclude generated SQL.


| Child | Column | Parent | Column | Update | Delete |
|---|---|---|---|---|---|
| agent_versions | agent_id | agents | id | NO ACTION | NO ACTION |
| agent_grants | agent_id | agents | id | NO ACTION | NO ACTION |
| agent_tasks | agent_id | agent_versions | agent_id | NO ACTION | NO ACTION |
| agent_tasks | version | agent_versions | version | NO ACTION | NO ACTION |
| agent_tasks | parent | agent_tasks | id | NO ACTION | NO ACTION |
| agent_tasks | objective | objectives | id | NO ACTION | NO ACTION |
| agent_edges | prerequisite | agent_tasks | id | NO ACTION | NO ACTION |
| agent_edges | task | agent_tasks | id | NO ACTION | NO ACTION |
| delegations | agent_id | agent_versions | agent_id | NO ACTION | NO ACTION |
| delegations | version | agent_versions | version | NO ACTION | NO ACTION |
| delegations | task | agent_tasks | id | NO ACTION | NO ACTION |
| agent_runs | task | delegations | task | NO ACTION | NO ACTION |
| agent_runs | attempt | delegations | attempt | NO ACTION | NO ACTION |
| agent_runs | run_id | runs | run_id | NO ACTION | NO ACTION |
| agent_events | task | agent_tasks | id | NO ACTION | NO ACTION |
| agent_events | objective | objectives | id | NO ACTION | NO ACTION |
| agent_events | agent_id | agents | id | NO ACTION | NO ACTION |
| kb_access | collection | kb_collections | id | NO ACTION | CASCADE |
| kb_sources | collection | kb_collections | id | NO ACTION | CASCADE |
| kb_source_versions | source | kb_sources | id | NO ACTION | CASCADE |
| kb_documents | source | kb_sources | id | NO ACTION | CASCADE |
| kb_sync | source | kb_sources | id | NO ACTION | CASCADE |
| kb_errors | run | kb_sync | run | NO ACTION | CASCADE |
| kb_memory_versions | memory | kb_memory | id | NO ACTION | CASCADE |
| kb_chunks | memory | kb_memory | id | NO ACTION | CASCADE |
| kb_chunks | document | kb_documents | id | NO ACTION | CASCADE |
| kb_vectors | chunk | kb_chunks | id | NO ACTION | CASCADE |
| kb_vectors | profile | kb_profiles | id | NO ACTION | CASCADE |
| rm_machines | group_id | rm_groups | id | NO ACTION | NO ACTION |
| rm_grants | machine | rm_machines | id | NO ACTION | NO ACTION |
| rm_dispatch | machine | rm_machines | id | NO ACTION | NO ACTION |
| security_findings | assessment | security_assessments | run | NO ACTION | CASCADE |
| security_changes | finding | security_findings | id | NO ACTION | CASCADE |


## activity

Source name references — [pascal/cli.py L56](../../../pascal/cli.py#L56), [pascal/desktop.py L318](../../../pascal/desktop.py#L318), [pascal/development.py L579](../../../pascal/development.py#L579), [pascal/operations.py L542](../../../pascal/operations.py#L542), [pascal/projects.py L151](../../../pascal/projects.py#L151), [pascal/security_checks.py L292](../../../pascal/security_checks.py#L292), [pascal/store.py L262](../../../pascal/store.py#L262)

```sql
CREATE TABLE activity(id INTEGER PRIMARY KEY, time REAL, tool TEXT, source TEXT, ok INTEGER, ms INTEGER, detail TEXT, run_id TEXT, parent_run_id TEXT, error_code TEXT, approval_id TEXT, project_id TEXT NOT NULL DEFAULT '');
CREATE INDEX activity_scope ON activity(project_id);
```


## authorization_state

Source name references — [pascal/permissions.py L529](../../../pascal/permissions.py#L529), [pascal/store.py L328](../../../pascal/store.py#L328)

```sql
CREATE TABLE authorization_state(
        singleton INTEGER PRIMARY KEY CHECK(singleton=1),
        revision INTEGER NOT NULL CHECK(revision > 0));
```


## approvals

Source name references — [pascal/cli.py L90](../../../pascal/cli.py#L90), [pascal/desktop.py L258](../../../pascal/desktop.py#L258), [pascal/embeddings.py L206](../../../pascal/embeddings.py#L206), [pascal/lifecycle.py L249](../../../pascal/lifecycle.py#L249), [pascal/operations.py L331](../../../pascal/operations.py#L331), [pascal/orchestration.py L66](../../../pascal/orchestration.py#L66), [pascal/permissions.py L1](../../../pascal/permissions.py#L1), [pascal/projects.py L466](../../../pascal/projects.py#L466), [pascal/store.py L262](../../../pascal/store.py#L262)

```sql
CREATE TABLE approvals(
        approval_id TEXT PRIMARY KEY NOT NULL,
        run_id TEXT UNIQUE NOT NULL,
        parent_run_id TEXT,
        execution_run_id TEXT UNIQUE,
        tool_id TEXT NOT NULL, tool_version TEXT NOT NULL,
        caller_id TEXT NOT NULL, caller_type TEXT NOT NULL,
        fingerprint TEXT NOT NULL, target TEXT NOT NULL, capabilities TEXT NOT NULL,
        policy_version TEXT NOT NULL,
        created_at REAL NOT NULL, expires_at REAL NOT NULL CHECK(expires_at > created_at),
        status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected','cancelled','expired','consumed')),
        decided_by TEXT, decided_at REAL, approved_by TEXT, consumed_at REAL,
        outcome TEXT, finished_at REAL, preview TEXT, signature TEXT NOT NULL
    , project_id TEXT NOT NULL DEFAULT '');
CREATE INDEX approvals_status_time ON approvals(status, created_at DESC);
CREATE INDEX approvals_scope ON approvals(project_id);
```


## approval_receipts

Source name references — [pascal/permissions.py L694](../../../pascal/permissions.py#L694), [pascal/store.py L351](../../../pascal/store.py#L351)

```sql
CREATE TABLE approval_receipts(
        approval_id TEXT PRIMARY KEY NOT NULL, run_id TEXT UNIQUE NOT NULL,
        consumed_at REAL NOT NULL);
```


## runs

Source name references — [pascal/agents.py L450](../../../pascal/agents.py#L450), [pascal/cli.py L48](../../../pascal/cli.py#L48), [pascal/desktop.py L236](../../../pascal/desktop.py#L236), [pascal/development.py L278](../../../pascal/development.py#L278), [pascal/dev_services.py L20](../../../pascal/dev_services.py#L20), [pascal/durable.py L205](../../../pascal/durable.py#L205), [pascal/extensions.py L331](../../../pascal/extensions.py#L331), [pascal/infrastructure.py L83](../../../pascal/infrastructure.py#L83), [pascal/jobs.py L111](../../../pascal/jobs.py#L111), [pascal/knowledge.py L660](../../../pascal/knowledge.py#L660), [pascal/lifecycle.py L115](../../../pascal/lifecycle.py#L115), [pascal/machines.py L250](../../../pascal/machines.py#L250), [pascal/operations.py L183](../../../pascal/operations.py#L183), [pascal/orchestration.py L65](../../../pascal/orchestration.py#L65), [pascal/permissions.py L573](../../../pascal/permissions.py#L573), [pascal/presentation.py L150](../../../pascal/presentation.py#L150), [pascal/projects.py L485](../../../pascal/projects.py#L485), [pascal/remote.py L1](../../../pascal/remote.py#L1), [pascal/snapshots.py L152](../../../pascal/snapshots.py#L152), [pascal/store.py L170](../../../pascal/store.py#L170)

```sql
CREATE TABLE runs(
        run_id TEXT PRIMARY KEY NOT NULL, parent_run_id TEXT, root_id TEXT NOT NULL,
        step INTEGER, depends_on TEXT, account TEXT NOT NULL, caller_id TEXT NOT NULL,
        caller_type TEXT NOT NULL, tool_id TEXT NOT NULL, tool_version TEXT NOT NULL,
        arguments TEXT NOT NULL, created REAL NOT NULL, started REAL, finished REAL,
        state TEXT NOT NULL, progress INTEGER, total INTEGER, unit TEXT,
        error TEXT, result TEXT, approval_id TEXT, execution_id TEXT,
        attempt INTEGER NOT NULL, retry_of TEXT UNIQUE, retry_digest TEXT,
        retry_limit INTEGER NOT NULL, timeout REAL NOT NULL, effect TEXT,
        reason TEXT, recovery TEXT, resolved_by TEXT, cpu_ms REAL,
        owner_pid INTEGER NOT NULL, owner_birth REAL NOT NULL, owner_session TEXT,
        seq INTEGER NOT NULL DEFAULT 0, project_id TEXT NOT NULL DEFAULT '');
CREATE INDEX run_queue ON runs(state,created);
CREATE INDEX run_tree ON runs(root_id,created);
CREATE INDEX run_children ON runs(parent_run_id);
CREATE INDEX run_effect ON runs(effect) WHERE effect IS NOT NULL;
CREATE INDEX runs_scope ON runs(project_id);
CREATE INDEX run_observation ON runs(account,created);
```


## run_events

Source name references — [pascal/desktop.py L242](../../../pascal/desktop.py#L242), [pascal/lifecycle.py L124](../../../pascal/lifecycle.py#L124), [pascal/store.py L299](../../../pascal/store.py#L299)

```sql
CREATE TABLE run_events(
        cursor INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT NOT NULL,
        seq INTEGER NOT NULL, time REAL NOT NULL, kind TEXT NOT NULL,
        state TEXT NOT NULL, progress INTEGER, total INTEGER, unit TEXT, detail TEXT,
        UNIQUE(run_id,seq));
```


## sqlite_sequence

SQLite internal structure. Do not modify by hand.

```sql
CREATE TABLE sqlite_sequence(name,seq);
```


## run_keys

Source name references — [pascal/lifecycle.py L242](../../../pascal/lifecycle.py#L242), [pascal/store.py L304](../../../pascal/store.py#L304)

```sql
CREATE TABLE run_keys(
        digest TEXT PRIMARY KEY NOT NULL, run_id TEXT NOT NULL);
```


## projects

Source name references — [pascal/agents.py L13](../../../pascal/agents.py#L13), [pascal/agent_runtime.py L15](../../../pascal/agent_runtime.py#L15), [pascal/assistant.py L8](../../../pascal/assistant.py#L8), [pascal/automation.py L6](../../../pascal/automation.py#L6), [pascal/cli.py L8](../../../pascal/cli.py#L8), [pascal/desktop.py L23](../../../pascal/desktop.py#L23), [pascal/development.py L8](../../../pascal/development.py#L8), [pascal/dev_files.py L17](../../../pascal/dev_files.py#L17), [pascal/dev_process.py L14](../../../pascal/dev_process.py#L14), [pascal/dev_services.py L12](../../../pascal/dev_services.py#L12), [pascal/dev_state.py L10](../../../pascal/dev_state.py#L10), [pascal/documents.py L25](../../../pascal/documents.py#L25), [pascal/embeddings.py L16](../../../pascal/embeddings.py#L16), [pascal/engineering.py L8](../../../pascal/engineering.py#L8), [pascal/extensions.py L13](../../../pascal/extensions.py#L13), [pascal/host.py L19](../../../pascal/host.py#L19), [pascal/infra_docker.py L38](../../../pascal/infra_docker.py#L38), [pascal/knowledge.py L11](../../../pascal/knowledge.py#L11), [pascal/lifecycle.py L406](../../../pascal/lifecycle.py#L406), [pascal/machines.py L9](../../../pascal/machines.py#L9), [pascal/market.py L11](../../../pascal/market.py#L11), [pascal/memory.py L103](../../../pascal/memory.py#L103), [pascal/orchestration.py L15](../../../pascal/orchestration.py#L15), [pascal/permissions.py L211](../../../pascal/permissions.py#L211), [pascal/presentation.py L14](../../../pascal/presentation.py#L14), [pascal/projects.py L97](../../../pascal/projects.py#L97), [pascal/providers.py L14](../../../pascal/providers.py#L14), [pascal/remote.py L16](../../../pascal/remote.py#L16), [pascal/security_dependencies.py L11](../../../pascal/security_dependencies.py#L11), [pascal/security_files.py L12](../../../pascal/security_files.py#L12), [pascal/snapshots.py L146](../../../pascal/snapshots.py#L146), [pascal/store.py L252](../../../pascal/store.py#L252), [pascal/studio.py L16](../../../pascal/studio.py#L16), [pascal/toolkit.py L21](../../../pascal/toolkit.py#L21), [pascal/transport.py L71](../../../pascal/transport.py#L71), [pascal/trust.py L90](../../../pascal/trust.py#L90), [pascal/worker.py L26](../../../pascal/worker.py#L26)

```sql
CREATE TABLE projects(
        id TEXT PRIMARY KEY NOT NULL, owner TEXT NOT NULL, name TEXT NOT NULL,
        root TEXT NOT NULL, device TEXT NOT NULL, inode TEXT NOT NULL,
        profile TEXT NOT NULL, revision INTEGER NOT NULL, archived INTEGER NOT NULL,
        created REAL NOT NULL, updated REAL NOT NULL, opened REAL);
CREATE INDEX projects_recent ON projects(owner,archived,opened DESC);
```


## project_activity

Source name references — [pascal/projects.py L133](../../../pascal/projects.py#L133), [pascal/store.py L258](../../../pascal/store.py#L258)

```sql
CREATE TABLE project_activity(
        id INTEGER PRIMARY KEY, project_id TEXT NOT NULL, time REAL NOT NULL,
        actor TEXT NOT NULL, event TEXT NOT NULL);
CREATE INDEX project_events ON project_activity(project_id,id);
```


## docs

Source name references — [pascal/ai_lab.py L531](../../../pascal/ai_lab.py#L531), [pascal/cli.py L166](../../../pascal/cli.py#L166), [pascal/desktop.py L84](../../../pascal/desktop.py#L84), [pascal/embeddings.py L47](../../../pascal/embeddings.py#L47), [pascal/host.py L30](../../../pascal/host.py#L30), [pascal/infra_docker.py L146](../../../pascal/infra_docker.py#L146), [pascal/infra_kube.py L59](../../../pascal/infra_kube.py#L59), [pascal/infra_local.py L81](../../../pascal/infra_local.py#L81), [pascal/knowledge.py L210](../../../pascal/knowledge.py#L210), [pascal/presentation.py L77](../../../pascal/presentation.py#L77), [pascal/projects.py L520](../../../pascal/projects.py#L520), [pascal/providers.py L21](../../../pascal/providers.py#L21), [pascal/snapshots.py L145](../../../pascal/snapshots.py#L145), [pascal/store.py L265](../../../pascal/store.py#L265)

```sql
CREATE TABLE docs(kind TEXT,name TEXT,value TEXT NOT NULL,
        project_id TEXT NOT NULL DEFAULT '',PRIMARY KEY(project_id,kind,name));
```


## schedules

Source name references — [pascal/automation.py L189](../../../pascal/automation.py#L189), [pascal/cli.py L324](../../../pascal/cli.py#L324), [pascal/desktop.py L85](../../../pascal/desktop.py#L85), [pascal/presentation.py L172](../../../pascal/presentation.py#L172), [pascal/projects.py L519](../../../pascal/projects.py#L519), [pascal/snapshots.py L178](../../../pascal/snapshots.py#L178), [pascal/store.py L272](../../../pascal/store.py#L272)

```sql
CREATE TABLE schedules(name TEXT, recipe TEXT, seconds INTEGER, due REAL,
        enabled INTEGER, input TEXT DEFAULT '',project_id TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(project_id,name));
```


## agents

Source name references — [pascal/agents.py L269](../../../pascal/agents.py#L269), [pascal/agent_runtime.py L15](../../../pascal/agent_runtime.py#L15), [pascal/ai_lab.py L13](../../../pascal/ai_lab.py#L13), [pascal/assistant.py L57](../../../pascal/assistant.py#L57), [pascal/cli.py L66](../../../pascal/cli.py#L66), [pascal/desktop.py L13](../../../pascal/desktop.py#L13), [pascal/dev_state.py L10](../../../pascal/dev_state.py#L10), [pascal/durable.py L10](../../../pascal/durable.py#L10), [pascal/extensions.py L13](../../../pascal/extensions.py#L13), [pascal/infra_state.py L7](../../../pascal/infra_state.py#L7), [pascal/knowledge.py L11](../../../pascal/knowledge.py#L11), [pascal/lab.py L10](../../../pascal/lab.py#L10), [pascal/machines.py L9](../../../pascal/machines.py#L9), [pascal/memory.py L6](../../../pascal/memory.py#L6), [pascal/operations.py L554](../../../pascal/operations.py#L554), [pascal/orchestration.py L15](../../../pascal/orchestration.py#L15), [pascal/permissions.py L228](../../../pascal/permissions.py#L228), [pascal/projects.py L51](../../../pascal/projects.py#L51), [pascal/remote.py L10](../../../pascal/remote.py#L10), [pascal/security.py L9](../../../pascal/security.py#L9), [pascal/snapshots.py L147](../../../pascal/snapshots.py#L147), [pascal/store.py L204](../../../pascal/store.py#L204), [pascal/studio.py L9](../../../pascal/studio.py#L9), [pascal/worker.py L21](../../../pascal/worker.py#L21)

```sql
CREATE TABLE agents(
      id TEXT PRIMARY KEY, owner TEXT NOT NULL, home TEXT NOT NULL, builtin TEXT NOT NULL,
      version INTEGER NOT NULL, retired INTEGER NOT NULL DEFAULT 0, created REAL NOT NULL, updated REAL NOT NULL);
CREATE UNIQUE INDEX builtin_owner ON agents(owner,builtin) WHERE builtin!='';
```


## agent_versions

Source name references — [pascal/agents.py L293](../../../pascal/agents.py#L293), [pascal/orchestration.py L99](../../../pascal/orchestration.py#L99), [pascal/store.py L208](../../../pascal/store.py#L208), [pascal/studio.py L129](../../../pascal/studio.py#L129)

```sql
CREATE TABLE agent_versions(
      agent_id TEXT REFERENCES agents(id), version INTEGER, config TEXT NOT NULL, created REAL NOT NULL,
      PRIMARY KEY(agent_id,version));
```


## agent_grants

Source name references — [pascal/agents.py L323](../../../pascal/agents.py#L323), [pascal/projects.py L518](../../../pascal/projects.py#L518), [pascal/store.py L211](../../../pascal/store.py#L211)

```sql
CREATE TABLE agent_grants(
      agent_id TEXT REFERENCES agents(id), project_id TEXT, tool TEXT, PRIMARY KEY(agent_id,project_id,tool));
```


## objectives

Source name references — [pascal/agent_runtime.py L39](../../../pascal/agent_runtime.py#L39), [pascal/cli.py L68](../../../pascal/cli.py#L68), [pascal/desktop.py L198](../../../pascal/desktop.py#L198), [pascal/operations.py L560](../../../pascal/operations.py#L560), [pascal/orchestration.py L35](../../../pascal/orchestration.py#L35), [pascal/permissions.py L582](../../../pascal/permissions.py#L582), [pascal/presentation.py L162](../../../pascal/presentation.py#L162), [pascal/projects.py L480](../../../pascal/projects.py#L480), [pascal/store.py L213](../../../pascal/store.py#L213), [pascal/studio.py L581](../../../pascal/studio.py#L581)

```sql
CREATE TABLE objectives(
      id TEXT PRIMARY KEY, owner TEXT NOT NULL, project_id TEXT NOT NULL, title TEXT NOT NULL,
      mode TEXT NOT NULL, state TEXT NOT NULL, session TEXT, pid INTEGER, birth REAL,
      created REAL NOT NULL, finished REAL, result TEXT);
CREATE INDEX objective_scope ON objectives(owner,project_id,created);
```


## agent_tasks

Source name references — [pascal/agents.py L455](../../../pascal/agents.py#L455), [pascal/agent_runtime.py L39](../../../pascal/agent_runtime.py#L39), [pascal/operations.py L332](../../../pascal/operations.py#L332), [pascal/orchestration.py L47](../../../pascal/orchestration.py#L47), [pascal/remote.py L296](../../../pascal/remote.py#L296), [pascal/store.py L218](../../../pascal/store.py#L218), [pascal/studio.py L163](../../../pascal/studio.py#L163)

```sql
CREATE TABLE agent_tasks(
      id TEXT PRIMARY KEY, objective TEXT NOT NULL REFERENCES objectives(id), position INTEGER,
      parent TEXT REFERENCES agent_tasks(id), agent_id TEXT NOT NULL, version INTEGER NOT NULL,
      tool TEXT NOT NULL, payload TEXT NOT NULL, priority INTEGER, state TEXT NOT NULL,
      attempt INTEGER NOT NULL DEFAULT 0, initiated INTEGER NOT NULL DEFAULT 0,
      created REAL NOT NULL, finished REAL, error TEXT, result TEXT,
      FOREIGN KEY(agent_id,version) REFERENCES agent_versions(agent_id,version),
      UNIQUE(objective,position));
```


## agent_edges

Source name references — [pascal/orchestration.py L55](../../../pascal/orchestration.py#L55), [pascal/store.py L226](../../../pascal/store.py#L226)

```sql
CREATE TABLE agent_edges(
      task TEXT REFERENCES agent_tasks(id), prerequisite TEXT REFERENCES agent_tasks(id),
      PRIMARY KEY(task,prerequisite), CHECK(task!=prerequisite));
```


## delegations

Source name references — [pascal/agents.py L454](../../../pascal/agents.py#L454), [pascal/agent_runtime.py L114](../../../pascal/agent_runtime.py#L114), [pascal/orchestration.py L65](../../../pascal/orchestration.py#L65), [pascal/store.py L229](../../../pascal/store.py#L229)

```sql
CREATE TABLE delegations(
      task TEXT REFERENCES agent_tasks(id), attempt INTEGER, agent_id TEXT, version INTEGER,
      state TEXT NOT NULL, started REAL, finished REAL, result TEXT, error TEXT,
      PRIMARY KEY(task,attempt), FOREIGN KEY(agent_id,version) REFERENCES agent_versions(agent_id,version));
CREATE INDEX delegated_agent ON delegations(agent_id,started);
```


## agent_runs

Source name references — [pascal/agents.py L454](../../../pascal/agents.py#L454), [pascal/agent_runtime.py L104](../../../pascal/agent_runtime.py#L104), [pascal/lifecycle.py L176](../../../pascal/lifecycle.py#L176), [pascal/operations.py L332](../../../pascal/operations.py#L332), [pascal/orchestration.py L65](../../../pascal/orchestration.py#L65), [pascal/store.py L234](../../../pascal/store.py#L234)

```sql
CREATE TABLE agent_runs(
      run_id TEXT PRIMARY KEY REFERENCES runs(run_id), task TEXT, attempt INTEGER,
      FOREIGN KEY(task,attempt) REFERENCES delegations(task,attempt));
CREATE INDEX delegated_runs ON agent_runs(task,attempt);
```


## agent_events

Source name references — [pascal/agents.py L131](../../../pascal/agents.py#L131), [pascal/orchestration.py L159](../../../pascal/orchestration.py#L159), [pascal/store.py L238](../../../pascal/store.py#L238)

```sql
CREATE TABLE agent_events(
      seq INTEGER PRIMARY KEY, time REAL NOT NULL, owner TEXT NOT NULL, project_id TEXT NOT NULL,
      agent_id TEXT REFERENCES agents(id), objective TEXT REFERENCES objectives(id),
      task TEXT REFERENCES agent_tasks(id), kind TEXT NOT NULL, detail TEXT NOT NULL);
CREATE INDEX objective_events ON agent_events(objective,seq);
CREATE INDEX identity_events ON agent_events(agent_id,seq);
```


## kb_collections

Source name references — [pascal/knowledge.py L28](../../../pascal/knowledge.py#L28), [pascal/knowledge_schema.py L6](../../../pascal/knowledge_schema.py#L6), [pascal/permissions.py L233](../../../pascal/permissions.py#L233), [pascal/projects.py L408](../../../pascal/projects.py#L408), [pascal/retrieval.py L51](../../../pascal/retrieval.py#L51)

```sql
CREATE TABLE kb_collections(
      id TEXT PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,kind TEXT NOT NULL,name TEXT NOT NULL,
      description TEXT NOT NULL,priority INTEGER NOT NULL,revision INTEGER NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,
      UNIQUE(owner,pid,name));
```


## kb_access

Source name references — [pascal/knowledge.py L78](../../../pascal/knowledge.py#L78), [pascal/knowledge_schema.py L10](../../../pascal/knowledge_schema.py#L10), [pascal/permissions.py L234](../../../pascal/permissions.py#L234), [pascal/projects.py L514](../../../pascal/projects.py#L514)

```sql
CREATE TABLE kb_access(
      collection TEXT REFERENCES kb_collections(id) ON DELETE CASCADE,kind TEXT,subject TEXT,
      PRIMARY KEY(collection,kind,subject));
```


## kb_sources

Source name references — [pascal/knowledge.py L38](../../../pascal/knowledge.py#L38), [pascal/knowledge_schema.py L13](../../../pascal/knowledge_schema.py#L13), [pascal/lab.py L444](../../../pascal/lab.py#L444), [pascal/projects.py L408](../../../pascal/projects.py#L408), [pascal/retrieval.py L41](../../../pascal/retrieval.py#L41), [pascal/snapshots.py L148](../../../pascal/snapshots.py#L148)

```sql
CREATE TABLE kb_sources(
      id TEXT PRIMARY KEY,collection TEXT NOT NULL REFERENCES kb_collections(id) ON DELETE CASCADE,
      kind TEXT NOT NULL,name TEXT NOT NULL,location TEXT NOT NULL,options TEXT NOT NULL,
      version INTEGER NOT NULL DEFAULT 0, revision INTEGER NOT NULL DEFAULT 1, status TEXT NOT NULL,
      error TEXT,created REAL NOT NULL,indexed REAL,synced REAL,interval INTEGER NOT NULL, due REAL,paused INTEGER NOT NULL DEFAULT 0,
      run TEXT, UNIQUE(collection,location));
CREATE INDEX kb_due ON kb_sources(paused,due);
```


## kb_source_versions

Source name references — [pascal/knowledge.py L533](../../../pascal/knowledge.py#L533), [pascal/knowledge_schema.py L20](../../../pascal/knowledge_schema.py#L20), [pascal/lab.py L458](../../../pascal/lab.py#L458)

```sql
CREATE TABLE kb_source_versions(
      source TEXT REFERENCES kb_sources(id) ON DELETE CASCADE,version INTEGER,stamp REAL,
      manifest TEXT,options TEXT,PRIMARY KEY(source,version));
```


## kb_documents

Source name references — [pascal/knowledge.py L222](../../../pascal/knowledge.py#L222), [pascal/knowledge_schema.py L23](../../../pascal/knowledge_schema.py#L23), [pascal/lab.py L462](../../../pascal/lab.py#L462), [pascal/retrieval.py L50](../../../pascal/retrieval.py#L50)

```sql
CREATE TABLE kb_documents(
      id TEXT PRIMARY KEY,source TEXT NOT NULL REFERENCES kb_sources(id) ON DELETE CASCADE,
      path TEXT NOT NULL,mime TEXT NOT NULL,digest TEXT NOT NULL,modified INTEGER,size INTEGER,version INTEGER NOT NULL,
      UNIQUE(source,path));
```


## kb_sync

Source name references — [pascal/knowledge.py L313](../../../pascal/knowledge.py#L313), [pascal/knowledge_schema.py L27](../../../pascal/knowledge_schema.py#L27)

```sql
CREATE TABLE kb_sync(
      run TEXT PRIMARY KEY,source TEXT NOT NULL REFERENCES kb_sources(id) ON DELETE CASCADE,
      started REAL NOT NULL,finished REAL,status TEXT NOT NULL,changed INTEGER,retained INTEGER,removed INTEGER);
CREATE INDEX kb_jobs ON kb_sync(source,started);
```


## kb_errors

Source name references — [pascal/knowledge.py L320](../../../pascal/knowledge.py#L320), [pascal/knowledge_schema.py L31](../../../pascal/knowledge_schema.py#L31)

```sql
CREATE TABLE kb_errors(
      id INTEGER PRIMARY KEY,run TEXT REFERENCES kb_sync(run) ON DELETE CASCADE,path TEXT,reason TEXT,status TEXT);
```


## kb_memory

Source name references — [pascal/knowledge_schema.py L33](../../../pascal/knowledge_schema.py#L33), [pascal/memory.py L14](../../../pascal/memory.py#L14), [pascal/permissions.py L248](../../../pascal/permissions.py#L248), [pascal/projects.py L516](../../../pascal/projects.py#L516), [pascal/retrieval.py L31](../../../pascal/retrieval.py#L31), [pascal/snapshots.py L149](../../../pascal/snapshots.py#L149)

```sql
CREATE TABLE kb_memory(
      id TEXT PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,scope TEXT NOT NULL,agent TEXT NOT NULL,category TEXT NOT NULL,
      subject TEXT NOT NULL,content TEXT NOT NULL,digest TEXT NOT NULL,provenance TEXT NOT NULL,reason TEXT NOT NULL,
      reliability TEXT NOT NULL,importance INTEGER NOT NULL,created REAL NOT NULL,updated REAL NOT NULL,
      expires REAL,status TEXT NOT NULL,version INTEGER NOT NULL,access TEXT NOT NULL,
      UNIQUE(owner,pid,agent,digest));
CREATE INDEX kb_mem_scope ON kb_memory(owner,pid,agent,status);
```


## kb_memory_versions

Source name references — [pascal/knowledge_schema.py L40](../../../pascal/knowledge_schema.py#L40), [pascal/memory.py L43](../../../pascal/memory.py#L43)

```sql
CREATE TABLE kb_memory_versions(
      memory TEXT REFERENCES kb_memory(id) ON DELETE CASCADE,version INTEGER,snapshot TEXT NOT NULL,stamp REAL,
      PRIMARY KEY(memory,version));
```


## kb_chunks

Source name references — [pascal/embeddings.py L224](../../../pascal/embeddings.py#L224), [pascal/knowledge.py L226](../../../pascal/knowledge.py#L226), [pascal/knowledge_schema.py L43](../../../pascal/knowledge_schema.py#L43), [pascal/lab.py L466](../../../pascal/lab.py#L466), [pascal/memory.py L46](../../../pascal/memory.py#L46), [pascal/retrieval.py L50](../../../pascal/retrieval.py#L50)

```sql
CREATE TABLE kb_chunks(
      number INTEGER PRIMARY KEY,id TEXT NOT NULL UNIQUE,document TEXT REFERENCES kb_documents(id) ON DELETE CASCADE,
      memory TEXT REFERENCES kb_memory(id) ON DELETE CASCADE,section TEXT,page INTEGER,offset INTEGER,content TEXT NOT NULL,
      created REAL NOT NULL,CHECK((document IS NULL)!=(memory IS NULL)));
CREATE INDEX kb_doc_chunks ON kb_chunks(document);
CREATE INDEX kb_memory_chunks ON kb_chunks(memory);
CREATE TRIGGER kb_insert AFTER INSERT ON kb_chunks BEGIN
      INSERT INTO kb_fts(rowid,content,section) VALUES(new.rowid,new.content,new.section); END;
CREATE TRIGGER kb_delete AFTER DELETE ON kb_chunks BEGIN
      DELETE FROM kb_fts WHERE rowid=old.rowid; END;
```


## kb_fts

Source name references — [pascal/knowledge.py L326](../../../pascal/knowledge.py#L326), [pascal/knowledge_schema.py L49](../../../pascal/knowledge_schema.py#L49), [pascal/retrieval.py L112](../../../pascal/retrieval.py#L112)

```sql
CREATE VIRTUAL TABLE kb_fts USING fts5(content,section,tokenize='unicode61 remove_diacritics 2');
```


## kb_fts_data

SQLite internal structure. Do not modify by hand.

```sql
CREATE TABLE 'kb_fts_data'(id INTEGER PRIMARY KEY, block BLOB);
```


## kb_fts_idx

SQLite internal structure. Do not modify by hand.

```sql
CREATE TABLE 'kb_fts_idx'(segid, term, pgno, PRIMARY KEY(segid, term)) WITHOUT ROWID;
```


## kb_fts_content

SQLite internal structure. Do not modify by hand.

```sql
CREATE TABLE 'kb_fts_content'(id INTEGER PRIMARY KEY, c0, c1);
```


## kb_fts_docsize

SQLite internal structure. Do not modify by hand.

```sql
CREATE TABLE 'kb_fts_docsize'(id INTEGER PRIMARY KEY, sz BLOB);
```


## kb_fts_config

SQLite internal structure. Do not modify by hand.

```sql
CREATE TABLE 'kb_fts_config'(k PRIMARY KEY, v) WITHOUT ROWID;
```


## kb_profiles

Source name references — [pascal/embeddings.py L26](../../../pascal/embeddings.py#L26), [pascal/knowledge_schema.py L50](../../../pascal/knowledge_schema.py#L50), [pascal/projects.py L516](../../../pascal/projects.py#L516)

```sql
CREATE TABLE kb_profiles(
      id TEXT PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,kind TEXT NOT NULL,endpoint TEXT NOT NULL,model TEXT NOT NULL,
      version TEXT NOT NULL,credential TEXT NOT NULL,dimension INTEGER,selected INTEGER NOT NULL,active INTEGER NOT NULL);
CREATE INDEX kb_profile_scope ON kb_profiles(owner,pid);
```


## kb_vectors

Source name references — [pascal/embeddings.py L26](../../../pascal/embeddings.py#L26), [pascal/knowledge_schema.py L54](../../../pascal/knowledge_schema.py#L54), [pascal/retrieval.py L129](../../../pascal/retrieval.py#L129)

```sql
CREATE TABLE kb_vectors(
      profile TEXT REFERENCES kb_profiles(id) ON DELETE CASCADE,chunk TEXT REFERENCES kb_chunks(id) ON DELETE CASCADE,
      vector BLOB NOT NULL,stamp REAL NOT NULL,PRIMARY KEY(profile,chunk));
```


## kb_history

Source name references — [pascal/knowledge.py L236](../../../pascal/knowledge.py#L236), [pascal/knowledge_schema.py L57](../../../pascal/knowledge_schema.py#L57), [pascal/projects.py L516](../../../pascal/projects.py#L516), [pascal/retrieval.py L230](../../../pascal/retrieval.py#L230)

```sql
CREATE TABLE kb_history(
      id INTEGER PRIMARY KEY,owner TEXT NOT NULL,pid TEXT NOT NULL,agent TEXT,task TEXT,run TEXT,
      stamp REAL NOT NULL,mode TEXT NOT NULL,refs TEXT NOT NULL);
CREATE INDEX kb_audit_scope ON kb_history(owner,pid,stamp)
    ;
```


## rm_controller

Source name references — [pascal/machines.py L48](../../../pascal/machines.py#L48), [pascal/remote_schema.py L6](../../../pascal/remote_schema.py#L6), [pascal/trust.py L226](../../../pascal/trust.py#L226), [pascal/worker.py L610](../../../pascal/worker.py#L610)

```sql
CREATE TABLE rm_controller(owner TEXT PRIMARY KEY,identity TEXT UNIQUE,host TEXT,port INTEGER,ca TEXT,leaf TEXT,expires REAL,server_key TEXT);
```


## rm_groups

Source name references — [pascal/machines.py L186](../../../pascal/machines.py#L186), [pascal/remote_schema.py L7](../../../pascal/remote_schema.py#L7)

```sql
CREATE TABLE rm_groups(id TEXT PRIMARY KEY,owner TEXT,name TEXT,ceiling TEXT,revision INTEGER,UNIQUE(owner,name));
```


## rm_machines

Source name references — [pascal/infra_access.py L39](../../../pascal/infra_access.py#L39), [pascal/machines.py L40](../../../pascal/machines.py#L40), [pascal/operations.py L627](../../../pascal/operations.py#L627), [pascal/remote.py L246](../../../pascal/remote.py#L246), [pascal/remote_schema.py L8](../../../pascal/remote_schema.py#L8), [pascal/transport.py L143](../../../pascal/transport.py#L143)

```sql
CREATE TABLE rm_machines(id TEXT PRIMARY KEY,owner TEXT,install TEXT,name TEXT,label TEXT,role TEXT,group_id TEXT REFERENCES rm_groups(id),
        cert TEXT UNIQUE,public TEXT UNIQUE,expires REAL,enrolled REAL,seen REAL,peer TEXT,mode TEXT,revision INTEGER,seq INTEGER,heartbeat INTEGER,
        caps TEXT,refresh INTEGER DEFAULT 1, UNIQUE(owner,install));
```


## rm_invites

Source name references — [pascal/machines.py L68](../../../pascal/machines.py#L68), [pascal/remote_schema.py L11](../../../pascal/remote_schema.py#L11)

```sql
CREATE TABLE rm_invites(id TEXT PRIMARY KEY,owner TEXT,token TEXT UNIQUE,expires REAL,state TEXT,rotate TEXT,install TEXT,name TEXT,csr TEXT,
        public TEXT,mid TEXT,certificate TEXT,created REAL);
```


## rm_grants

Source name references — [pascal/infra_access.py L40](../../../pascal/infra_access.py#L40), [pascal/machines.py L127](../../../pascal/machines.py#L127), [pascal/operations.py L627](../../../pascal/operations.py#L627), [pascal/projects.py L512](../../../pascal/projects.py#L512), [pascal/remote_schema.py L13](../../../pascal/remote_schema.py#L13)

```sql
CREATE TABLE rm_grants(machine TEXT REFERENCES rm_machines(id),project TEXT,principal TEXT,operation TEXT,
        PRIMARY KEY(machine,project,principal,operation));
```


## rm_revoked

Source name references — [pascal/machines.py L124](../../../pascal/machines.py#L124), [pascal/remote_schema.py L15](../../../pascal/remote_schema.py#L15), [pascal/transport.py L139](../../../pascal/transport.py#L139)

```sql
CREATE TABLE rm_revoked(cert TEXT PRIMARY KEY,machine TEXT,stamp REAL,reason TEXT);
```


## rm_audit

Source name references — [pascal/machines.py L25](../../../pascal/machines.py#L25), [pascal/remote_schema.py L16](../../../pascal/remote_schema.py#L16)

```sql
CREATE TABLE rm_audit(num INTEGER PRIMARY KEY,owner TEXT,stamp REAL,machine TEXT,project TEXT,kind TEXT,run TEXT);
CREATE INDEX rm_audit_machine ON rm_audit(machine,project,num);
```


## rm_dispatch

Source name references — [pascal/lifecycle.py L176](../../../pascal/lifecycle.py#L176), [pascal/machines.py L129](../../../pascal/machines.py#L129), [pascal/operations.py L333](../../../pascal/operations.py#L333), [pascal/remote.py L185](../../../pascal/remote.py#L185), [pascal/remote_schema.py L18](../../../pascal/remote_schema.py#L18)

```sql
CREATE TABLE rm_dispatch(run TEXT PRIMARY KEY,machine TEXT REFERENCES rm_machines(id),cert TEXT,owner TEXT,project TEXT,principal TEXT,
        task TEXT,operation TEXT,approval TEXT UNIQUE,authority TEXT,request TEXT,deadline REAL,created REAL,phase TEXT,
        issued REAL,worker_run TEXT,cancel INTEGER DEFAULT 0,result TEXT,updated REAL);
CREATE INDEX rm_delivery ON rm_dispatch(machine,phase,created);
```


## rm_worker

Source name references — [pascal/remote_schema.py L22](../../../pascal/remote_schema.py#L22), [pascal/worker.py L37](../../../pascal/worker.py#L37)

```sql
CREATE TABLE rm_worker(k TEXT PRIMARY KEY,v TEXT);
```


## rm_receipts

Source name references — [pascal/lifecycle.py L176](../../../pascal/lifecycle.py#L176), [pascal/remote_schema.py L23](../../../pascal/remote_schema.py#L23), [pascal/worker.py L248](../../../pascal/worker.py#L248)

```sql
CREATE TABLE rm_receipts(run TEXT PRIMARY KEY,machine TEXT,local_run TEXT UNIQUE,phase TEXT,output TEXT,ack INTEGER DEFAULT 0,stamp REAL,approval TEXT UNIQUE);
CREATE INDEX rm_receipt_ack ON rm_receipts(ack,stamp)
    ;
```


## network_reports

Source name references — [pascal/desktop.py L336](../../../pascal/desktop.py#L336), [pascal/lab.py L168](../../../pascal/lab.py#L168), [pascal/projects.py L511](../../../pascal/projects.py#L511), [pascal/store.py L84](../../../pascal/store.py#L84)

```sql
CREATE TABLE network_reports(
                run TEXT PRIMARY KEY,owner TEXT NOT NULL,project TEXT NOT NULL,
                stamp REAL NOT NULL,operation TEXT NOT NULL,sealed TEXT NOT NULL);
CREATE INDEX network_scope ON network_reports(owner,project,stamp);
```


## security_assessments

Source name references — [pascal/desktop.py L332](../../../pascal/desktop.py#L332), [pascal/projects.py L510](../../../pascal/projects.py#L510), [pascal/security.py L190](../../../pascal/security.py#L190), [pascal/store.py L92](../../../pascal/store.py#L92)

```sql
CREATE TABLE security_assessments(
                run TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL,
                machine TEXT NOT NULL,stamp REAL NOT NULL,operation TEXT NOT NULL,sealed TEXT NOT NULL);
CREATE INDEX security_scope ON security_assessments(owner,project,machine,stamp);
```


## security_findings

Source name references — [pascal/security.py L201](../../../pascal/security.py#L201), [pascal/store.py L95](../../../pascal/store.py#L95)

```sql
CREATE TABLE security_findings(
                id TEXT PRIMARY KEY, assessment TEXT NOT NULL REFERENCES security_assessments(run) ON DELETE CASCADE,
                status TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 0);
CREATE INDEX security_parent ON security_findings(assessment);
```


## security_changes

Source name references — [pascal/security.py L210](../../../pascal/security.py#L210), [pascal/store.py L99](../../../pascal/store.py#L99)

```sql
CREATE TABLE security_changes(
                run TEXT PRIMARY KEY,finding TEXT NOT NULL REFERENCES security_findings(id) ON DELETE CASCADE,
                stamp REAL NOT NULL,actor TEXT NOT NULL,approval TEXT NOT NULL,previous TEXT NOT NULL,status TEXT NOT NULL);
CREATE INDEX security_changes_by_id ON security_changes(finding,stamp);
```


## dev_profiles

Source name references — [pascal/dev_state.py L122](../../../pascal/dev_state.py#L122), [pascal/projects.py L508](../../../pascal/projects.py#L508), [pascal/store.py L110](../../../pascal/store.py#L110)

```sql
CREATE TABLE dev_profiles(
               owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
               kind TEXT NOT NULL, name TEXT NOT NULL, revision INTEGER NOT NULL, sealed TEXT NOT NULL,
               PRIMARY KEY(owner,project,machine,kind,name));
```


## dev_reports

Source name references — [pascal/desktop.py L327](../../../pascal/desktop.py#L327), [pascal/dev_state.py L191](../../../pascal/dev_state.py#L191), [pascal/operations.py L350](../../../pascal/operations.py#L350), [pascal/projects.py L509](../../../pascal/projects.py#L509), [pascal/store.py L114](../../../pascal/store.py#L114)

```sql
CREATE TABLE dev_reports(
               run TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
               stamp REAL NOT NULL, operation TEXT NOT NULL, sealed TEXT NOT NULL);
CREATE INDEX dev_history ON dev_reports(owner,project,machine,stamp);
```


## infra_profiles

Source name references — [pascal/infra_state.py L21](../../../pascal/infra_state.py#L21), [pascal/projects.py L506](../../../pascal/projects.py#L506), [pascal/store.py L122](../../../pascal/store.py#L122)

```sql
CREATE TABLE infra_profiles(
              owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
              name TEXT NOT NULL, revision TEXT NOT NULL, sealed TEXT NOT NULL,
              PRIMARY KEY(owner,project,machine,name));
```


## infra_reports

Source name references — [pascal/desktop.py L323](../../../pascal/desktop.py#L323), [pascal/infra_state.py L102](../../../pascal/infra_state.py#L102), [pascal/projects.py L507](../../../pascal/projects.py#L507), [pascal/store.py L126](../../../pascal/store.py#L126)

```sql
CREATE TABLE infra_reports(
              run TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL, machine TEXT NOT NULL,
              stamp REAL NOT NULL, kind TEXT NOT NULL, sealed TEXT NOT NULL, consumed TEXT);
CREATE INDEX infra_history ON infra_reports(owner,project,machine,stamp);
```


## studio_versions

Source name references — [pascal/projects.py L498](../../../pascal/projects.py#L498), [pascal/snapshots.py L150](../../../pascal/snapshots.py#L150), [pascal/store.py L134](../../../pascal/store.py#L134), [pascal/studio.py L73](../../../pascal/studio.py#L73)

```sql
CREATE TABLE studio_versions(
                owner TEXT, project TEXT, machine TEXT, flow TEXT, version INTEGER, stamp REAL, content TEXT NOT NULL,
                PRIMARY KEY(owner,project,machine,flow,version));
```


## studio_receipts

Source name references — [pascal/durable.py L178](../../../pascal/durable.py#L178), [pascal/operations.py L329](../../../pascal/operations.py#L329), [pascal/presentation.py L167](../../../pascal/presentation.py#L167), [pascal/projects.py L499](../../../pascal/projects.py#L499), [pascal/store.py L137](../../../pascal/store.py#L137), [pascal/studio.py L145](../../../pascal/studio.py#L145)

```sql
CREATE TABLE studio_receipts(
                owner TEXT, project TEXT, machine TEXT, nonce TEXT, flow TEXT, version INTEGER,
                stamp REAL, mode TEXT, reference TEXT, receipt TEXT,
                PRIMARY KEY(owner,project,machine,nonce));
```


## studio_triggers

Source name references — [pascal/extensions.py L385](../../../pascal/extensions.py#L385), [pascal/presentation.py L173](../../../pascal/presentation.py#L173), [pascal/projects.py L500](../../../pascal/projects.py#L500), [pascal/store.py L141](../../../pascal/store.py#L141), [pascal/studio.py L524](../../../pascal/studio.py#L524)

```sql
CREATE TABLE studio_triggers(
                owner TEXT, project TEXT, machine TEXT, id TEXT PRIMARY KEY, flow TEXT, version INTEGER,
                seconds INTEGER, due REAL, watch TEXT, cursor TEXT, status TEXT);
```


## extension_schema

Source name references — [pascal/store.py L180](../../../pascal/store.py#L180)

```sql
CREATE TABLE extension_schema(version INTEGER PRIMARY KEY);
```


## extension_state

Source name references — [pascal/extensions.py L46](../../../pascal/extensions.py#L46), [pascal/projects.py L501](../../../pascal/projects.py#L501), [pascal/snapshots.py L151](../../../pascal/snapshots.py#L151), [pascal/store.py L184](../../../pascal/store.py#L184)

```sql
CREATE TABLE extension_state(
          owner TEXT,project TEXT,machine TEXT,revision INTEGER NOT NULL,state TEXT NOT NULL,
          PRIMARY KEY(owner,project,machine));
```


## extension_events

Source name references — [pascal/extensions.py L67](../../../pascal/extensions.py#L67), [pascal/operations.py L330](../../../pascal/operations.py#L330), [pascal/projects.py L502](../../../pascal/projects.py#L502), [pascal/store.py L187](../../../pascal/store.py#L187)

```sql
CREATE TABLE extension_events(
          seq INTEGER PRIMARY KEY, owner TEXT,project TEXT,machine TEXT,plugin TEXT,
          version TEXT,stamp REAL,event TEXT,run TEXT,message TEXT);
CREATE INDEX extension_scope ON extension_events(owner,project,machine,seq);
```


## extension_agents

Source name references — [pascal/agents.py L417](../../../pascal/agents.py#L417), [pascal/extensions.py L414](../../../pascal/extensions.py#L414), [pascal/projects.py L503](../../../pascal/projects.py#L503), [pascal/store.py L194](../../../pascal/store.py#L194)

```sql
CREATE TABLE extension_agents(agent TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,plugin TEXT);
```


## op_schema

Source name references — [pascal/store.py L59](../../../pascal/store.py#L59)

```sql
CREATE TABLE op_schema(version INTEGER PRIMARY KEY);
```


## op_config

Source name references — [pascal/operations.py L116](../../../pascal/operations.py#L116), [pascal/store.py L161](../../../pascal/store.py#L161)

```sql
CREATE TABLE op_config(owner TEXT,project TEXT,machine TEXT,revision INTEGER,stamp REAL,data TEXT, PRIMARY KEY(owner,project,machine,revision));
```


## op_samples

Source name references — [pascal/operations.py L172](../../../pascal/operations.py#L172), [pascal/store.py L162](../../../pascal/store.py#L162)

```sql
CREATE TABLE op_samples(owner TEXT,project TEXT,machine TEXT,stamp REAL,data TEXT,PRIMARY KEY(owner,project,machine,stamp));
```


## op_incidents

Source name references — [pascal/operations.py L427](../../../pascal/operations.py#L427), [pascal/snapshots.py L153](../../../pascal/snapshots.py#L153), [pascal/store.py L163](../../../pascal/store.py#L163)

```sql
CREATE TABLE op_incidents(id TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,signature TEXT,status TEXT,stamp REAL,data TEXT);
CREATE INDEX op_scope ON op_incidents(owner,project,machine,signature,stamp);
```


## op_links

Source name references — [pascal/operations.py L143](../../../pascal/operations.py#L143), [pascal/store.py L165](../../../pascal/store.py#L165)

```sql
CREATE TABLE op_links(run TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,stamp REAL,data TEXT);
CREATE INDEX op_evidence ON op_links(owner,project,machine,stamp);
```


## ai_versions

Source name references — [pascal/ai_lab.py L65](../../../pascal/ai_lab.py#L65), [pascal/snapshots.py L154](../../../pascal/snapshots.py#L154), [pascal/store.py L167](../../../pascal/store.py#L167)

```sql
CREATE TABLE ai_versions(owner TEXT,project TEXT,machine TEXT,name TEXT,version INTEGER,stamp REAL,sealed TEXT,PRIMARY KEY(owner,project,machine,name,version));
```


## ai_trials

Source name references — [pascal/ai_lab.py L266](../../../pascal/ai_lab.py#L266), [pascal/store.py L168](../../../pascal/store.py#L168)

```sql
CREATE TABLE ai_trials(run TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,stamp REAL,sealed TEXT);
CREATE INDEX ai_history ON ai_trials(owner,project,machine,stamp);
```


## Remote and workflow storage

[SOURCE VERIFIED] The worker uses the workstation storage API under a worker-specific home. Controller and worker tables describe different sides of one operation. [pascal/worker.py L578](../../../pascal/worker.py#L578) [pascal/remote_schema.py](../../../pascal/remote_schema.py). Durable has its own SQLAlchemy metadata. These fields and constraints describe the adjacent checkout only. No production database was inspected.

[build/durable11/backend/app/models.py L22-L177](../../../build/durable11/backend/app/models.py#L22-L177)

```python
class Base(DeclarativeBase):
    metadata = MetaData(schema="durable")
    type_annotation_map = {
        datetime: DateTime(timezone=True),
        dict[str, Any]: JSONB(none_as_null=True),
    }


class Identity:
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)


class Created:
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Updated:
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), onupdate=func.now()
    )


class Workflow(Base, Identity, Created, Updated):
    __tablename__ = "workflows"
    name: Mapped[str] = mapped_column(String(120))
    description: Mapped[str | None] = mapped_column(Text)
    workflow_key: Mapped[str] = mapped_column(String(120), unique=True)
    status: Mapped[str] = mapped_column(String(12), default="draft")
    draft: Mapped[dict[str, Any]]
    __table_args__ = (CheckConstraint("status in ('draft','active')"),)


class Version(Base, Identity, Created):
    __tablename__ = "workflow_versions"
    workflow_id: Mapped[UUID] = mapped_column(ForeignKey("workflows.id"))
    version: Mapped[int]
    definition: Mapped[dict[str, Any]]
    __table_args__ = (UniqueConstraint("workflow_id", "version"),)


class Step(Base, Identity, Created):
    __tablename__ = "workflow_steps"
    workflow_version_id: Mapped[UUID] = mapped_column(
        ForeignKey("workflow_versions.id")
    )
    step_key: Mapped[str]
    step_name: Mapped[str]
    task_type: Mapped[str]
    configuration: Mapped[dict[str, Any]]
    position: Mapped[int]
    retry_limit: Mapped[int]
    retry_delay_seconds: Mapped[int]
    max_delay_seconds: Mapped[int]
    timeout_seconds: Mapped[int]
    __table_args__ = (
        UniqueConstraint("workflow_version_id", "step_key"),
        UniqueConstraint("workflow_version_id", "position"),
    )


class Run(Base, Identity, Created, Updated):
    __tablename__ = "workflow_runs"
    workflow_id: Mapped[UUID] = mapped_column(ForeignKey("workflows.id"), index=True)
    workflow_version_id: Mapped[UUID] = mapped_column(
        ForeignKey("workflow_versions.id")
    )
    status: Mapped[str] = mapped_column(index=True)
    input_data: Mapped[dict[str, Any]]
    output_data: Mapped[dict[str, Any] | None]
    error_message: Mapped[str | None] = mapped_column(Text)
    started_at: Mapped[datetime | None]
    completed_at: Mapped[datetime | None]
    idempotency_key: Mapped[str | None]
    request_hash: Mapped[str | None]
    __table_args__ = (
        UniqueConstraint("workflow_id", "idempotency_key"),
        Index("ix_runs_created", "created_at"),
        CheckConstraint(
            "status in ('PENDING','RUNNING','PAUSED','COMPLETED','FAILED','CANCELLED')"
        ),
    )


class Worker(Base, Identity):
    __tablename__ = "workers"
    worker_name: Mapped[str]
    hostname: Mapped[str]
    status: Mapped[str]
    registered_at: Mapped[datetime] = mapped_column(server_default=func.now())
    last_heartbeat_at: Mapped[datetime] = mapped_column(
        index=True, server_default=func.now()
    )
    current_task_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("step_executions.id", use_alter=True, name="fk_worker_current_task")
    )


class Execution(Base, Identity, Created, Updated):
    __tablename__ = "step_executions"
    workflow_run_id: Mapped[UUID] = mapped_column(
        ForeignKey("workflow_runs.id"), index=True
    )
    workflow_step_id: Mapped[UUID] = mapped_column(ForeignKey("workflow_steps.id"))
    status: Mapped[str]
    input_data: Mapped[dict[str, Any]]
    output_data: Mapped[dict[str, Any] | None]
    error_message: Mapped[str | None] = mapped_column(Text)
    attempt_count: Mapped[int] = mapped_column(default=0)
    max_attempts: Mapped[int]
    available_at: Mapped[datetime] = mapped_column(server_default=func.now())
    lease_owner: Mapped[UUID | None] = mapped_column(ForeignKey("workers.id"))
    lease_expires_at: Mapped[datetime | None]
    heartbeat_at: Mapped[datetime | None]
    started_at: Mapped[datetime | None]
    completed_at: Mapped[datetime | None]
    __table_args__ = (
        UniqueConstraint("workflow_run_id", "workflow_step_id"),
        Index("ix_ready", "status", "available_at"),
        Index("ix_leases", "status", "lease_expires_at"),
        CheckConstraint(
            "status in ('PENDING','QUEUED','RUNNING','RETRY_WAIT','COMPLETED','FAILED','CANCELLED')"
        ),
    )


class Attempt(Base, Identity):
    __tablename__ = "execution_attempts"
    step_execution_id: Mapped[UUID] = mapped_column(ForeignKey("step_executions.id"))
    attempt_number: Mapped[int]
    worker_id: Mapped[UUID] = mapped_column(ForeignKey("workers.id"), index=True)
    status: Mapped[str]
    input_data: Mapped[dict[str, Any]]
    output_data: Mapped[dict[str, Any] | None]
    error_message: Mapped[str | None]
    started_at: Mapped[datetime]
    completed_at: Mapped[datetime | None]
    duration_ms: Mapped[int | None] = mapped_column(BigInteger)
    __table_args__ = (UniqueConstraint("step_execution_id", "attempt_number"),)


class Event(Base, Identity, Created):
    __tablename__ = "execution_events"
    workflow_run_id: Mapped[UUID | None] = mapped_column(ForeignKey("workflow_runs.id"))
    step_execution_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("step_executions.id")
    )
    event_type: Mapped[str] = mapped_column(index=True)
    message: Mapped[str]
    details: Mapped[dict[str, Any]] = mapped_column("metadata", default=dict)
    # Sequence breaks timestamp ties inside a single transaction.

    sequence: Mapped[int] = mapped_column(BigInteger, AutoIdentity(), unique=True)
    __table_args__ = (
        Index("ix_events_run_sequence", "workflow_run_id", "sequence"),
        Index("ix_events_created", "created_at"),
    )
```

[build/durable11/backend/migrations/versions/0001_initial.py](../../../build/durable11/backend/migrations/versions/0001_initial.py), [build/durable11/backend/migrations/versions/0002_versioned_engine.py](../../../build/durable11/backend/migrations/versions/0002_versioned_engine.py), [build/durable11/backend/migrations/versions/0003_history_queries.py](../../../build/durable11/backend/migrations/versions/0003_history_queries.py)

---

[Handbook](../README.md) · [Previous](../appendices/B-ALL-IMPORTANT-COMMANDS.md) · [Next](../appendices/D-ENVIRONMENT-CONFIGURATION.md)
