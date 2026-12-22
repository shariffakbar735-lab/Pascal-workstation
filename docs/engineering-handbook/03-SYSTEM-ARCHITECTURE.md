# 03 System Architecture

[Handbook](README.md) · [Previous](02-TECH-STACK.md) · [Next](04-APPLICATION-STARTUP.md)

[SOURCE VERIFIED] Read downward from the caller, then sideways from each trust boundary. The desktop backend and handler modules normally share a Python process. A thread is a unit of concurrency, not an identity boundary. CLI processes can open the same profile independently. SQLite transactions coordinate state. The GUI, coordinator and current ContextVar values are transient. Durable and the worker introduce separate failure domains. [pascal/desktop.py L563](../../pascal/desktop.py#L563) [pascal/cli.py L427](../../pascal/cli.py#L427) [pascal/engine.py L233](../../pascal/engine.py#L233) [pascal/store.py L26](../../pascal/store.py#L26) [pascal/remote.py L141](../../pascal/remote.py#L141) [pascal/durable.py L96](../../pascal/durable.py#L96).


[Diagram source](diagrams/system-architecture.mmd)

```mermaid
flowchart TD
    GUI[Classic or Modern DOM] -->|POST /api| D[Desktop and local server]
    CLI[CLI main] --> E[Registry and execution engine]
    D --> J[Jobs and live results]
    D --> M[Settings and scope managers]
    D --> O[Coordinator and Studio]
    O --> J
    J --> E
    E --> P[Authorization and review]
    E --> L[Run lifecycle]
    E --> H[Authorized handler]
    H --> X[OS tools and optional service adapters]
    H --> A[Knowledge and model clients]
    H --> W[Remote dispatch]
    W --> T[Authenticated worker polling]
    H --> B[Durable HTTP API]
    B --> PG[External PostgreSQL and workers]
    M --> S[(Profile SQLite)]
    O --> S
    L --> S
    P --> S
    H --> S
    M --> K[OS vault]
    A --> K
```

### Follow a change across boundaries

| System | Responsibility | First implementation files | Checks to read |
|---|---|---|---|
| [04 Application Startup](04-APPLICATION-STARTUP.md) | Desktop transport and native shell | [pascal/desktop.py](../../pascal/desktop.py), [pascal/native.py](../../pascal/native.py) | [tests/desktop_smoke.py](../../tests/desktop_smoke.py), [tests/windows_package_smoke.py](../../tests/windows_package_smoke.py) |
| [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) | Tool dispatch and run persistence | [pascal/engine.py](../../pascal/engine.py), [pascal/cli.py](../../pascal/cli.py), [pascal/lifecycle.py](../../pascal/lifecycle.py), [pascal/jobs.py](../../pascal/jobs.py), [pascal/toolkit.py](../../pascal/toolkit.py), [pascal/automation.py](../../pascal/automation.py), [pascal/__main__.py](../../pascal/__main__.py), [pascal/__init__.py](../../pascal/__init__.py) | [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py) |
| [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) | Capability decisions and approval receipts | [pascal/permissions.py](../../pascal/permissions.py) | [tests/test_permissions.py](../../tests/test_permissions.py), [tests/vault_smoke.py](../../tests/vault_smoke.py) |
| [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) | Scope and project membership | [pascal/projects.py](../../pascal/projects.py) | [tests/test_projects.py](../../tests/test_projects.py) |
| [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) | Agent identities and graph scheduling | [pascal/agents.py](../../pascal/agents.py), [pascal/orchestration.py](../../pascal/orchestration.py), [pascal/agent_runtime.py](../../pascal/agent_runtime.py) | [tests/test_agents.py](../../tests/test_agents.py), [tests/agent_smoke.py](../../tests/agent_smoke.py) |
| [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md) | Model configuration and inference clients | [pascal/providers.py](../../pascal/providers.py), [pascal/assistant.py](../../pascal/assistant.py), [pascal/ai_lab.py](../../pascal/ai_lab.py) | [tests/ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [tests/ai_project_smoke.py](../../tests/ai_project_smoke.py), [tests/test_operations.py](../../tests/test_operations.py) |
| [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) | Knowledge publication and retrieval | [pascal/knowledge.py](../../pascal/knowledge.py), [pascal/knowledge_schema.py](../../pascal/knowledge_schema.py), [pascal/documents.py](../../pascal/documents.py), [pascal/embeddings.py](../../pascal/embeddings.py), [pascal/retrieval.py](../../pascal/retrieval.py), [pascal/memory.py](../../pascal/memory.py) | [tests/test_knowledge.py](../../tests/test_knowledge.py), [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py), [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py) |
| [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) | Development and host integrations | [pascal/development.py](../../pascal/development.py), [pascal/dev_files.py](../../pascal/dev_files.py), [pascal/dev_process.py](../../pascal/dev_process.py), [pascal/dev_debug.py](../../pascal/dev_debug.py), [pascal/dev_state.py](../../pascal/dev_state.py), [pascal/dev_services.py](../../pascal/dev_services.py), [pascal/engineering.py](../../pascal/engineering.py), [pascal/host.py](../../pascal/host.py), [pascal/adapters/python_debug.py](../../pascal/adapters/python_debug.py), [pascal/adapters/node_debug.cjs](../../pascal/adapters/node_debug.cjs) | [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py) |
| [12 Network Laboratory](12-NETWORK-LABORATORY.md) | Network observations | [pascal/lab.py](../../pascal/lab.py), [pascal/netobserve.py](../../pascal/netobserve.py), [pascal/netprobe.py](../../pascal/netprobe.py), [pascal/packets.py](../../pascal/packets.py) | [tests/test_laboratory.py](../../tests/test_laboratory.py), [tests/laboratory_smoke.py](../../tests/laboratory_smoke.py), [tests/lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py) |
| [13 Security Laboratory](13-SECURITY-LABORATORY.md) | Defensive findings and decisions | [pascal/security.py](../../pascal/security.py), [pascal/security_checks.py](../../pascal/security_checks.py), [pascal/security_crypto.py](../../pascal/security_crypto.py), [pascal/security_dependencies.py](../../pascal/security_dependencies.py), [pascal/security_files.py](../../pascal/security_files.py), [pascal/security_reports.py](../../pascal/security_reports.py) | [tests/test_security.py](../../tests/test_security.py), [tests/test_security_review.py](../../tests/test_security_review.py), [tests/security_review_smoke.py](../../tests/security_review_smoke.py) |
| [14 Infrastructure Workspace](14-INFRASTRUCTURE-WORKSPACE.md) | Infrastructure target adapters | [pascal/infrastructure.py](../../pascal/infrastructure.py), [pascal/infra_access.py](../../pascal/infra_access.py), [pascal/infra_cloud.py](../../pascal/infra_cloud.py), [pascal/infra_core.py](../../pascal/infra_core.py), [pascal/infra_docker.py](../../pascal/infra_docker.py), [pascal/infra_kube.py](../../pascal/infra_kube.py), [pascal/infra_local.py](../../pascal/infra_local.py), [pascal/infra_state.py](../../pascal/infra_state.py) | [tests/test_infrastructure.py](../../tests/test_infrastructure.py), [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py) |
| [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) | Versioned local and external workflows | [pascal/studio.py](../../pascal/studio.py), [pascal/durable.py](../../pascal/durable.py) | [tests/test_studio.py](../../tests/test_studio.py), [tests/studio_smoke.py](../../tests/studio_smoke.py), [tests/studio_durable_smoke.py](../../tests/studio_durable_smoke.py) |
| [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) | Extension installation and runtime | [pascal/extensions.py](../../pascal/extensions.py), [pascal/market.py](../../pascal/market.py) | [tests/test_extensions.py](../../tests/test_extensions.py), [tests/extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [tests/extension_smoke.py](../../tests/extension_smoke.py) |
| [17 Remote Workers](17-REMOTE-WORKERS.md) | Controller and worker trust | [pascal/remote.py](../../pascal/remote.py), [pascal/remote_schema.py](../../pascal/remote_schema.py), [pascal/transport.py](../../pascal/transport.py), [pascal/machines.py](../../pascal/machines.py), [pascal/worker.py](../../pascal/worker.py), [pascal/trust.py](../../pascal/trust.py) | [tests/test_remote.py](../../tests/test_remote.py), [tests/machine_smoke.py](../../tests/machine_smoke.py), [tests/worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py) |
| [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) | Telemetry and recovery | [pascal/operations.py](../../pascal/operations.py), [pascal/snapshots.py](../../pascal/snapshots.py) | [tests/test_operations.py](../../tests/test_operations.py), [tests/operations_smoke.py](../../tests/operations_smoke.py), [tests/operations_upgrade.py](../../tests/operations_upgrade.py) |
| [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) | Profile and schema | [pascal/store.py](../../pascal/store.py) | [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/legacy_schema.py](../../tests/legacy_schema.py), [tests/operations_upgrade.py](../../tests/operations_upgrade.py) |
| [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) | Desktop views and navigation | [pascal/presentation.py](../../pascal/presentation.py) | [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py) |


[INFERRED] Begin a bug investigation at the narrowest failing boundary. If a CLI run succeeds but a click fails, compare field serialization, session epoch and job collection before rewriting a handler. If both fail, examine the normalized request, caller and policy. If local state says interrupted, inspect target evidence before retrying. A management operation such as changing a preference is a direct bridge branch. The shared tool engine is not middleware around every desktop method.

---

[Handbook](README.md) · [Previous](02-TECH-STACK.md) · [Next](04-APPLICATION-STARTUP.md)
