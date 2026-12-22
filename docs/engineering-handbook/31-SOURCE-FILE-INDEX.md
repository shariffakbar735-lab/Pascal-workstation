# 31 Source File Index

[Handbook](README.md) · [Previous](30-GLOSSARY.md) · [Next](32-API-AND-COMPONENT-REFERENCE.md)

[SOURCE VERIFIED] This map counts first-party text by path and records the first-party dependency graph. Python edges include imports inside functions and tests. Browser edges include literal sibling filenames. Calls through registries, callback names and CLI subprocesses require the symbol and UI indexes. Side effects are lexical review flags, including commentary and helper code. A blank consumer list does not prove dead code.


| Area outside editable source | Files at inventory |
|---|---|
| .ruff_cache | 33 |
| build | 6873 |
| cache | 133 |
| dist | 26292 |
| binary | 2 |
| output | 2 |
| pascal/ui/vendor | 5 |
| pascal_workstation.egg-info | 6 |
| tmp | 2 |
| website/PASCAL-website.zip | 1 |
| website/assets | 24 |
| website/checks | 18 |
| website/dist | 52 |
| website/previews | 44 |
| website/publish | 52 |


## Static coupling

| Module | Incoming direct paths | Outgoing direct paths |
|---|---|---|
| [pascal/store.py](../../pascal/store.py) | 77 | 5 |
| [pascal/permissions.py](../../pascal/permissions.py) | 69 | 15 |
| [pascal/lifecycle.py](../../pascal/lifecycle.py) | 56 | 6 |
| [pascal/projects.py](../../pascal/projects.py) | 49 | 3 |
| [pascal/engine.py](../../pascal/engine.py) | 46 | 4 |
| [pascal/agents.py](../../pascal/agents.py) | 29 | 6 |
| [pascal/desktop.py](../../pascal/desktop.py) | 23 | 27 |
| [pascal/documents.py](../../pascal/documents.py) | 21 | 4 |
| [pascal/dev_state.py](../../pascal/dev_state.py) | 18 | 6 |
| [pascal/knowledge.py](../../pascal/knowledge.py) | 17 | 9 |
| [pascal/cli.py](../../pascal/cli.py) | 16 | 27 |
| [pascal/assistant.py](../../pascal/assistant.py) | 15 | 8 |


Mutually reachable groups, including lazy imports

- [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [documents.py](../../pascal/documents.py), [durable.py](../../pascal/durable.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [infra_access.py](../../pascal/infra_access.py), [infra_cloud.py](../../pascal/infra_cloud.py), [infra_core.py](../../pascal/infra_core.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_kube.py](../../pascal/infra_kube.py), [infra_local.py](../../pascal/infra_local.py), [infra_state.py](../../pascal/infra_state.py), [infrastructure.py](../../pascal/infrastructure.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [market.py](../../pascal/market.py), [memory.py](../../pascal/memory.py), [netobserve.py](../../pascal/netobserve.py), [netprobe.py](../../pascal/netprobe.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [packets.py](../../pascal/packets.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [remote.py](../../pascal/remote.py), [retrieval.py](../../pascal/retrieval.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py), [security_crypto.py](../../pascal/security_crypto.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [security_reports.py](../../pascal/security_reports.py), [snapshots.py](../../pascal/snapshots.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py), [toolkit.py](../../pascal/toolkit.py), [transport.py](../../pascal/transport.py), [trust.py](../../pascal/trust.py), [worker.py](../../pascal/worker.py)
- [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py)

[INFERRED] Local imports can break initialization cycles. Moving them to file scope can expose partially registered modules. Test clean CLI startup as well as the desktop. Scope and registration changes have broad impact. Keep older workflow.run, script.run and extension.run available while testing Studio and scoped plugins separately. Test and packaging entry points can have no Python importers by design. Ownership of individual files and actual frequency of legacy use are [UNKNOWN].


## [00 Project Overview](00-PROJECT-OVERVIEW.md)


### [examples/ai_project/run.py](../../examples/ai_project/run.py)

[SOURCE VERIFIED] py · Use the PASCAL CLI contract. No provider credentials or private PASCAL imports.

- Entry symbols — main
- Imports and includes — —
- Other import roots — argparse, json, pathlib, subprocess
- Direct consumers — —
- Review for — process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


## [04 Application Startup](04-APPLICATION-STARTUP.md)


### [pascal/desktop.py](../../pascal/desktop.py)

[SOURCE VERIFIED] py · Own the window, shell, jobs, session and HTTP dispatcher

- Entry symbols — Desktop, serve, launch, _launch
- Imports and includes — [__init__.py](../../pascal/__init__.py), [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_process.py](../../pascal/dev_process.py), [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [jobs.py](../../pascal/jobs.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [native.py](../../pascal/native.py), [orchestration.py](../../pascal/orchestration.py), [packets.py](../../pascal/packets.py), [permissions.py](../../pascal/permissions.py), [presentation.py](../../pascal/presentation.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [security.py](../../pascal/security.py), [security_reports.py](../../pascal/security_reports.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py), [transport.py](../../pascal/transport.py)
- Other import roots — hmac, http, json, mimetypes, pathlib, secrets, threading, time, webbrowser, webview
- Direct consumers — [entry.py](../../packaging/entry.py), [cli.py](../../pascal/cli.py), [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [contrast_smoke.py](../../tests/contrast_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [extension_smoke.py](../../tests/extension_smoke.py), [interface_smoke.py](../../tests/interface_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [operations_smoke.py](../../tests/operations_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [security_review_smoke.py](../../tests/security_review_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_workstation.py](../../tests/test_workstation.py), [capture.py](../../website/tools/capture.py), [workstation.py](../../workstation.py)
- Review for — SQL, write, concurrency
- Related checks — [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [contrast_smoke.py](../../tests/contrast_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [extension_smoke.py](../../tests/extension_smoke.py), [interface_smoke.py](../../tests/interface_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [operations_smoke.py](../../tests/operations_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [security_review_smoke.py](../../tests/security_review_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_workstation.py](../../tests/test_workstation.py)


### [pascal/native.py](../../pascal/native.py)

[SOURCE VERIFIED] py · Create and control native terminal sessions

- Entry symbols — NativeSession
- Imports and includes — —
- Other import roots — collections, os, ptyprocess, threading, winpty
- Direct consumers — [desktop.py](../../pascal/desktop.py)
- Review for — write, concurrency
- Related checks — [tests/desktop_smoke.py](../../tests/desktop_smoke.py), [tests/windows_package_smoke.py](../../tests/windows_package_smoke.py)


### [workstation.py](../../workstation.py)

[SOURCE VERIFIED] py · Start the native workstation

- Entry symbols — —
- Imports and includes — [desktop.py](../../pascal/desktop.py)
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [tests/desktop_smoke.py](../../tests/desktop_smoke.py), [tests/windows_package_smoke.py](../../tests/windows_package_smoke.py)


## [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md)


### [command.py](../../command.py)

[SOURCE VERIFIED] py · command · core execution engine

- Entry symbols — —
- Imports and includes — [cli.py](../../pascal/cli.py)
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py)


### [pascal/__init__.py](../../pascal/__init__.py)

[SOURCE VERIFIED] py · PASCAL local technical workstation.

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [market.py](../../pascal/market.py), [security.py](../../pascal/security.py), [transport.py](../../pascal/transport.py), [worker.py](../../pascal/worker.py), [test_remote.py](../../tests/test_remote.py)
- Review the caller for indirect effects
- Related checks — [test_remote.py](../../tests/test_remote.py)


### [pascal/__main__.py](../../pascal/__main__.py)

[SOURCE VERIFIED] py · main · core execution engine

- Entry symbols — —
- Imports and includes — [cli.py](../../pascal/cli.py)
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py)


### [pascal/automation.py](../../pascal/automation.py)

[SOURCE VERIFIED] py · Compose legacy sequences and periodic jobs

- Entry symbols — validate_steps, as_text, sequence, snapshot_plan, run_snapshot, workflow, script_steps, script, validate_plugin, extension, schedules, schedule, run_due, scheduler
- Imports and includes — [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [operations.py](../../pascal/operations.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — contextvars, json, re, time
- Direct consumers — [assistant.py](../../pascal/assistant.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [studio.py](../../pascal/studio.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_workstation.py](../../tests/test_workstation.py)
- Review for — SQL
- Related checks — [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_workstation.py](../../tests/test_workstation.py)


### [pascal/cli.py](../../pascal/cli.py)

[SOURCE VERIFIED] py · Parse arguments, enter scoped invocation, register built-ins

- Entry symbols — _review, _import, _runs, invoke, console_line, main
- Imports and includes — [__init__.py](../../pascal/__init__.py), [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [automation.py](../../pascal/automation.py), [desktop.py](../../pascal/desktop.py), [development.py](../../pascal/development.py), [durable.py](../../pascal/durable.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [engineering.py](../../pascal/engineering.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [infrastructure.py](../../pascal/infrastructure.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [memory.py](../../pascal/memory.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [remote.py](../../pascal/remote.py), [security.py](../../pascal/security.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — json, os, readline, shlex, sys, threading, time
- Direct consumers — [command.py](../../command.py), [entry.py](../../packaging/entry.py), [__main__.py](../../pascal/__main__.py), [desktop.py](../../pascal/desktop.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_workstation.py](../../tests/test_workstation.py)
- Review for — SQL, write, network, concurrency
- Related checks — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_workstation.py](../../tests/test_workstation.py)


### [pascal/engine.py](../../pascal/engine.py)

[SOURCE VERIFIED] py · Shared registry, input validation, permission checks and execution log.

- Entry symbols — Registry, ExecutionRequest, ExecutionResult, field, Tool, tool, catalog, execute, execute_request, prepare, execute_prepared, execute_interactive, _dispatch
- Imports and includes — [__init__.py](../../pascal/__init__.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — dataclasses, json, logging, sqlite3, sys, time
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [development.py](../../pascal/development.py), [durable.py](../../pascal/durable.py), [embeddings.py](../../pascal/embeddings.py), [engineering.py](../../pascal/engineering.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [infrastructure.py](../../pascal/infrastructure.py), [jobs.py](../../pascal/jobs.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [machines.py](../../pascal/machines.py), [memory.py](../../pascal/memory.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [presentation.py](../../pascal/presentation.py), [remote.py](../../pascal/remote.py), [retrieval.py](../../pascal/retrieval.py), [security.py](../../pascal/security.py), [studio.py](../../pascal/studio.py), [toolkit.py](../../pascal/toolkit.py), [transport.py](../../pascal/transport.py), [worker.py](../../pascal/worker.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_extensions.py](../../tests/test_extensions.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py)
- Review the caller for indirect effects
- Related checks — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_extensions.py](../../tests/test_extensions.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py)


### [pascal/jobs.py](../../pascal/jobs.py)

[SOURCE VERIFIED] py · Bounded desktop scheduling and short-lived, session-private results.

- Entry symbols — Jobs
- Imports and includes — [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [netobserve.py](../../pascal/netobserve.py), [permissions.py](../../pascal/permissions.py), [retrieval.py](../../pascal/retrieval.py), [store.py](../../pascal/store.py)
- Other import roots — concurrent, contextvars, dataclasses, threading, time
- Direct consumers — [desktop.py](../../pascal/desktop.py)
- Review for — SQL, concurrency
- Related checks — [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py)


### [pascal/lifecycle.py](../../pascal/lifecycle.py)

[SOURCE VERIFIED] py · Durable attempts, ordered events and cooperative execution context.

- Entry symbols — Cancelled, DeadlineExceeded, DuplicateRun, limits, validate_limits, _get, _event, move, _uncertain, _check_user, _prune, _stop, Run, checkpoint, progress, remaining, approval_changed, consume …
- Imports and includes — [knowledge.py](../../pascal/knowledge.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [remote.py](../../pascal/remote.py), [store.py](../../pascal/store.py)
- Other import roots — contextvars, hashlib, json, math, os, psutil, time, uuid
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [documents.py](../../pascal/documents.py), [durable.py](../../pascal/durable.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [engineering.py](../../pascal/engineering.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [infra_access.py](../../pascal/infra_access.py), [infra_cloud.py](../../pascal/infra_cloud.py), [infra_core.py](../../pascal/infra_core.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_local.py](../../pascal/infra_local.py), [infra_state.py](../../pascal/infra_state.py), [infrastructure.py](../../pascal/infrastructure.py), [jobs.py](../../pascal/jobs.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [machines.py](../../pascal/machines.py), [netobserve.py](../../pascal/netobserve.py), [netprobe.py](../../pascal/netprobe.py), [orchestration.py](../../pascal/orchestration.py), [packets.py](../../pascal/packets.py), [permissions.py](../../pascal/permissions.py), [presentation.py](../../pascal/presentation.py), [remote.py](../../pascal/remote.py), [retrieval.py](../../pascal/retrieval.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [security_reports.py](../../pascal/security_reports.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py), [toolkit.py](../../pascal/toolkit.py), [worker.py](../../pascal/worker.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py)
- Review for — SQL
- Related checks — [desktop_smoke.py](../../tests/desktop_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py)


### [pascal/toolkit.py](../../pascal/toolkit.py)

[SOURCE VERIFIED] py · Supply standalone transformation and utility handlers

- Entry symbols — choice, format_json, regex_test, syntax, encoding, transform, hash_text, hmac_sign, random_value, password_inspect, jwt_decode, inspect_url, cookie, ip_calc, dns_lookup, tls_inspect, headers_inspect, NoRedirect …
- Imports and includes — [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [projects.py](../../pascal/projects.py)
- Other import roots — ast, base64, dns, hashlib, hmac, html, http, ipaddress, itertools, json, re, regex, secrets, socket, ssl, time, urllib
- Direct consumers — [assistant.py](../../pascal/assistant.py), [dev_services.py](../../pascal/dev_services.py), [development.py](../../pascal/development.py), [embeddings.py](../../pascal/embeddings.py), [host.py](../../pascal/host.py), [infrastructure.py](../../pascal/infrastructure.py), [lab.py](../../pascal/lab.py), [netprobe.py](../../pascal/netprobe.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py), [security_crypto.py](../../pascal/security_crypto.py)
- Review for — write, network, DOM
- Related checks — [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py)


## [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md)


### [pascal/permissions.py](../../pascal/permissions.py)

[SOURCE VERIFIED] py · Local execution policy and single-use approvals. Only trusted adapters select a caller.

- Entry symbols — local_identity, Caller, Action, PendingApproval, _canonical, _protected_path, _docker_scope, check_delegation, _resource_identity, security_namespace, knowledge_access, describe, _policy, _check_policy, check_access, _key, _mac, _preview …
- Imports and includes — [agent_runtime.py](../../pascal/agent_runtime.py), [development.py](../../pascal/development.py), [extensions.py](../../pascal/extensions.py), [infrastructure.py](../../pascal/infrastructure.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [projects.py](../../pascal/projects.py), [remote.py](../../pascal/remote.py), [security.py](../../pascal/security.py), [security_reports.py](../../pascal/security_reports.py), [store.py](../../pascal/store.py), [worker.py](../../pascal/worker.py)
- Other import roots — base64, contextvars, cryptography, ctypes, dataclasses, difflib, hashlib, hmac, json, os, pathlib, secrets, socket, sqlite3, time, urllib, uuid
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_process.py](../../pascal/dev_process.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [documents.py](../../pascal/documents.py), [durable.py](../../pascal/durable.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [engineering.py](../../pascal/engineering.py), [extensions.py](../../pascal/extensions.py), [infra_core.py](../../pascal/infra_core.py), [infra_state.py](../../pascal/infra_state.py), [infrastructure.py](../../pascal/infrastructure.py), [jobs.py](../../pascal/jobs.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [market.py](../../pascal/market.py), [netobserve.py](../../pascal/netobserve.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [packets.py](../../pascal/packets.py), [presentation.py](../../pascal/presentation.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [remote.py](../../pascal/remote.py), [retrieval.py](../../pascal/retrieval.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py), [security_files.py](../../pascal/security_files.py), [security_reports.py](../../pascal/security_reports.py), [snapshots.py](../../pascal/snapshots.py), [studio.py](../../pascal/studio.py), [transport.py](../../pascal/transport.py), [trust.py](../../pascal/trust.py), [worker.py](../../pascal/worker.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [security_distribution_smoke.py](../../tests/security_distribution_smoke.py), [security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_operations.py](../../tests/test_operations.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_workstation.py](../../tests/test_workstation.py), [worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py)
- Review for — SQL, write, network, DOM
- Related checks — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [security_distribution_smoke.py](../../tests/security_distribution_smoke.py), [security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_operations.py](../../tests/test_operations.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_workstation.py](../../tests/test_workstation.py), [worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py)


## [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md)


### [pascal/projects.py](../../pascal/projects.py)

[SOURCE VERIFIED] py · Local project catalog. Only trusted adapters may enter or change scope.

- Entry symbols — operator, _identity, get, root, use, _log, recent, activity, opened, _link, _folder, resolve, _markers, discover, _text, _profile, register, configure …
- Imports and includes — [agents.py](../../pascal/agents.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — contextlib, json, keyring, os, pathlib, re, stat, time, tomllib, urllib, uuid
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [documents.py](../../pascal/documents.py), [embeddings.py](../../pascal/embeddings.py), [engineering.py](../../pascal/engineering.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [market.py](../../pascal/market.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [presentation.py](../../pascal/presentation.py), [providers.py](../../pascal/providers.py), [remote.py](../../pascal/remote.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py), [toolkit.py](../../pascal/toolkit.py), [trust.py](../../pascal/trust.py), [worker.py](../../pascal/worker.py), [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [operations_smoke.py](../../tests/operations_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_operations.py](../../tests/test_operations.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_studio.py](../../tests/test_studio.py), [vault_smoke.py](../../tests/vault_smoke.py), [capture.py](../../website/tools/capture.py)
- Review for — SQL, vault
- Related checks — [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [operations_smoke.py](../../tests/operations_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_operations.py](../../tests/test_operations.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_studio.py](../../tests/test_studio.py), [vault_smoke.py](../../tests/vault_smoke.py)


## [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md)


### [pascal/agent_runtime.py](../../pascal/agent_runtime.py)

[SOURCE VERIFIED] py · Supervised runtime. Registry children are the only tool and provider boundary.

- Entry symbols — TaskError, Claim, run_task, _gate, invoke, _source, read_source, edit, _provider, analyze, _context, _interpret, _evidence, task
- Imports and includes — [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [retrieval.py](../../pascal/retrieval.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — dataclasses, hashlib, json, keyring, os, pathlib, stat, tempfile, time, urllib
- Direct consumers — [cli.py](../../pascal/cli.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [studio.py](../../pascal/studio.py)
- Review for — SQL, write, vault
- Related checks — [tests/test_agents.py](../../tests/test_agents.py), [tests/agent_smoke.py](../../tests/agent_smoke.py)


### [pascal/agents.py](../../pascal/agents.py)

[SOURCE VERIFIED] py · Versioned operator-owned agent definitions and explicit scope grants.

- Entry symbols — seal, unseal, event, template, provider, supported, validate, seed, _save, get, require, _grant, manage, invalidate
- Imports and includes — [assistant.py](../../pascal/assistant.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — base64, cryptography, hmac, json, os, re, time, uuid
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [ai_lab.py](../../pascal/ai_lab.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [dev_state.py](../../pascal/dev_state.py), [durable.py](../../pascal/durable.py), [extensions.py](../../pascal/extensions.py), [infra_state.py](../../pascal/infra_state.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [machines.py](../../pascal/machines.py), [memory.py](../../pascal/memory.py), [orchestration.py](../../pascal/orchestration.py), [projects.py](../../pascal/projects.py), [remote.py](../../pascal/remote.py), [security.py](../../pascal/security.py), [studio.py](../../pascal/studio.py), [worker.py](../../pascal/worker.py), [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_operations.py](../../tests/test_operations.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_studio.py](../../tests/test_studio.py)
- Review for — SQL
- Related checks — [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_operations.py](../../tests/test_operations.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_studio.py](../../tests/test_studio.py)


### [pascal/orchestration.py](../../pascal/orchestration.py)

[SOURCE VERIFIED] py · Persistent local task graphs. Only the interactive coordinator may assign work.

- Entry symbols — _objective, _tasks, _deps, _runs, _safe, approval_info, inspect, suggest, _validate_graph, _assigned, create, _terminal, _aggregate, recover_locked, Coordinator
- Imports and includes — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [memory.py](../../pascal/memory.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — concurrent, contextvars, json, os, pathlib, psutil, re, threading, time, uuid
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [lifecycle.py](../../pascal/lifecycle.py), [memory.py](../../pascal/memory.py), [permissions.py](../../pascal/permissions.py), [studio.py](../../pascal/studio.py), [test_agents.py](../../tests/test_agents.py), [test_studio.py](../../tests/test_studio.py)
- Review for — SQL, concurrency
- Related checks — [test_agents.py](../../tests/test_agents.py), [test_studio.py](../../tests/test_studio.py)


## [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md)


### [pascal/ai_lab.py](../../pascal/ai_lab.py)

[SOURCE VERIFIED] py · Versioned project experiments through PASCAL's provider and retrieval adapters.

- Entry symbols — binding, require, canonical, parse, get, model, validate, render, prepare, target, save, library, open_version, result, receive_stream, exchange, check, search …
- Imports and includes — [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [dev_state.py](../../pascal/dev_state.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [operations.py](../../pascal/operations.py), [permissions.py](../../pascal/permissions.py), [providers.py](../../pascal/providers.py), [retrieval.py](../../pascal/retrieval.py), [store.py](../../pascal/store.py)
- Other import roots — difflib, hashlib, hmac, json, math, psutil, re, time
- Direct consumers — [assistant.py](../../pascal/assistant.py), [cli.py](../../pascal/cli.py), [operations.py](../../pascal/operations.py), [providers.py](../../pascal/providers.py)
- Review for — SQL, write, network
- Related checks — [tests/ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [tests/ai_project_smoke.py](../../tests/ai_project_smoke.py), [tests/test_operations.py](../../tests/test_operations.py)


### [pascal/assistant.py](../../pascal/assistant.py)

[SOURCE VERIFIED] py · Translate prompts and response protocols

- Entry symbols — configure, disconnect, respond, complete, _reply
- Imports and includes — [ai_lab.py](../../pascal/ai_lab.py), [automation.py](../../pascal/automation.py), [engine.py](../../pascal/engine.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — json, keyring, urllib
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [desktop.py](../../pascal/desktop.py), [providers.py](../../pascal/providers.py), [studio.py](../../pascal/studio.py), [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_extensions.py](../../tests/test_extensions.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py), [vault_smoke.py](../../tests/vault_smoke.py)
- Review for — write, vault
- Related checks — [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_extensions.py](../../tests/test_extensions.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py), [vault_smoke.py](../../tests/vault_smoke.py)


### [pascal/providers.py](../../pascal/providers.py)

[SOURCE VERIFIED] py · Maintained provider metadata and discovery for the shared assistant.

- Entry symbols — targets, adapter, catalog, endpoint, http_error, fetch, model_id, describe, identity, secret, accounts, enabled, selected, discover, remove, manage
- Imports and includes — [ai_lab.py](../../pascal/ai_lab.py), [assistant.py](../../pascal/assistant.py), [documents.py](../../pascal/documents.py), [extensions.py](../../pascal/extensions.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — hashlib, http, ipaddress, json, keyring, re, socket, time, urllib
- Direct consumers — [ai_lab.py](../../pascal/ai_lab.py), [assistant.py](../../pascal/assistant.py), [desktop.py](../../pascal/desktop.py), [market.py](../../pascal/market.py), [operations.py](../../pascal/operations.py), [studio.py](../../pascal/studio.py), [test_extensions.py](../../tests/test_extensions.py), [test_studio.py](../../tests/test_studio.py), [vault_smoke.py](../../tests/vault_smoke.py)
- Review for — write, network, vault
- Related checks — [test_extensions.py](../../tests/test_extensions.py), [test_studio.py](../../tests/test_studio.py), [vault_smoke.py](../../tests/vault_smoke.py)


## [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md)


### [pascal/documents.py](../../pascal/documents.py)

[SOURCE VERIFIED] py · Bounded, read-only source validation and structure-aware text extraction.

- Entry symbols — Excluded, clean, options, local_path, web_location, _fetch, page, PageText, docx, extract, sections, chunks, fingerprint, files, ignores, ignored
- Imports and includes — [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — ast, csv, hashlib, html, http, io, ipaddress, json, os, pathlib, pathspec, pypdf, re, socket, ssl, unicodedata, urllib, xml, zipfile
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [embeddings.py](../../pascal/embeddings.py), [infra_core.py](../../pascal/infra_core.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [machines.py](../../pascal/machines.py), [market.py](../../pascal/market.py), [memory.py](../../pascal/memory.py), [orchestration.py](../../pascal/orchestration.py), [providers.py](../../pascal/providers.py), [remote.py](../../pascal/remote.py), [retrieval.py](../../pascal/retrieval.py), [security.py](../../pascal/security.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [security_reports.py](../../pascal/security_reports.py), [studio.py](../../pascal/studio.py), [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py)
- Review for — SQL, write, network, DOM
- Related checks — [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py)


### [pascal/embeddings.py](../../pascal/embeddings.py)

[SOURCE VERIFIED] py · Independent, opt-in compatible /embeddings transport and atomic vector spaces.

- Entry symbols — status, configure, current, batch, policy, _vectors, cosine, build, semantic
- Imports and includes — [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [retrieval.py](../../pascal/retrieval.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — hashlib, json, keyring, math, re, struct, time, urllib
- Direct consumers — [ai_lab.py](../../pascal/ai_lab.py), [cli.py](../../pascal/cli.py), [knowledge.py](../../pascal/knowledge.py), [retrieval.py](../../pascal/retrieval.py)
- Review for — SQL, vault
- Related checks — [tests/test_knowledge.py](../../tests/test_knowledge.py), [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py), [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py)


### [pascal/knowledge.py](../../pascal/knowledge.py)

[SOURCE VERIFIED] py · Owner-managed collections, scope gates, incremental indexing and lifecycle adapters.

- Entry symbols — identifier, owner, _collection, _source, access, grants, save_collection, register, _edit_source, _dashboard, manage, policy, SourceReader, _web, _local, _read, _scan, _publish …
- Imports and includes — [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [memory.py](../../pascal/memory.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — contextvars, json, os, pathlib, time, typing, uuid
- Direct consumers — [ai_lab.py](../../pascal/ai_lab.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [embeddings.py](../../pascal/embeddings.py), [infra_state.py](../../pascal/infra_state.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [memory.py](../../pascal/memory.py), [permissions.py](../../pascal/permissions.py), [security.py](../../pascal/security.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_security.py](../../tests/test_security.py)
- Review for — SQL, DOM
- Related checks — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_security.py](../../tests/test_security.py)


### [pascal/knowledge_schema.py](../../pascal/knowledge_schema.py)

[SOURCE VERIFIED] py · Transactional schema for the local knowledge index and memory.

- Entry symbols — migrate
- Imports and includes — —
- Other import roots — —
- Direct consumers — [store.py](../../pascal/store.py), [test_knowledge.py](../../tests/test_knowledge.py)
- Review for — SQL
- Related checks — [test_knowledge.py](../../tests/test_knowledge.py)


### [pascal/memory.py](../../pascal/memory.py)

[SOURCE VERIFIED] py · Explicit memory creation, review, revisions and scoped deletion.

- Entry symbols — _get, _commit, _conflicts, _save, suggest, manage, review_target, accept
- Imports and includes — [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [orchestration.py](../../pascal/orchestration.py), [store.py](../../pascal/store.py)
- Other import roots — json, time
- Direct consumers — [cli.py](../../pascal/cli.py), [knowledge.py](../../pascal/knowledge.py), [orchestration.py](../../pascal/orchestration.py)
- Review for — SQL
- Related checks — [tests/test_knowledge.py](../../tests/test_knowledge.py), [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py), [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py)


### [pascal/retrieval.py](../../pascal/retrieval.py)

[SOURCE VERIFIED] py · Filtered candidate selection, hybrid ranking, source references and redacted audit.

- Entry symbols — allowed, verify, _query, _find, search, keyword
- Imports and includes — [documents.py](../../pascal/documents.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — json, re, time
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [ai_lab.py](../../pascal/ai_lab.py), [embeddings.py](../../pascal/embeddings.py), [jobs.py](../../pascal/jobs.py)
- Review for — SQL
- Related checks — [tests/test_knowledge.py](../../tests/test_knowledge.py), [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py), [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py)


## [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md)


### [pascal/adapters/node_debug.cjs](../../pascal/adapters/node_debug.cjs)

[SOURCE VERIFIED] cjs · node debug · development workbench

- Entry symbols — post, here, start, read
- Imports and includes — —
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py)


### [pascal/adapters/python_debug.py](../../pascal/adapters/python_debug.py)

[SOURCE VERIFIED] py · Child-side Python debugger. No expression evaluation or network listener.

- Entry symbols — input_loop, value, Debugger
- Imports and includes — —
- Other import roots — bdb, json, os, queue, re, sys, threading
- Direct consumers — —
- Review for — concurrency
- Related checks — [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py)


### [pascal/dev_debug.py](../../pascal/dev_debug.py)

[SOURCE VERIFIED] py · Controls are confined to the live desktop invocation and cannot launch code.

- Entry symbols — inputs, control, debug
- Imports and includes — [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — json, pathlib, re, subprocess, threading, time
- Direct consumers — [desktop.py](../../pascal/desktop.py), [development.py](../../pascal/development.py), [test_development.py](../../tests/test_development.py)
- Review for — SQL, write, process, concurrency
- Related checks — [test_development.py](../../tests/test_development.py)


### [pascal/dev_files.py](../../pascal/dev_files.py)

[SOURCE VERIFIED] py · Bounded source navigation and conflict-aware reviewed edits.

- Entry symbols — language, classify, tree, raw, decode, diagnostics, inspect, search, replacement, save, diff, operation, file
- Imports and includes — [dev_state.py](../../pascal/dev_state.py), [lifecycle.py](../../pascal/lifecycle.py), [projects.py](../../pascal/projects.py)
- Other import roots — ast, codecs, difflib, json, os, pathlib, re, stat, tempfile, tomllib, yaml
- Direct consumers — [dev_debug.py](../../pascal/dev_debug.py), [dev_services.py](../../pascal/dev_services.py), [development.py](../../pascal/development.py), [infra_core.py](../../pascal/infra_core.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_local.py](../../pascal/infra_local.py), [test_development.py](../../tests/test_development.py)
- Review for — write
- Related checks — [test_development.py](../../tests/test_development.py)


### [pascal/dev_process.py](../../pascal/dev_process.py)

[SOURCE VERIFIED] py · Reviewed local build recipes. The shared engine owns lifecycle, policy and history.

- Entry symbols — runtime, discover, args_list, package, executable, plan, target, environment, terminate, spawn, capture, diagnostics, test_results, commit, artifacts, execute, CommandFailure
- Imports and includes — [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — json, os, pathlib, psutil, re, subprocess, threading, time
- Direct consumers — [desktop.py](../../pascal/desktop.py), [dev_debug.py](../../pascal/dev_debug.py), [development.py](../../pascal/development.py), [infrastructure.py](../../pascal/infrastructure.py), [test_development.py](../../tests/test_development.py), [test_operations.py](../../tests/test_operations.py)
- Review for — write, process, concurrency
- Related checks — [test_development.py](../../tests/test_development.py), [test_operations.py](../../tests/test_operations.py)


### [pascal/dev_services.py](../../pascal/dev_services.py)

[SOURCE VERIFIED] py · Reviewed project API templates, credential-bound SQL connections and Git operations.

- Entry symbols — json_object, scrub, api_input, template, request, openapi, database, connection, password_name, credential, remote_sql, statement, query, repo, association, reference, git_args, git …
- Imports and includes — [dev_files.py](../../pascal/dev_files.py), [dev_state.py](../../pascal/dev_state.py), [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [netprobe.py](../../pascal/netprobe.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — json, keyring, pg8000, pymysql, re, ssl, time, urllib, yaml
- Direct consumers — [development.py](../../pascal/development.py), [infra_local.py](../../pascal/infra_local.py), [test_development.py](../../tests/test_development.py)
- Review for — SQL, write, vault, DOM
- Related checks — [test_development.py](../../tests/test_development.py)


### [pascal/dev_state.py](../../pascal/dev_state.py)

[SOURCE VERIFIED] py · Project-scoped configuration and reduced development evidence.

- Entry symbols — project, scope, path, relative, digest, safe, redact, envelope, profiles, get, settings, record, reports, report, history
- Imports and includes — [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — hashlib, json, pathlib, re, socket, time
- Direct consumers — [ai_lab.py](../../pascal/ai_lab.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [development.py](../../pascal/development.py), [extensions.py](../../pascal/extensions.py), [infra_access.py](../../pascal/infra_access.py), [infra_core.py](../../pascal/infra_core.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_kube.py](../../pascal/infra_kube.py), [infra_local.py](../../pascal/infra_local.py), [infra_state.py](../../pascal/infra_state.py), [infrastructure.py](../../pascal/infrastructure.py), [operations.py](../../pascal/operations.py), [presentation.py](../../pascal/presentation.py), [studio.py](../../pascal/studio.py), [test_development.py](../../tests/test_development.py)
- Review for — SQL, network
- Related checks — [test_development.py](../../tests/test_development.py)


### [pascal/development.py](../../pascal/development.py)

[SOURCE VERIFIED] py · Development Workbench registry. All adapters are dispatched by the shared engine.

- Entry symbols — config, profile, home, context, overview, scope_target, policy, recheck, open_file, changes, register
- Imports and includes — [dev_debug.py](../../pascal/dev_debug.py), [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [security.py](../../pascal/security.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — json, os, re, socket
- Direct consumers — [cli.py](../../pascal/cli.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_process.py](../../pascal/dev_process.py), [permissions.py](../../pascal/permissions.py)
- Review for — SQL, network
- Related checks — [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py)


### [pascal/engineering.py](../../pascal/engineering.py)

[SOURCE VERIFIED] py · Project tools registered with the existing PASCAL dispatcher.

- Entry symbols — dependencies, diagnose, tests
- Imports and includes — [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — ast, json, pathlib, tomllib
- Direct consumers — [cli.py](../../pascal/cli.py)
- Review the caller for indirect effects
- Related checks — [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py)


### [pascal/host.py](../../pascal/host.py)

[SOURCE VERIFIED] py · Implement local system, Git, database and container tools

- Entry symbols — command, dependencies, install_dependency, metrics, system_info, processes, interfaces, listeners, localapi, routes, env, list_files, file_hash, _stream, file_info, copy_file, git, git_status …
- Imports and includes — [__init__.py](../../pascal/__init__.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — base64, hashlib, http, json, os, pathlib, platform, psutil, re, shutil, socket, sqlite3, subprocess, sys, tempfile, threading, time, winreg
- Direct consumers — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [dev_services.py](../../pascal/dev_services.py), [development.py](../../pascal/development.py), [infra_core.py](../../pascal/infra_core.py), [netobserve.py](../../pascal/netobserve.py), [security_checks.py](../../pascal/security_checks.py), [worker.py](../../pascal/worker.py), [test_development.py](../../tests/test_development.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [test_workstation.py](../../tests/test_workstation.py)
- Review for — SQL, process, network, concurrency
- Related checks — [test_development.py](../../tests/test_development.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [test_workstation.py](../../tests/test_workstation.py)


## [12 Network Laboratory](12-NETWORK-LABORATORY.md)


### [pascal/lab.py](../../pascal/lab.py)

[SOURCE VERIFIED] py · Network Laboratory registry, scoped evidence and explicit knowledge publication.

- Entry symbols — read, destination, policy, retain, perform, register, history, report, publish, index_snapshot
- Imports and includes — [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [netobserve.py](../../pascal/netobserve.py), [netprobe.py](../../pascal/netprobe.py), [packets.py](../../pascal/packets.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — ipaddress, json, os, socket, time
- Direct consumers — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [infra_state.py](../../pascal/infra_state.py), [permissions.py](../../pascal/permissions.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py)
- Review for — SQL, network
- Related checks — [tests/test_laboratory.py](../../tests/test_laboratory.py), [tests/laboratory_smoke.py](../../tests/laboratory_smoke.py), [tests/lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py)


### [pascal/netobserve.py](../../pascal/netobserve.py)

[SOURCE VERIFIED] py · Local, passive network observations. No route writes, probes or scans.

- Entry symbols — native, kind, address, adapters, interfaces, _sample, subnet, sockets, parse_routes, routes, local_network, neighbors, wifi_fields, wifi, topology
- Imports and includes — [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py)
- Other import roots — ipaddress, os, pathlib, psutil, re, socket, sys, time
- Direct consumers — [jobs.py](../../pascal/jobs.py), [lab.py](../../pascal/lab.py), [netprobe.py](../../pascal/netprobe.py), [packets.py](../../pascal/packets.py), [test_laboratory.py](../../tests/test_laboratory.py)
- Review for — network
- Related checks — [test_laboratory.py](../../tests/test_laboratory.py)


### [pascal/netprobe.py](../../pascal/netprobe.py)

[SOURCE VERIFIED] py · Single-target probes for the workstation. No redirects or TLS verification overrides.

- Entry symbols — number, hostname, origin, resolvers, lookup, cert_info, negotiated, tls, request, bandwidth, ping
- Imports and includes — [lifecycle.py](../../pascal/lifecycle.py), [netobserve.py](../../pascal/netobserve.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — cryptography, dns, http, ipaddress, json, os, re, socket, ssl, statistics, time, urllib
- Direct consumers — [dev_services.py](../../pascal/dev_services.py), [infra_access.py](../../pascal/infra_access.py), [lab.py](../../pascal/lab.py), [security_checks.py](../../pascal/security_checks.py), [security_crypto.py](../../pascal/security_crypto.py), [test_laboratory.py](../../tests/test_laboratory.py)
- Review for — network
- Related checks — [test_laboratory.py](../../tests/test_laboratory.py)


### [pascal/packets.py](../../pascal/packets.py)

[SOURCE VERIFIED] py · Opt-in Windows Npcap metadata capture. No payload storage or transmit API.

- Entry symbols — available, decode, pcap, Header, Program, Reader, control, capture
- Imports and includes — [lifecycle.py](../../pascal/lifecycle.py), [netobserve.py](../../pascal/netobserve.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — base64, ctypes, ipaddress, os, pathlib, struct, threading, time, uuid
- Direct consumers — [desktop.py](../../pascal/desktop.py), [lab.py](../../pascal/lab.py), [test_laboratory.py](../../tests/test_laboratory.py)
- Review for — concurrency
- Related checks — [test_laboratory.py](../../tests/test_laboratory.py)


## [13 Security Laboratory](13-SECURITY-LABORATORY.md)


### [pascal/security.py](../../pascal/security.py)

[SOURCE VERIFIED] py · Scoped security assessments, evidence and operator decisions on the standard engine.

- Entry symbols — scope, envelope, read, decision, approved, selected, prefix, policy, save, perform, register, history, report, status, verify, record_decision, publish, changes …
- Imports and includes — [__init__.py](../../pascal/__init__.py), [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [security_checks.py](../../pascal/security_checks.py), [security_crypto.py](../../pascal/security_crypto.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [security_reports.py](../../pascal/security_reports.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — hashlib, json, socket, time, uuid
- Direct consumers — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [development.py](../../pascal/development.py), [permissions.py](../../pascal/permissions.py), [security_reports.py](../../pascal/security_reports.py), [test_security.py](../../tests/test_security.py)
- Review for — SQL, network
- Related checks — [test_security.py](../../tests/test_security.py)


### [pascal/security_checks.py](../../pascal/security_checks.py)

[SOURCE VERIFIED] py · One authorized HEAD response, passive Phase 7 correlation and local baseline checks.

- Entry symbols — site, tls, web, sources, network_scope, network, windows, audit
- Imports and includes — [host.py](../../pascal/host.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [netprobe.py](../../pascal/netprobe.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — datetime, hashlib, json, os, pathlib, re, socket, ssl, subprocess, threading, urllib
- Direct consumers — [security.py](../../pascal/security.py), [test_security.py](../../tests/test_security.py)
- Review for — SQL, write, process, network, concurrency
- Related checks — [test_security.py](../../tests/test_security.py)


### [pascal/security_crypto.py](../../pascal/security_crypto.py)

[SOURCE VERIFIED] py · Local cryptographic inspections. User input and derived material stay in live results.

- Entry symbols — public, verify, crypto, decode, unique, jwt, authentication
- Imports and includes — [netprobe.py](../../pascal/netprobe.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — base64, binascii, cryptography, datetime, hmac, json, re, time
- Direct consumers — [security.py](../../pascal/security.py)
- Review for — write
- Related checks — [tests/test_security.py](../../tests/test_security.py), [tests/test_security_review.py](../../tests/test_security_review.py), [tests/security_review_smoke.py](../../tests/security_review_smoke.py)


### [pascal/security_dependencies.py](../../pascal/security_dependencies.py)

[SOURCE VERIFIED] py · Static manifest inventory and explicitly selected package advisories. No install hooks.

- Entry symbols — valid_name, number, validate, check, assess, query, osv, parse, baselines, dependencies
- Imports and includes — [documents.py](../../pascal/documents.py), [lifecycle.py](../../pascal/lifecycle.py), [projects.py](../../pascal/projects.py), [security_files.py](../../pascal/security_files.py), [store.py](../../pascal/store.py)
- Other import roots — hashlib, http, json, re, time, tomllib, xml
- Direct consumers — [security.py](../../pascal/security.py), [test_security.py](../../tests/test_security.py)
- Review for — network
- Related checks — [test_security.py](../../tests/test_security.py)


### [pascal/security_files.py](../../pascal/security_files.py)

[SOURCE VERIFIED] py · Bounded static analysis of an explicitly selected local file or flat directory.

- Entry symbols — local, identity, selection, snapshot, acquire, executable, timeline, analyze
- Imports and includes — [documents.py](../../pascal/documents.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — ctypes, hashlib, hmac, os, pathlib, re, stat, struct, time
- Direct consumers — [security.py](../../pascal/security.py), [security_dependencies.py](../../pascal/security_dependencies.py), [test_security.py](../../tests/test_security.py)
- Review for — SQL, DOM
- Related checks — [test_security.py](../../tests/test_security.py)


### [pascal/security_reports.py](../../pascal/security_reports.py)

[SOURCE VERIFIED] py · Local, operator-approved reports over existing authenticated laboratory evidence.

- Entry symbols — utc, fingerprint, validate, safe_label, snapshot, pdf, render, download, save_new
- Imports and includes — [documents.py](../../pascal/documents.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [security.py](../../pascal/security.py), [store.py](../../pascal/store.py)
- Other import roots — base64, datetime, hashlib, io, json, pathlib, re, reportlab
- Direct consumers — [desktop.py](../../pascal/desktop.py), [permissions.py](../../pascal/permissions.py), [security.py](../../pascal/security.py), [test_security_review.py](../../tests/test_security_review.py)
- Review for — SQL, write
- Related checks — [test_security_review.py](../../tests/test_security_review.py)


## [14 Infrastructure Workspace](14-INFRASTRUCTURE-WORKSPACE.md)


### [pascal/infra_access.py](../../pascal/infra_access.py)

[SOURCE VERIFIED] py · Strict SSH agent references and projection of Phase 6 capabilities.

- Entry symbols — workers, config, bind, connection, run
- Imports and includes — [dev_state.py](../../pascal/dev_state.py), [infra_core.py](../../pascal/infra_core.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [netprobe.py](../../pascal/netprobe.py), [store.py](../../pascal/store.py)
- Other import roots — contextlib, paramiko, socket, stat
- Direct consumers — [infrastructure.py](../../pascal/infrastructure.py)
- Review for — SQL, write, network
- Related checks — [tests/test_infrastructure.py](../../tests/test_infrastructure.py), [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py)


### [pascal/infra_cloud.py](../../pascal/infra_cloud.py)

[SOURCE VERIFIED] py · AWS profile adapter. An exact account check precedes all regional service calls.

- Entry symbols — config, bind, session, run, operation
- Imports and includes — [infra_core.py](../../pascal/infra_core.py), [lifecycle.py](../../pascal/lifecycle.py)
- Other import roots — boto3, botocore, datetime, pathlib, re
- Direct consumers — [infrastructure.py](../../pascal/infrastructure.py), [infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py)
- Review the caller for indirect effects
- Related checks — [infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py)


### [pascal/infra_core.py](../../pascal/infra_core.py)

[SOURCE VERIFIED] py · Shared types and bounded, non-shell plumbing for Infrastructure Workspace adapters.

- Entry symbols — Issue, require, match, digest, unique, parse, sensitive, logs, clean, pick, executable, Bound
- Imports and includes — [dev_files.py](../../pascal/dev_files.py), [dev_state.py](../../pascal/dev_state.py), [documents.py](../../pascal/documents.py), [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py)
- Other import roots — dataclasses, json, os, pathlib, re, shutil
- Direct consumers — [infra_access.py](../../pascal/infra_access.py), [infra_cloud.py](../../pascal/infra_cloud.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_kube.py](../../pascal/infra_kube.py), [infra_local.py](../../pascal/infra_local.py), [infra_state.py](../../pascal/infra_state.py), [infrastructure.py](../../pascal/infrastructure.py), [infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py)
- Review the caller for indirect effects
- Related checks — [infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py)


### [pascal/infra_docker.py](../../pascal/infra_docker.py)

[SOURCE VERIFIED] py · Docker CLI adapter. Pin the local engine, artifact bytes and resource identity.

- Entry symbols — config, context, compose, bind, rows, call, listing, details, staged, compose_run, run
- Imports and includes — [dev_files.py](../../pascal/dev_files.py), [dev_state.py](../../pascal/dev_state.py), [infra_core.py](../../pascal/infra_core.py), [infra_local.py](../../pascal/infra_local.py), [lifecycle.py](../../pascal/lifecycle.py)
- Other import roots — json, os, pathlib, tempfile
- Direct consumers — [infrastructure.py](../../pascal/infrastructure.py), [test_infrastructure.py](../../tests/test_infrastructure.py)
- Review for — write, DOM
- Related checks — [test_infrastructure.py](../../tests/test_infrastructure.py)


### [pascal/infra_kube.py](../../pascal/infra_kube.py)

[SOURCE VERIFIED] py · kubectl adapter. No global context switches, executable authentication or raw Secret output.

- Entry symbols — kubeconfig, contexts, select, config, manifest, walk, bind, call, summary, get, submit_manifest, review, run
- Imports and includes — [dev_state.py](../../pascal/dev_state.py), [infra_core.py](../../pascal/infra_core.py), [infra_local.py](../../pascal/infra_local.py)
- Other import roots — json, pathlib, tempfile, urllib
- Direct consumers — [infrastructure.py](../../pascal/infrastructure.py), [test_infrastructure.py](../../tests/test_infrastructure.py)
- Review for — write
- Related checks — [test_infrastructure.py](../../tests/test_infrastructure.py)


### [pascal/infra_local.py](../../pascal/infra_local.py)

[SOURCE VERIFIED] py · Machine snapshots, bounded project configuration and database diagnostics.

- Entry symbols — config, yaml_docs, diff, validate, bind, inventory, database, run
- Imports and includes — [dev_files.py](../../pascal/dev_files.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [infra_core.py](../../pascal/infra_core.py), [lifecycle.py](../../pascal/lifecycle.py), [store.py](../../pascal/store.py)
- Other import roots — configparser, difflib, os, pathlib, platform, psutil, re, shutil, sqlite3, time, tomllib, yaml
- Direct consumers — [infra_docker.py](../../pascal/infra_docker.py), [infra_kube.py](../../pascal/infra_kube.py), [infrastructure.py](../../pascal/infrastructure.py), [test_infrastructure.py](../../tests/test_infrastructure.py)
- Review for — SQL, write
- Related checks — [test_infrastructure.py](../../tests/test_infrastructure.py)


### [pascal/infra_state.py](../../pascal/infra_state.py)

[SOURCE VERIFIED] py · Scoped profile generations and single-use, sealed infrastructure evidence.

- Entry symbols — envelope, profiles, profile, active, settings, decode, read, public, summary, history, save, plan, consume, destination, publish
- Imports and includes — [agents.py](../../pascal/agents.py), [dev_state.py](../../pascal/dev_state.py), [infra_core.py](../../pascal/infra_core.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — json, time, uuid
- Direct consumers — [infrastructure.py](../../pascal/infrastructure.py)
- Review for — SQL, write
- Related checks — [tests/test_infrastructure.py](../../tests/test_infrastructure.py), [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py)


### [pascal/infrastructure.py](../../pascal/infrastructure.py)

[SOURCE VERIFIED] py · Infrastructure Workspace tools registered with the shared PASCAL execution engine.

- Entry symbols — catalog, home, registration, bind, impact, target, binding, prepare, scope, policy, inverse, Unconfirmed, perform, invoke, register
- Imports and includes — [dev_process.py](../../pascal/dev_process.py), [dev_state.py](../../pascal/dev_state.py), [engine.py](../../pascal/engine.py), [infra_access.py](../../pascal/infra_access.py), [infra_cloud.py](../../pascal/infra_cloud.py), [infra_core.py](../../pascal/infra_core.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_kube.py](../../pascal/infra_kube.py), [infra_local.py](../../pascal/infra_local.py), [infra_state.py](../../pascal/infra_state.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py), [toolkit.py](../../pascal/toolkit.py)
- Other import roots — importlib, json, subprocess, time
- Direct consumers — [cli.py](../../pascal/cli.py), [permissions.py](../../pascal/permissions.py)
- Review for — SQL, process
- Related checks — [tests/test_infrastructure.py](../../tests/test_infrastructure.py), [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py)


## [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md)


### [pascal/durable.py](../../pascal/durable.py)

[SOURCE VERIFIED] py · Durable v1 HTTP adapter. All workflow state and retries belong to the service.

- Entry symbols — definition, request, health, publish, receipt, verify_run, read, timeline, control
- Imports and includes — [agents.py](../../pascal/agents.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — http, json, re, time, uuid
- Direct consumers — [cli.py](../../pascal/cli.py), [studio.py](../../pascal/studio.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_studio.py](../../tests/test_studio.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py)
- Review for — SQL, network
- Related checks — [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_studio.py](../../tests/test_studio.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py)


### [pascal/studio.py](../../pascal/studio.py)

[SOURCE VERIFIED] py · Studio compiles to the existing supervised coordinator or Durable v1.

- Entry symbols — choices, key, load, save, runner, attach, authorize, clean, compile_graph, validate, start, resolve, approval, result, perform, cursor, schedule, tick …
- Imports and includes — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [dev_state.py](../../pascal/dev_state.py), [documents.py](../../pascal/documents.py), [durable.py](../../pascal/durable.py), [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [lifecycle.py](../../pascal/lifecycle.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [store.py](../../pascal/store.py)
- Other import roots — json, logging, re, time, uuid
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [durable.py](../../pascal/durable.py), [orchestration.py](../../pascal/orchestration.py), [presentation.py](../../pascal/presentation.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [test_studio.py](../../tests/test_studio.py)
- Review for — SQL
- Related checks — [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [test_studio.py](../../tests/test_studio.py)


## [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md)


### [pascal/extensions.py](../../pascal/extensions.py)

[SOURCE VERIFIED] py · Scoped plugin services. Extension packages are data, never Python imports.

- Entry symbols — guard, read, save, event, active, check_dependencies, live, active_tools, binding, specs, resolve, delegated, lookup, available_providers, provider, catalog, trace, authorize …
- Imports and includes — [__init__.py](../../pascal/__init__.py), [agents.py](../../pascal/agents.py), [dev_state.py](../../pascal/dev_state.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [market.py](../../pascal/market.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [__init__.py](../../pascal_sdk/__init__.py)
- Other import roots — dataclasses, json, re, sys, time, uuid
- Direct consumers — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [operations.py](../../pascal/operations.py), [permissions.py](../../pascal/permissions.py), [providers.py](../../pascal/providers.py), [studio.py](../../pascal/studio.py), [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_extensions.py](../../tests/test_extensions.py)
- Review for — SQL
- Related checks — [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_extensions.py](../../tests/test_extensions.py)


### [pascal/market.py](../../pascal/market.py)

[SOURCE VERIFIED] py · Bounded JSON repository transport and verification. No executable archives.

- Entry symbols — check, label, details, source, local, fetch, unpack
- Imports and includes — [__init__.py](../../pascal/__init__.py), [documents.py](../../pascal/documents.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [store.py](../../pascal/store.py), [__init__.py](../../pascal_sdk/__init__.py), [starters.py](../../pascal_sdk/starters.py)
- Other import roots — pathlib, re, urllib
- Direct consumers — [extensions.py](../../pascal/extensions.py), [operations.py](../../pascal/operations.py), [test_extensions.py](../../tests/test_extensions.py)
- Review the caller for indirect effects
- Related checks — [test_extensions.py](../../tests/test_extensions.py)


### [pascal_sdk/__init__.py](../../pascal_sdk/__init__.py)

[SOURCE VERIFIED] py · PASCAL SDK 1. Build data-only extension packages with Python.

- Entry symbols — require, canonical, digest, loads, fields, plain, key, version, compatible, https, array, settings, package_id, tool_permissions, required, verify, sign, validate …
- Imports and includes — —
- Other import roots — base64, copy, cryptography, hashlib, json, re, urllib
- Direct consumers — [plugin_sdk.py](../../packaging/plugin_sdk.py), [extensions.py](../../pascal/extensions.py), [market.py](../../pascal/market.py), [__main__.py](../../pascal_sdk/__main__.py), [author_example.py](../../pascal_sdk/author_example.py), [starters.py](../../pascal_sdk/starters.py), [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [verify_distribution.py](../../tests/verify_distribution.py)
- Review for — write
- Related checks — [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [verify_distribution.py](../../tests/verify_distribution.py)


### [pascal_sdk/__main__.py](../../pascal_sdk/__main__.py)

[SOURCE VERIFIED] py · Offline SDK commands. Private key material never enters the package.

- Entry symbols — write, main
- Imports and includes — [__init__.py](../../pascal_sdk/__init__.py), [starters.py](../../pascal_sdk/starters.py)
- Other import roots — argparse, cryptography, getpass, json, pathlib, subprocess, sys
- Direct consumers — [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py)
- Review for — write, process
- Related checks — [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py)


### [pascal_sdk/author_example.py](../../pascal_sdk/author_example.py)

[SOURCE VERIFIED] py · Run as python -m pascal_sdk.author_example from an installed SDK.

- Entry symbols — example
- Imports and includes — [__init__.py](../../pascal_sdk/__init__.py)
- Other import roots — pathlib
- Direct consumers — —
- Review for — write
- Related checks — [tests/test_extensions.py](../../tests/test_extensions.py), [tests/extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [tests/extension_smoke.py](../../tests/extension_smoke.py)


### [pascal_sdk/starters.py](../../pascal_sdk/starters.py)

[SOURCE VERIFIED] py · Working examples used in the SDK and the offline repository.

- Entry symbols — starters
- Imports and includes — [__init__.py](../../pascal_sdk/__init__.py)
- Other import roots — —
- Direct consumers — [plugin_sdk.py](../../packaging/plugin_sdk.py), [market.py](../../pascal/market.py), [__main__.py](../../pascal_sdk/__main__.py), [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [verify_distribution.py](../../tests/verify_distribution.py)
- Review for — DOM
- Related checks — [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [verify_distribution.py](../../tests/verify_distribution.py)


## [17 Remote Workers](17-REMOTE-WORKERS.md)


### [pascal/machines.py](../../pascal/machines.py)

[SOURCE VERIFIED] py · Operator enrollment, machine profiles and the scope gates shared by dispatch and transport.

- Entry symbols — audit, safe, machine, config, status, expire, enroll, ticket, retire, approve, group, permits, supports, select, operations, info, manage, requests …
- Imports and includes — [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [transport.py](../../pascal/transport.py), [trust.py](../../pascal/trust.py)
- Other import roots — json, re, secrets, threading, time, uuid
- Direct consumers — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [infra_access.py](../../pascal/infra_access.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [presentation.py](../../pascal/presentation.py), [remote.py](../../pascal/remote.py), [transport.py](../../pascal/transport.py), [worker.py](../../pascal/worker.py), [test_development.py](../../tests/test_development.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py)
- Review for — SQL, concurrency
- Related checks — [test_development.py](../../tests/test_development.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py)


### [pascal/remote.py](../../pascal/remote.py)

[SOURCE VERIFIED] py · Reviewed remote actions and delivery evidence attached to existing lifecycle runs.

- Entry symbols — Unknown, sample, arguments, normalize, target, policy, dispatch, record, wait, authorized, evidence, report, settle, recover, deliver
- Imports and includes — [agents.py](../../pascal/agents.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [trust.py](../../pascal/trust.py)
- Other import roots — pathlib, psutil, re, time
- Direct consumers — [cli.py](../../pascal/cli.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [transport.py](../../pascal/transport.py), [worker.py](../../pascal/worker.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py)
- Review for — SQL
- Related checks — [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py)


### [pascal/remote_schema.py](../../pascal/remote_schema.py)

[SOURCE VERIFIED] py · Machine and transport state. SQLite still owns the shared run timeline.

- Entry symbols — migrate
- Imports and includes — —
- Other import roots — —
- Direct consumers — [store.py](../../pascal/store.py), [test_remote.py](../../tests/test_remote.py)
- Review for — SQL
- Related checks — [test_remote.py](../../tests/test_remote.py)


### [pascal/transport.py](../../pascal/transport.py)

[SOURCE VERIFIED] py · Bounded, worker-initiated TLS exchanges. No desktop RPC or shell listener.

- Entry symbols — receive, send, request, capabilities, poll, Channel, Listener, Controller
- Imports and includes — [__init__.py](../../pascal/__init__.py), [engine.py](../../pascal/engine.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [remote.py](../../pascal/remote.py), [store.py](../../pascal/store.py), [trust.py](../../pascal/trust.py)
- Other import roots — cryptography, json, socket, socketserver, ssl, struct, threading, time
- Direct consumers — [desktop.py](../../pascal/desktop.py), [machines.py](../../pascal/machines.py), [worker.py](../../pascal/worker.py), [test_remote.py](../../tests/test_remote.py)
- Review for — SQL, network, concurrency
- Related checks — [test_remote.py](../../tests/test_remote.py)


### [pascal/trust.py](../../pascal/trust.py)

[SOURCE VERIFIED] py · Local ECDSA identities. Only public certificates cross the network.

- Entry symbols — guard, ident, host, sha, public, fingerprint, load, _protect, folder, _write, newkey, paths, secret, chain, name, csr, validate, issue …
- Imports and includes — [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — base64, cryptography, ctypes, datetime, hashlib, ipaddress, os, re, secrets, ssl, uuid
- Direct consumers — [machines.py](../../pascal/machines.py), [remote.py](../../pascal/remote.py), [transport.py](../../pascal/transport.py), [worker.py](../../pascal/worker.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py)
- Review for — SQL, write
- Related checks — [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py)


### [pascal/worker.py](../../pascal/worker.py)

[SOURCE VERIFIED] py · Headless outbound worker. All tasks execute through engine.execute_prepared.

- Entry symbols — read, save, enrollment, finish, mapping, unmap, grant, rights, check, validate, policy, state, recover, health, receipt, Worker, lock, command …
- Imports and includes — [__init__.py](../../pascal/__init__.py), [agents.py](../../pascal/agents.py), [engine.py](../../pascal/engine.py), [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [remote.py](../../pascal/remote.py), [store.py](../../pascal/store.py), [transport.py](../../pascal/transport.py), [trust.py](../../pascal/trust.py)
- Other import roots — argparse, fcntl, getpass, json, msvcrt, os, pathlib, platform, psutil, shutil, signal, socket, ssl, sys, threading, time, uuid
- Direct consumers — [worker_entry.py](../../packaging/worker_entry.py), [permissions.py](../../pascal/permissions.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py)
- Review for — SQL, write, network, concurrency
- Related checks — [test_laboratory.py](../../tests/test_laboratory.py), [test_remote.py](../../tests/test_remote.py)


## [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md)


### [pascal/operations.py](../../pascal/operations.py)

[SOURCE VERIFIED] py · Operations projections. No exception bodies, user inputs, provider payloads or paths.

- Entry symbols — policy, config, save, evidence, prune, healthcheck, sample, tick, environment, logs, diagnoses, incidents, save_incident, platform, performance, policy_check, snapshot, inspect …
- Imports and includes — [ai_lab.py](../../pascal/ai_lab.py), [dev_state.py](../../pascal/dev_state.py), [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [machines.py](../../pascal/machines.py), [market.py](../../pascal/market.py), [permissions.py](../../pascal/permissions.py), [providers.py](../../pascal/providers.py), [snapshots.py](../../pascal/snapshots.py), [store.py](../../pascal/store.py)
- Other import roots — hmac, importlib, json, os, psutil, re, shutil, sqlite3, sys, time, uuid
- Direct consumers — [ai_lab.py](../../pascal/ai_lab.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [permissions.py](../../pascal/permissions.py), [test_operations.py](../../tests/test_operations.py)
- Review for — SQL
- Related checks — [test_operations.py](../../tests/test_operations.py)


### [pascal/snapshots.py](../../pascal/snapshots.py)

[SOURCE VERIFIED] py · Local encrypted SQLite snapshots. No arbitrary input/output paths or live replacement.

- Entry symbols — folder, write, cipher, inventory, make, unpack, preview, restore
- Imports and includes — [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — contextlib, cryptography, hashlib, os, re, sqlite3, uuid
- Direct consumers — [operations.py](../../pascal/operations.py), [store.py](../../pascal/store.py), [operations_upgrade.py](../../tests/operations_upgrade.py), [test_operations.py](../../tests/test_operations.py)
- Review for — SQL, write
- Related checks — [operations_upgrade.py](../../tests/operations_upgrade.py), [test_operations.py](../../tests/test_operations.py)


## [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md)


### [pascal/store.py](../../pascal/store.py)

[SOURCE VERIFIED] py · Resolve profile, upgrade tables and manage documents

- Entry symbols — data_dir, db, initialize, _operations, _extend, _add_agents, _add_projects, _add_lifecycle, _create_core, _add_approvals, profile, update_profile, save, check_scope, items, remove, prefs, record …
- Imports and includes — [knowledge_schema.py](../../pascal/knowledge_schema.py), [lifecycle.py](../../pascal/lifecycle.py), [projects.py](../../pascal/projects.py), [remote_schema.py](../../pascal/remote_schema.py), [snapshots.py](../../pascal/snapshots.py)
- Other import roots — contextlib, contextvars, json, os, pathlib, sqlite3, sys, time
- Direct consumers — [agent_runtime.py](../../pascal/agent_runtime.py), [agents.py](../../pascal/agents.py), [ai_lab.py](../../pascal/ai_lab.py), [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [development.py](../../pascal/development.py), [documents.py](../../pascal/documents.py), [durable.py](../../pascal/durable.py), [embeddings.py](../../pascal/embeddings.py), [engine.py](../../pascal/engine.py), [engineering.py](../../pascal/engineering.py), [extensions.py](../../pascal/extensions.py), [host.py](../../pascal/host.py), [infra_access.py](../../pascal/infra_access.py), [infra_local.py](../../pascal/infra_local.py), [infra_state.py](../../pascal/infra_state.py), [infrastructure.py](../../pascal/infrastructure.py), [jobs.py](../../pascal/jobs.py), [knowledge.py](../../pascal/knowledge.py), [lab.py](../../pascal/lab.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [market.py](../../pascal/market.py), [memory.py](../../pascal/memory.py), [operations.py](../../pascal/operations.py), [orchestration.py](../../pascal/orchestration.py), [packets.py](../../pascal/packets.py), [permissions.py](../../pascal/permissions.py), [presentation.py](../../pascal/presentation.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [remote.py](../../pascal/remote.py), [retrieval.py](../../pascal/retrieval.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [security_reports.py](../../pascal/security_reports.py), [snapshots.py](../../pascal/snapshots.py), [studio.py](../../pascal/studio.py), [transport.py](../../pascal/transport.py), [trust.py](../../pascal/trust.py), [worker.py](../../pascal/worker.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [security_distribution_smoke.py](../../tests/security_distribution_smoke.py), [security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_operations.py](../../tests/test_operations.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py), [vault_smoke.py](../../tests/vault_smoke.py)
- Review for — SQL
- Related checks — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [security_distribution_smoke.py](../../tests/security_distribution_smoke.py), [security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_operations.py](../../tests/test_operations.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py), [vault_smoke.py](../../tests/vault_smoke.py)


## [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md)


### [pascal/presentation.py](../../pascal/presentation.py)

[SOURCE VERIFIED] py · Read-only desktop projections and visual preferences. No execution authority.

- Entry symbols — preferences, update, _pins_key, _read_pins, pins, unavailable, overview, sdk_manual
- Imports and includes — [dev_state.py](../../pascal/dev_state.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — json, pathlib, platform, sys
- Direct consumers — [desktop.py](../../pascal/desktop.py), [test_presentation.py](../../tests/test_presentation.py)
- Review for — SQL, DOM
- Related checks — [test_presentation.py](../../tests/test_presentation.py)


### [pascal/ui/agents.js](../../pascal/ui/agents.js)

[SOURCE VERIFIED] js · Render agents workspace and controls

- Entry symbols — agentRPC, graphRPC, scopeLabel, agentButton, agentClick, agentChecks, checkedTools, agentPicker, managerPage, refresh, grant, agentBuilder, config, agentTaskForm, allowed, tools, args, monitorPage …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/app.js](../../pascal/ui/app.js)

[SOURCE VERIFIED] js · Own desktop client state and RPC

- Entry symbols — esc, pretty, sizeGb, timeOf, mark, parentOf, rpc, collectRun, api, requestDesktop, status, btn, goBtn, panel, heading, facts, gridTable, resultView …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/development.css](../../pascal/ui/development.css)

[SOURCE VERIFIED] css · Render development workspace and controls

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/development.js](../../pascal/ui/development.js)

[SOURCE VERIFIED] js · Render development workspace and controls

- Entry symbols — clearWorkspaceCache, devPage, view, b, note, box, grid, run, config, pref, dirty, notify, result, diagnostics, report, controls, execute, fromTool …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, network, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/extensions.css](../../pascal/ui/extensions.css)

[SOURCE VERIFIED] css · Render extensions workspace and controls

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/extensions.js](../../pascal/ui/extensions.js)

[SOURCE VERIFIED] js · Render extensions workspace and controls

- Entry symbols — syncExtensionNav, extensionPanel, extensionPage, remember, message, load, change, toolbar, sorted, newer, collection, details, sources, workbench, body, draw, browse, command
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/guide.js](../../pascal/ui/guide.js)

[SOURCE VERIFIED] js · Present guided setup

- Entry symbols — contextHelp, showHelp, guidePage, select, filter
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — network, DOM
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/icons.js](../../pascal/ui/icons.js)

[SOURCE VERIFIED] js · Render icon families

- Entry symbols — icon
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/index.html](../../pascal/ui/index.html)

[SOURCE VERIFIED] html · Declare shell and asset order

- Entry symbols — —
- Imports and includes — [agents.js](../../pascal/ui/agents.js), [app.js](../../pascal/ui/app.js), [development.css](../../pascal/ui/development.css), [development.js](../../pascal/ui/development.js), [extensions.css](../../pascal/ui/extensions.css), [extensions.js](../../pascal/ui/extensions.js), [guide.js](../../pascal/ui/guide.js), [icons.js](../../pascal/ui/icons.js), [infrastructure.css](../../pascal/ui/infrastructure.css), [infrastructure.js](../../pascal/ui/infrastructure.js), [intelligence.js](../../pascal/ui/intelligence.js), [interface.css](../../pascal/ui/interface.css), [interface.js](../../pascal/ui/interface.js), [knowledge.js](../../pascal/ui/knowledge.js), [laboratory.js](../../pascal/ui/laboratory.js), [machines.js](../../pascal/ui/machines.js), [mark.svg](../../pascal/ui/mark.svg), [overview.js](../../pascal/ui/overview.js), [projects.js](../../pascal/ui/projects.js), [providers.js](../../pascal/ui/providers.js), [security.js](../../pascal/ui/security.js), [studio.css](../../pascal/ui/studio.css), [studio.js](../../pascal/ui/studio.js), [workspaces.js](../../pascal/ui/workspaces.js), [workstation.css](../../pascal/ui/workstation.css)
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/infrastructure.css](../../pascal/ui/infrastructure.css)

[SOURCE VERIFIED] css · Render infrastructure workspace and controls

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/infrastructure.js](../../pascal/ui/infrastructure.js)

[SOURCE VERIFIED] js · Render infrastructure workspace and controls

- Entry symbols — infrastructurePage, q, button, box, note, bar, fields, code, named, table, moduleFor, chosen, dirty, err, observe, run, reload, task …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/intelligence.js](../../pascal/ui/intelligence.js)

[SOURCE VERIFIED] js · Display AI engineering and operational controls

- Entry symbols — intelligenceButton, intelRun, intelPanel, intelBar, intelDetails, intelFrame, find, safe, show, operationsPage, stop, poll, update, summary, healthTable, renderOps, bundle, filter …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/interface.css](../../pascal/ui/interface.css)

[SOURCE VERIFIED] css · Apply layout preferences and keyboard navigation

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/interface.js](../../pascal/ui/interface.js)

[SOURCE VERIFIED] js · Apply layout preferences and keyboard navigation

- Entry symbols — advanced, modern, groupPages, resetTree, sideLink, drawTree, navigate, standardView, rightDock, updatePins, pinButton, togglePin, pinSettings, preferenceFields, pick, flag, preferenceEditor, recentTools …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/knowledge.js](../../pascal/ui/knowledge.js)

[SOURCE VERIFIED] js · Render knowledge workspace and controls

- Entry symbols — knowledgeRPC, knowledgeRun, kbDate, kbButton, kbActions, kbBlock, kbSelect, kbCheck, kbForm, knowledgePage, owners, shares, grants, refresh, collections, sourceCard, sources, memories …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/laboratory.js](../../pascal/ui/laboratory.js)

[SOURCE VERIFIED] js · Render laboratory workspace and controls

- Entry symbols — labPage, button, run, machine, remember, placeholder, error, nav, picker, home, workerView, formFor, render, drawReports, applyFilter, graph, node, show …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/machines.js](../../pascal/ui/machines.js)

[SOURCE VERIFIED] js · Render machines workspace and controls

- Entry symbols — machinesRPC, machineButton, machinePage, until, controller, enrollment, health, card, workers, groups, executions, layout, reload, change, fields, display, refresh
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — network, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/mark.svg](../../pascal/ui/mark.svg)

[SOURCE VERIFIED] svg · Render mark workspace and controls

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/overview.js](../../pascal/ui/overview.js)

[SOURCE VERIFIED] js · Render workstation overview

- Entry symbols — meters, renderLaunchers, renderActivity, stampOf, syncHome, home
- Imports and includes — [workstation.svg](../../pascal/ui/workstation.svg)
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/projects.js](../../pascal/ui/projects.js)

[SOURCE VERIFIED] js · Render projects workspace and controls

- Entry symbols — projectAction, switchProject, projectCommand, projectPage, loadProjects, engineeringPage, launch, projectSettings, flag, projectKeys
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — network, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/providers.js](../../pascal/ui/providers.js)

[SOURCE VERIFIED] js · Render providers workspace and controls

- Entry symbols — providerRPC, providerPage, q, button, hook, reload, draw, fmt, show, features, offerFallback
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/security.js](../../pascal/ui/security.js)

[SOURCE VERIFIED] js · Render security workspace and controls

- Entry symbols — securityPage, buttons, run, reviewing, active, output, nav, home, summary, reviewPage, dashboard, filter, form, render, update, load, show, execute
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/studio.css](../../pascal/ui/studio.css)

[SOURCE VERIFIED] css · Render studio workspace and controls

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/studio.js](../../pascal/ui/studio.js)

[SOURCE VERIFIED] js · Render studio workspace and controls

- Entry symbols — studioPage, q, native, layout, replace, refreshInfo, load, versions, home, templates, palette, add, canvas, editor, builder, launchControls, addNode, wire …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/workspaces.js](../../pascal/ui/workspaces.js)

[SOURCE VERIFIED] js · Assemble workspace renderers

- Entry symbols — setPage, label, opts, sel, inp, area, fieldHtml, jsonValue, dataOf, bind, one, saveOptions, saveDoc, removeDoc, toolGroup, workspace, toolPage, loadRequest …
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review for — write, DOM, bridge
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/workstation.css](../../pascal/ui/workstation.css)

[SOURCE VERIFIED] css · Define base workstation surface

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [index.html](../../pascal/ui/index.html)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


### [pascal/ui/workstation.svg](../../pascal/ui/workstation.svg)

[SOURCE VERIFIED] svg · Define base workstation surface

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — [overview.js](../../pascal/ui/overview.js)
- Review the caller for indirect effects
- Related checks — [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py)


## [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/agent_smoke.py](../../tests/agent_smoke.py)

[SOURCE VERIFIED] py · Shared source-browser and native WebView2 agent checks, on disposable data.

- Entry symbols — project_agent_review, agent_checks
- Imports and includes — —
- Other import roots — hashlib, playwright
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py)

[SOURCE VERIFIED] py · Drive the actual UI with a synthetic loopback model. No paid requests.

- Entry symbols — main
- Imports and includes — [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [desktop.py](../../pascal/desktop.py), [projects.py](../../pascal/projects.py)
- Other import roots — argparse, http, interface_smoke, json, os, pathlib, playwright, sys, tempfile, test_operations, threading
- Direct consumers — —
- Review for — network, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/ai_project_smoke.py](../../tests/ai_project_smoke.py)

[SOURCE VERIFIED] py · End to end packaged CLI and Python sample, with the direct reviewer in isolated state.

- Entry symbols — main
- Imports and includes — [cli.py](../../pascal/cli.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — json, os, pathlib, shutil, subprocess, sys, tempfile
- Direct consumers — —
- Review for — SQL, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/contrast_smoke.py](../../tests/contrast_smoke.py)

[SOURCE VERIFIED] py · Measure opaque foreground/background pairs in the actual Chrome desktop.

- Entry symbols — check
- Imports and includes — [desktop.py](../../pascal/desktop.py)
- Other import roots — argparse, os, pathlib, playwright, sys, tempfile
- Direct consumers — —
- Review for — DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/desktop_smoke.py](../../tests/desktop_smoke.py)

[SOURCE VERIFIED] py · Exercise the real desktop frontend using an installed Chromium browser.

- Entry symbols — run
- Imports and includes — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — agent_smoke, argparse, development_smoke, extension_smoke, hashlib, infrastructure_smoke, interface_smoke, knowledge_smoke, laboratory_smoke, machine_smoke, os, pathlib, playwright, security_smoke, studio_smoke, sys, tempfile, time, unittest
- Direct consumers — —
- Review for — write, DOM, bridge
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/development_distribution_smoke.py](../../tests/development_distribution_smoke.py)

[SOURCE VERIFIED] py · Verify schema 9 rollback, old evidence, and real extracted workstation tools.

- Entry symbols — verify
- Imports and includes — [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — argparse, json, os, pathlib, sqlite3, subprocess, sys, tempfile, zipfile
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py)

[SOURCE VERIFIED] py · Load the staged offline editor, exercise the language extensions and document operations.

- Entry symbols — check
- Imports and includes — —
- Other import roots — argparse, pathlib, playwright
- Direct consumers — —
- Review for — write, DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/development_smoke.py](../../tests/development_smoke.py)

[SOURCE VERIFIED] py · Shared real Chromium and native WebView2 project editing checks.

- Entry symbols — development_checks
- Imports and includes — —
- Other import roots — pathlib, playwright
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py)

[SOURCE VERIFIED] py · Optional Windows toolchain qualification with a disposable offline wheelhouse.

- Entry symbols — qualify
- Imports and includes — [projects.py](../../pascal/projects.py)
- Other import roots — pathlib, shutil, sys, test_development
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py)

[SOURCE VERIFIED] py · Exercise a Phase 11.1 database and approved plugin tools in the released ZIP.

- Entry symbols — verify
- Imports and includes — [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — json, os, pathlib, subprocess, sys, tempfile, zipfile
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py)

[SOURCE VERIFIED] py · Qualify the public SDK, declarative examples and the packaged execution bridge.

- Entry symbols — check
- Imports and includes — [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [__init__.py](../../pascal_sdk/__init__.py), [__main__.py](../../pascal_sdk/__main__.py), [starters.py](../../pascal_sdk/starters.py)
- Other import roots — hashlib, json, os, pathlib, secrets, shutil, subprocess, sys, tempfile, test_extensions, unittest
- Direct consumers — —
- Review for — SQL, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/extension_smoke.py](../../tests/extension_smoke.py)

[SOURCE VERIFIED] py · Exercise the data-only plugin UI and signed approvals in a disposable profile.

- Entry symbols — extension_checks, standalone
- Imports and includes — [desktop.py](../../pascal/desktop.py)
- Other import roots — os, pathlib, playwright, sys, tempfile
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py)

[SOURCE VERIFIED] py · Compare the complete schema 10 snapshot with a twice-launched portable schema 12 CLI.

- Entry symbols — verify
- Imports and includes — [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — argparse, json, os, pathlib, sqlite3, subprocess, sys, tempfile, zipfile
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py)

[SOURCE VERIFIED] py · Run the real SSH/SFTP protocol on loopback and exercise AWS serializers offline.

- Entry symbols — transfer, aws
- Imports and includes — [infra_cloud.py](../../pascal/infra_cloud.py), [infra_core.py](../../pascal/infra_core.py)
- Other import roots — botocore, datetime, io, os, paramiko, pathlib, socket, stat, sys, test_infrastructure, threading, unittest
- Direct consumers — —
- Review for — network, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py)

[SOURCE VERIFIED] py · Shared Chrome and native WebView2 checks against isolated project data.

- Entry symbols — infrastructure_checks
- Imports and includes — —
- Other import roots — pathlib, playwright
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/interface_smoke.py](../../tests/interface_smoke.py)

[SOURCE VERIFIED] py · Exercise interface changes in a disposable desktop through its visible controls.

- Entry symbols — settings, choose_interface, palette, dimensions, exercise, main
- Imports and includes — [desktop.py](../../pascal/desktop.py)
- Other import roots — argparse, os, pathlib, playwright, sys, tempfile
- Direct consumers — —
- Review for — write, DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py)

[SOURCE VERIFIED] py · Independent crash and restart qualification with a disposable Git project.

- Entry symbols — qualify
- Imports and includes — [desktop.py](../../pascal/desktop.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — os, pathlib, subprocess, sys, tempfile, test_knowledge, time
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py)

[SOURCE VERIFIED] py · Shared checks for the source browser and packaged WebView2.

- Entry symbols — knowledge_checks, packaged_vault
- Imports and includes — —
- Other import roots — json, keyring, pathlib, playwright, secrets, tempfile
- Direct consumers — —
- Review for — write, vault, bridge
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py)

[SOURCE VERIFIED] py · Optional cross-release qualification using two real portable distributions.

- Entry symbols — check
- Imports and includes — —
- Other import roots — argparse, contextlib, json, os, pathlib, sqlite3, subprocess, tempfile, time
- Direct consumers — —
- Review for — SQL, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/laboratory_smoke.py](../../tests/laboratory_smoke.py)

[SOURCE VERIFIED] py · Exercise the real lab tab using either Chrome or packaged WebView2.

- Entry symbols — laboratory_checks
- Imports and includes — —
- Other import roots — playwright
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/legacy_schema.py](../../tests/legacy_schema.py)

[SOURCE VERIFIED] py · Reconstruct pre-knowledge migration fixtures in disposable test databases.

- Entry symbols — drop_studio, drop_infrastructure, drop_development, drop_security, drop_remote, drop_knowledge
- Imports and includes — —
- Other import roots — —
- Direct consumers — —
- Review for — SQL
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/machine_smoke.py](../../tests/machine_smoke.py)

[SOURCE VERIFIED] py · Real outbound worker controlled from the workstation browser or WebView2.

- Entry symbols — machine_checks
- Imports and includes — —
- Other import roots — hashlib, json, os, pathlib, playwright, subprocess, sys, tempfile
- Direct consumers — —
- Review for — process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/operations_smoke.py](../../tests/operations_smoke.py)

[SOURCE VERIFIED] py · Browser and packaged WebView2 checks against an isolated live project.

- Entry symbols — checks, main
- Imports and includes — [desktop.py](../../pascal/desktop.py), [projects.py](../../pascal/projects.py)
- Other import roots — argparse, interface_smoke, json, os, pathlib, playwright, sys, tempfile
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/operations_upgrade.py](../../tests/operations_upgrade.py)

[SOURCE VERIFIED] py · Upgrade a disposable profile created by the preserved Phase 14 packaged CLI.

- Entry symbols — main
- Imports and includes — [snapshots.py](../../pascal/snapshots.py)
- Other import roots — contextlib, json, os, pathlib, sqlite3, subprocess, sys, tempfile
- Direct consumers — —
- Review for — SQL, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py)

[SOURCE VERIFIED] py · Open a populated Phase 12 profile with the new CLI and desktop services.

- Entry symbols — verify
- Imports and includes — [agents.py](../../pascal/agents.py), [desktop.py](../../pascal/desktop.py), [knowledge.py](../../pascal/knowledge.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — json, os, pathlib, subprocess, sys, tempfile
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/security_distribution_smoke.py](../../tests/security_distribution_smoke.py)

[SOURCE VERIFIED] py · Cross-release preservation and extracted CLI checks with disposable profiles only.

- Entry symbols — verify
- Imports and includes — [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — argparse, hashlib, json, os, pathlib, sqlite3, subprocess, sys, tempfile, zipfile
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py)

[SOURCE VERIFIED] py · Open a previous application record and verify approved reports in the actual portable CLI.

- Entry symbols — verify
- Imports and includes — [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — argparse, base64, io, json, os, pathlib, pypdf, subprocess, sys, tempfile, zipfile
- Direct consumers — —
- Review for — SQL, write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/security_review_smoke.py](../../tests/security_review_smoke.py)

[SOURCE VERIFIED] py · Review a declared configuration, record a decision and export without probing a target.

- Entry symbols — review_checks, main
- Imports and includes — [desktop.py](../../pascal/desktop.py)
- Other import roots — argparse, interface_smoke, json, os, pathlib, playwright, pypdf, sys, tempfile
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/security_smoke.py](../../tests/security_smoke.py)

[SOURCE VERIFIED] py · Same Security Laboratory controls in Chrome and packaged Windows WebView2.

- Entry symbols — security_checks
- Imports and includes — —
- Other import roots — playwright, security_review_smoke
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/studio_durable_smoke.py](../../tests/studio_durable_smoke.py)

[SOURCE VERIFIED] py · Test harness for a disposable PostgreSQL cluster and the real Durable checkout.

- Entry symbols — port, wait_for, runtime, verify, template_check, browser_check
- Imports and includes — [desktop.py](../../pascal/desktop.py), [durable.py](../../pascal/durable.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — contextlib, json, os, pathlib, playwright, secrets, socket, subprocess, sys, tempfile, time, unittest, uuid
- Direct consumers — —
- Review for — SQL, write, process, network, bridge
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/studio_smoke.py](../../tests/studio_smoke.py)

[SOURCE VERIFIED] py · Browser and packaged WebView2 checks using a loopback model fixture.

- Entry symbols — Fixture, studio_checks
- Imports and includes — —
- Other import roots — http, json, playwright, threading
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_agents.py](../../tests/test_agents.py)

[SOURCE VERIFIED] py · Exercise the real scheduler, registry, signed reviews and SQLite in disposable workspaces.

- Entry symbols — AgentTests
- Imports and includes — [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [orchestration.py](../../pascal/orchestration.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — hashlib, http, json, legacy_schema, os, pathlib, sqlite3, tempfile, threading, time, unittest
- Direct consumers — —
- Review for — SQL, write, network, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_development.py](../../tests/test_development.py)

[SOURCE VERIFIED] py · Development Workbench integration through genuine project sessions and reviewed actions.

- Entry symbols — DevelopmentTests
- Imports and includes — [agents.py](../../pascal/agents.py), [dev_debug.py](../../pascal/dev_debug.py), [dev_files.py](../../pascal/dev_files.py), [dev_process.py](../../pascal/dev_process.py), [dev_services.py](../../pascal/dev_services.py), [dev_state.py](../../pascal/dev_state.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [host.py](../../pascal/host.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — json, legacy_schema, pathlib, shutil, sqlite3, subprocess, test_laboratory, unittest
- Direct consumers — —
- Review for — SQL, write, process, network, vault
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_execution_contract.py](../../tests/test_execution_contract.py)

[SOURCE VERIFIED] py · Verify test execution contract behavior

- Entry symbols — ExecutionContractTests
- Imports and includes — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [store.py](../../pascal/store.py)
- Other import roots — concurrent, os, pathlib, sqlite3, tempfile, unittest
- Direct consumers — —
- Review for — SQL, write, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_extensions.py](../../tests/test_extensions.py)

[SOURCE VERIFIED] py · SDK, host and approval regressions. All data and private keys are disposable.

- Entry symbols — custom, Extensions
- Imports and includes — [assistant.py](../../pascal/assistant.py), [engine.py](../../pascal/engine.py), [extensions.py](../../pascal/extensions.py), [market.py](../../pascal/market.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py), [__init__.py](../../pascal_sdk/__init__.py), [starters.py](../../pascal_sdk/starters.py)
- Other import roots — copy, cryptography, json, pathlib, sqlite3, test_agents, unittest, uuid
- Direct consumers — —
- Review for — SQL, write, vault, DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_infrastructure.py](../../tests/test_infrastructure.py)

[SOURCE VERIFIED] py · Infrastructure operations through the desktop dispatcher and real signed reviews.

- Entry symbols — InfrastructureTests
- Imports and includes — [agents.py](../../pascal/agents.py), [infra_cloud.py](../../pascal/infra_cloud.py), [infra_core.py](../../pascal/infra_core.py), [infra_docker.py](../../pascal/infra_docker.py), [infra_kube.py](../../pascal/infra_kube.py), [infra_local.py](../../pascal/infra_local.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — botocore, io, json, legacy_schema, os, paramiko, pathlib, socket, sqlite3, stat, test_development, test_laboratory, threading, time, types, unittest, yaml
- Direct consumers — —
- Review for — SQL, write, network, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_knowledge.py](../../tests/test_knowledge.py)

[SOURCE VERIFIED] py · Phase 5 integration contracts with disposable databases and deterministic providers.

- Entry symbols — pdf, KnowledgeTests
- Imports and includes — [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [documents.py](../../pascal/documents.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [knowledge_schema.py](../../pascal/knowledge_schema.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — http, io, json, legacy_schema, pypdf, sqlite3, test_agents, threading, time, unittest, zipfile
- Direct consumers — —
- Review for — SQL, write, concurrency, DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_laboratory.py](../../tests/test_laboratory.py)

[SOURCE VERIFIED] py · Laboratory contracts. Real local dispatch, isolated storage and fixed protocol fixtures.

- Entry symbols — wait_until, Endpoint, LabTests
- Imports and includes — [agents.py](../../pascal/agents.py), [cli.py](../../pascal/cli.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [netobserve.py](../../pascal/netobserve.py), [netprobe.py](../../pascal/netprobe.py), [packets.py](../../pascal/packets.py), [permissions.py](../../pascal/permissions.py), [remote.py](../../pascal/remote.py), [store.py](../../pascal/store.py), [trust.py](../../pascal/trust.py), [worker.py](../../pascal/worker.py)
- Other import roots — cryptography, dns, http, legacy_schema, os, socket, sqlite3, ssl, struct, test_agents, threading, time, types, unittest
- Direct consumers — —
- Review for — SQL, write, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_lifecycle.py](../../tests/test_lifecycle.py)

[SOURCE VERIFIED] py · Integration checks for local execution, crash recovery and controls.

- Entry symbols — LifecycleTests
- Imports and includes — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — concurrent, json, legacy_schema, os, pathlib, psutil, sqlite3, subprocess, sys, tempfile, threading, time, unittest
- Direct consumers — —
- Review for — SQL, write, process, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_operations.py](../../tests/test_operations.py)

[SOURCE VERIFIED] py · Integration scenarios in fresh PASCAL profiles. Only model responses are simulated.

- Entry symbols — Fixture, Operations
- Imports and includes — [agents.py](../../pascal/agents.py), [dev_process.py](../../pascal/dev_process.py), [operations.py](../../pascal/operations.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [snapshots.py](../../pascal/snapshots.py), [store.py](../../pascal/store.py)
- Other import roots — http, json, os, sqlite3, test_development, test_studio, threading, time, unittest, uuid
- Direct consumers — —
- Review for — SQL, write, network, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_permissions.py](../../tests/test_permissions.py)

[SOURCE VERIFIED] py · Approval lifecycle tests use temporary data directories and local fixtures only.

- Entry symbols — ApprovalTests
- Imports and includes — [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — concurrent, json, os, pathlib, sqlite3, subprocess, sys, tempfile, threading, unittest
- Direct consumers — —
- Review for — SQL, write, process, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_presentation.py](../../tests/test_presentation.py)

[SOURCE VERIFIED] py · Phase 13 profile and dashboard tests use disposable local databases.

- Entry symbols — PresentationTests
- Imports and includes — [desktop.py](../../pascal/desktop.py), [permissions.py](../../pascal/permissions.py), [presentation.py](../../pascal/presentation.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — json, os, pathlib, tempfile, unittest
- Direct consumers — —
- Review for — SQL, write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_projects.py](../../tests/test_projects.py)

[SOURCE VERIFIED] py · Project-scope integration tests with disposable folders and an in-memory vault.

- Entry symbols — ProjectTests
- Imports and includes — [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [host.py](../../pascal/host.py), [lifecycle.py](../../pascal/lifecycle.py), [permissions.py](../../pascal/permissions.py), [projects.py](../../pascal/projects.py), [store.py](../../pascal/store.py)
- Other import roots — hashlib, json, legacy_schema, os, pathlib, sqlite3, subprocess, sys, tempfile, threading, time, unittest
- Direct consumers — —
- Review for — SQL, write, process, vault, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_remote.py](../../tests/test_remote.py)

[SOURCE VERIFIED] py · Schema, real TLS transport, scope and worker lifecycle qualification.

- Entry symbols — eventually, RemoteTests
- Imports and includes — [__init__.py](../../pascal/__init__.py), [agents.py](../../pascal/agents.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [remote.py](../../pascal/remote.py), [remote_schema.py](../../pascal/remote_schema.py), [store.py](../../pascal/store.py), [transport.py](../../pascal/transport.py), [trust.py](../../pascal/trust.py), [worker.py](../../pascal/worker.py)
- Other import roots — cryptography, hashlib, json, legacy_schema, os, pathlib, socket, sqlite3, ssl, subprocess, sys, test_agents, time, unittest, uuid
- Direct consumers — —
- Review for — SQL, write, process, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_security.py](../../tests/test_security.py)

[SOURCE VERIFIED] py · Phase 8 contracts, disposable profiles, reviewed loopback and deterministic evidence.

- Entry symbols — pem, SecurityTests
- Imports and includes — [agents.py](../../pascal/agents.py), [cli.py](../../pascal/cli.py), [engine.py](../../pascal/engine.py), [knowledge.py](../../pascal/knowledge.py), [lifecycle.py](../../pascal/lifecycle.py), [machines.py](../../pascal/machines.py), [permissions.py](../../pascal/permissions.py), [security.py](../../pascal/security.py), [security_checks.py](../../pascal/security_checks.py), [security_dependencies.py](../../pascal/security_dependencies.py), [security_files.py](../../pascal/security_files.py), [store.py](../../pascal/store.py)
- Other import roots — base64, cryptography, datetime, hashlib, hmac, io, json, legacy_schema, sqlite3, struct, test_laboratory, time, unittest
- Direct consumers — —
- Review for — SQL, write, process, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_security_review.py](../../tests/test_security_review.py)

[SOURCE VERIFIED] py · Existing local reports only. No remote services or project source inspection.

- Entry symbols — ReviewTests
- Imports and includes — [engine.py](../../pascal/engine.py), [permissions.py](../../pascal/permissions.py), [security_reports.py](../../pascal/security_reports.py), [store.py](../../pascal/store.py)
- Other import roots — base64, io, json, pypdf, test_security, unittest
- Direct consumers — —
- Review for — SQL, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_studio.py](../../tests/test_studio.py)

[SOURCE VERIFIED] py · Phase 11 acceptance. All state and provider responses are disposable.

- Entry symbols — node, doc, Studio, ProviderCenter
- Imports and includes — [agents.py](../../pascal/agents.py), [assistant.py](../../pascal/assistant.py), [durable.py](../../pascal/durable.py), [engine.py](../../pascal/engine.py), [orchestration.py](../../pascal/orchestration.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [store.py](../../pascal/store.py), [studio.py](../../pascal/studio.py)
- Other import roots — json, legacy_schema, pathlib, sqlite3, test_agents, unittest, uuid
- Direct consumers — —
- Review for — SQL, write, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/test_workstation.py](../../tests/test_workstation.py)

[SOURCE VERIFIED] py · Verify test workstation behavior

- Entry symbols — TestWorkstation
- Imports and includes — [assistant.py](../../pascal/assistant.py), [automation.py](../../pascal/automation.py), [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py), [engine.py](../../pascal/engine.py), [host.py](../../pascal/host.py), [permissions.py](../../pascal/permissions.py), [store.py](../../pascal/store.py)
- Other import roots — base64, hashlib, http, json, os, pathlib, sqlite3, subprocess, sys, tempfile, threading, unittest, urllib
- Direct consumers — —
- Review for — SQL, write, process, network, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/vault_smoke.py](../../tests/vault_smoke.py)

[SOURCE VERIFIED] py · Explicit live WinVault qualification. Uses only disposable project identities.

- Entry symbols — denied, restarted, qualify
- Imports and includes — [assistant.py](../../pascal/assistant.py), [projects.py](../../pascal/projects.py), [providers.py](../../pascal/providers.py), [store.py](../../pascal/store.py)
- Other import roots — hashlib, keyring, os, pathlib, secrets, subprocess, sys, tempfile
- Direct consumers — —
- Review for — process, vault
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/verify_distribution.py](../../tests/verify_distribution.py)

[SOURCE VERIFIED] py · Check the portable Windows distribution against its ZIP, UI and Python sources.

- Entry symbols — verify
- Imports and includes — [__init__.py](../../pascal_sdk/__init__.py), [starters.py](../../pascal_sdk/starters.py)
- Other import roots — PyInstaller, hashlib, os, pathlib, sys, zipfile
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/windows_package_smoke.py](../../tests/windows_package_smoke.py)

[SOURCE VERIFIED] py · Verify the packaged Windows CLI, native WebView2 window and interactive PTY.

- Entry symbols — close_window, durable_check, run
- Imports and includes — [durable.py](../../pascal/durable.py)
- Other import roots — agent_smoke, argparse, ctypes, development_smoke, extension_smoke, hashlib, infrastructure_smoke, interface_smoke, json, knowledge_smoke, laboratory_smoke, machine_smoke, operations_smoke, os, pathlib, playwright, security_smoke, socket, studio_durable_smoke, studio_smoke, subprocess, tempfile, time, urllib
- Direct consumers — —
- Review for — write, process, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [tests/worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py)

[SOURCE VERIFIED] py · Run a packaged controller and two independent worker profiles on Windows loopback.

- Entry symbols — run
- Imports and includes — [permissions.py](../../pascal/permissions.py)
- Other import roots — concurrent, contextlib, hashlib, json, os, pathlib, subprocess, sys, tarfile, tempfile, time, zipfile
- Direct consumers — —
- Review for — process, concurrency
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


## [23 Build Packaging And Release](23-BUILD-PACKAGING-AND-RELEASE.md)


### [PASCAL-Worker.spec](../../PASCAL-Worker.spec)

[SOURCE VERIFIED] spec · PASCAL-Worker · build packaging and release

- Entry symbols — —
- Imports and includes — —
- Other import roots — pathlib
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [PASCAL.spec](../../PASCAL.spec)

[SOURCE VERIFIED] spec · PASCAL · build packaging and release

- Entry symbols — —
- Imports and includes — —
- Other import roots — PyInstaller, pathlib, sys
- Direct consumers — —
- Review for — vault
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/editor/build.mjs](../../packaging/editor/build.mjs)

[SOURCE VERIFIED] mjs · build · build packaging and release

- Entry symbols — —
- Imports and includes — [editor.js](../../packaging/editor/editor.js)
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/editor/editor.js](../../packaging/editor/editor.js)

[SOURCE VERIFIED] js · editor · build packaging and release

- Entry symbols — parserHints, options, create
- Imports and includes — —
- Other import roots — —
- Direct consumers — [build.mjs](../../packaging/editor/build.mjs)
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/entry.py](../../packaging/entry.py)

[SOURCE VERIFIED] py · Both packaged programs use the same bundled modules and assets.

- Entry symbols — —
- Imports and includes — [cli.py](../../pascal/cli.py), [desktop.py](../../pascal/desktop.py)
- Other import roots — pathlib, sys
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/pascal-worker.service](../../packaging/pascal-worker.service)

[SOURCE VERIFIED] service · pascal-worker · build packaging and release

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/plugin_sdk.py](../../packaging/plugin_sdk.py)

[SOURCE VERIFIED] py · Build the standalone developer kit, including only approved example sources.

- Entry symbols — main
- Imports and includes — [__init__.py](../../pascal_sdk/__init__.py), [starters.py](../../pascal_sdk/starters.py)
- Other import roots — hashlib, os, pathlib, sys, zipfile
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/portable.py](../../packaging/portable.py)

[SOURCE VERIFIED] py · Assemble and integrity-check the Windows portable distribution.

- Entry symbols — license_files, main
- Imports and includes — —
- Other import roots — importlib, os, packaging, pathlib, shutil, sys, zipfile
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/windows/build.py](../../packaging/windows/build.py)

[SOURCE VERIFIED] py · Package the verified portable payload without modifying it.

- Entry symbols — digest, build
- Imports and includes — —
- Other import roots — hashlib, json, os, pathlib, subprocess, tempfile, zipfile
- Direct consumers — —
- Review for — process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/windows/verify.py](../../packaging/windows/verify.py)

[SOURCE VERIFIED] py · Exercise a real clean per-user installation. Refuse existing installs and shortcuts.

- Entry symbols — powershell, link, registration, setup, verify, uninstall, launch, main
- Imports and includes — —
- Other import roots — build, hashlib, json, os, pathlib, playwright, psutil, socket, subprocess, sys, tempfile, time, urllib, windows_package_smoke, winreg, zipfile
- Direct consumers — —
- Review for — write, process, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/windows/workstation.iss](../../packaging/windows/workstation.iss)

[SOURCE VERIFIED] iss · Define base workstation surface

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/worker_entry.py](../../packaging/worker_entry.py)

[SOURCE VERIFIED] py · Standalone worker console.

- Entry symbols — —
- Imports and includes — [worker.py](../../pascal/worker.py)
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [packaging/workers.py](../../packaging/workers.py)

[SOURCE VERIFIED] py · Build and verify the separate source and native headless worker archives.

- Entry symbols — sources, linux, windows
- Imports and includes — —
- Other import roots — PyInstaller, hashlib, pathlib, portable, shutil, tarfile, tempfile, zipfile
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


## [24 Website And Deployment](24-WEBSITE-AND-DEPLOYMENT.md)


### [website/build.py](../../website/build.py)

[SOURCE VERIFIED] py · Build self-contained files for file://, a domain or a Pages subdirectory.

- Entry symbols — icon, gh, link, brand, page, shot, preview, directory, intro, home, howto, packages, hashes, downloads, docs, main
- Imports and includes — —
- Other import roots — guides, hashlib, html, json, pages, pathlib, re, shutil
- Direct consumers — —
- Review for — write
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/guides.py](../../website/guides.py)

[SOURCE VERIFIED] py · Page copy. The order here also controls the workspace directory.

- Entry symbols — Guide
- Imports and includes — —
- Other import roots — dataclasses
- Direct consumers — —
- Review for — network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/pages.py](../../website/pages.py)

[SOURCE VERIFIED] py · pages · website and deployment

- Entry symbols — code, github_steps, support
- Imports and includes — —
- Other import roots — html, re
- Direct consumers — —
- Review for — network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/site.css](../../website/site.css)

[SOURCE VERIFIED] css · Implement public page interactions and styles

- Entry symbols — —
- Imports and includes — —
- Other import roots — —
- Direct consumers — —
- Review the caller for indirect effects
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/site.js](../../website/site.js)

[SOURCE VERIFIED] js · Implement public page interactions and styles

- Entry symbols — setOpen, select, fromHash
- Imports and includes — —
- Other import roots — —
- Direct consumers — —
- Review for — DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/tools/capture.py](../../website/tools/capture.py)

[SOURCE VERIFIED] py · Photograph real workspaces with a new, temporary PASCAL profile.

- Entry symbols — photograph, main
- Imports and includes — [desktop.py](../../pascal/desktop.py), [projects.py](../../pascal/projects.py)
- Other import roots — interface_smoke, os, pathlib, playwright, socket, sys, tempfile
- Direct consumers — —
- Review for — write, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/tools/check_public.py](../../website/tools/check_public.py)

[SOURCE VERIFIED] py · Read the public Pages deployment in a fresh Chromium profile, with no GitHub login.

- Entry symbols — digest, run
- Imports and includes — —
- Other import roots — hashlib, os, pathlib, playwright, urllib
- Direct consumers — —
- Review for — DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/tools/github_check.py](../../website/tools/github_check.py)

[SOURCE VERIFIED] py · Test the download instructions against local packages without accessing GitHub.

- Entry symbols — Snippets, test
- Imports and includes — —
- Other import roots — html, json, os, pathlib, subprocess, tempfile
- Direct consumers — —
- Review for — write, process
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/tools/portable.py](../../website/tools/portable.py)

[SOURCE VERIFIED] py · Launch the website's portable download from a freshly extracted directory.

- Entry symbols — main
- Imports and includes — —
- Other import roots — hashlib, json, os, pathlib, playwright, socket, subprocess, sys, tempfile, time, urllib, windows_package_smoke, zipfile
- Direct consumers — —
- Review for — process, network
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


### [website/tools/verify.py](../../website/tools/verify.py)

[SOURCE VERIFIED] py · Browser tests against generated files under a local project URL prefix.

- Entry symbols — Site, check
- Imports and includes — —
- Other import roots — hashlib, http, json, os, pathlib, playwright, subprocess, tempfile, threading, urllib
- Direct consumers — —
- Review for — write, process, DOM
- Related checks — [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md)


## Configuration, examples, history and supporting evidence

| Path | Contents | Lines |
|---|---|---|
| [.gitignore](../../.gitignore) | .gitignore · project overview | 6 |
| [LICENSE](../../LICENSE) | LICENSE · project overview | 21 |
| [README.md](../../README.md) | README · project overview | 298 |
| [docs/AGENT-ARCHITECTURE.md](../../docs/AGENT-ARCHITECTURE.md) | PASCAL agent architecture and internal contract | 69 |
| [docs/AUTOMATION-STUDIO.md](../../docs/AUTOMATION-STUDIO.md) | PASCAL Phase 13 · Setup and operator guide | 86 |
| [docs/DEVELOPMENT-ARCHITECTURE.md](../../docs/DEVELOPMENT-ARCHITECTURE.md) | Development Workbench architecture | 67 |
| [docs/DEVELOPMENT-WORKBENCH.md](../../docs/DEVELOPMENT-WORKBENCH.md) | Development Workbench | 84 |
| [docs/EXECUTION-ARCHITECTURE.md](../../docs/EXECUTION-ARCHITECTURE.md) | PASCAL execution architecture | 173 |
| [docs/INFRASTRUCTURE-ARCHITECTURE.md](../../docs/INFRASTRUCTURE-ARCHITECTURE.md) | PASCAL Phase 10 architecture | 55 |
| [docs/INFRASTRUCTURE-WORKSPACE.md](../../docs/INFRASTRUCTURE-WORKSPACE.md) | Infrastructure Workspace operator guide | 104 |
| [docs/KNOWLEDGE-ARCHITECTURE.md](../../docs/KNOWLEDGE-ARCHITECTURE.md) | Knowledge and memory architecture | 90 |
| [docs/NETWORK-ARCHITECTURE.md](../../docs/NETWORK-ARCHITECTURE.md) | Network Laboratory architecture and operating boundaries | 47 |
| [docs/NETWORK-LABORATORY.md](../../docs/NETWORK-LABORATORY.md) | PASCAL Network Laboratory | 70 |
| [docs/OPERATIONS-AND-AI.md](../../docs/OPERATIONS-AND-AI.md) | Operations and AI Engineering | 89 |
| [docs/PHASE-10-REPORT.md](../../docs/PHASE-10-REPORT.md) | PASCAL Phase 10 · Infrastructure Workspace | 88 |
| [docs/PHASE-10-TESTS.txt](../../docs/PHASE-10-TESTS.txt) | PHASE 10 TESTS evidence | 459 |
| [docs/PHASE-11-ACCEPTANCE.md](../../docs/PHASE-11-ACCEPTANCE.md) | PASCAL Phase 11 acceptance check | 39 |
| [docs/PHASE-11-ARCHITECTURE.md](../../docs/PHASE-11-ARCHITECTURE.md) | Phase 11 architecture and verification boundaries | 53 |
| [docs/PHASE-11-DURABLE-EXAMPLE.json](../../docs/PHASE-11-DURABLE-EXAMPLE.json) | PHASE 11 DURABLE EXAMPLE evidence | 24 |
| [docs/PHASE-11-PLAN.md](../../docs/PHASE-11-PLAN.md) | Phase 11 implementation plan | 10 |
| [docs/PHASE-11-REPORT.md](../../docs/PHASE-11-REPORT.md) | PASCAL Phase 11 · Consolidated implementation report | 71 |
| [docs/PHASE-11-TESTS.txt](../../docs/PHASE-11-TESTS.txt) | PHASE 11 TESTS evidence | 643 |
| [docs/PHASE-11.1-REPORT.md](../../docs/PHASE-11.1-REPORT.md) | PASCAL Phase 11.1 corrective release | 63 |
| [docs/PHASE-11.1-TESTS.txt](../../docs/PHASE-11.1-TESTS.txt) | PHASE 11.1 TESTS evidence | 492 |
| [docs/PHASE-12-ARCHITECTURE.md](../../docs/PHASE-12-ARCHITECTURE.md) | Phase 12 source audit and decisions | 22 |
| [docs/PHASE-12-REPORT.md](../../docs/PHASE-12-REPORT.md) | PASCAL Phase 12 release report | 125 |
| [docs/PHASE-12-TESTS.txt](../../docs/PHASE-12-TESTS.txt) | PHASE 12 TESTS evidence | 602 |
| [docs/PHASE-13-ARCHITECTURE.md](../../docs/PHASE-13-ARCHITECTURE.md) | Phase 13 source and desktop audit | 43 |
| [docs/PHASE-13-REPORT.md](../../docs/PHASE-13-REPORT.md) | PASCAL Phase 13 release report | 82 |
| [docs/PHASE-13-TESTS.txt](../../docs/PHASE-13-TESTS.txt) | PHASE 13 TESTS evidence | 612 |
| [docs/PHASE-14-REPORT.md](../../docs/PHASE-14-REPORT.md) | PASCAL defensive evidence review | 91 |
| [docs/PHASE-14-TESTS.txt](../../docs/PHASE-14-TESTS.txt) | PHASE 14 TESTS evidence | 592 |
| [docs/PHASE-15-16-ARCHITECTURE.md](../../docs/PHASE-15-16-ARCHITECTURE.md) | Operations and AI Engineering architecture | 56 |
| [docs/PHASE-15-16-REPORT.md](../../docs/PHASE-15-16-REPORT.md) | PASCAL Phase 15–16 implementation and qualification | 117 |
| [docs/PHASE-15-16-TESTS.txt](../../docs/PHASE-15-16-TESTS.txt) | PHASE 15 16 TESTS evidence | 572 |
| [docs/PHASE-2-REPORT.md](../../docs/PHASE-2-REPORT.md) | PASCAL Phase 2 implementation report | 67 |
| [docs/PHASE-2B-PLAN.md](../../docs/PHASE-2B-PLAN.md) | Phase 2B implementation plan | 28 |
| [docs/PHASE-2B-REPORT.md](../../docs/PHASE-2B-REPORT.md) | PASCAL Phase 2B release report | 70 |
| [docs/PHASE-3-PLAN.md](../../docs/PHASE-3-PLAN.md) | Phase 3 implementation plan | 17 |
| [docs/PHASE-3-REPORT.md](../../docs/PHASE-3-REPORT.md) | PASCAL Phase 3 implementation and verification report | 75 |
| [docs/PHASE-4-PLAN.md](../../docs/PHASE-4-PLAN.md) | Phase 4 consolidated plan · 15 December 2026 | 9 |
| [docs/PHASE-4-REPORT.md](../../docs/PHASE-4-REPORT.md) | PASCAL Phase 4 implementation and verification report | 92 |
| [docs/PHASE-5-PLAN.md](../../docs/PHASE-5-PLAN.md) | PASCAL Phase 5 consolidated plan · 16 December 2026 | 10 |
| [docs/PHASE-5-REPORT.md](../../docs/PHASE-5-REPORT.md) | PASCAL Phase 5 implementation and verification report | 125 |
| [docs/PHASE-6-PLAN.md](../../docs/PHASE-6-PLAN.md) | Authenticated worker implementation plan | 9 |
| [docs/PHASE-6-REPORT.md](../../docs/PHASE-6-REPORT.md) | PASCAL Phase 6 implementation and verification report | 184 |
| [docs/PHASE-6-TESTS.txt](../../docs/PHASE-6-TESTS.txt) | PHASE 6 TESTS evidence | 173 |
| [docs/PHASE-7-REPORT.md](../../docs/PHASE-7-REPORT.md) | PASCAL Phase 7 · Network Laboratory | 98 |
| [docs/PHASE-7-TESTS.txt](../../docs/PHASE-7-TESTS.txt) | PHASE 7 TESTS evidence | 194 |
| [docs/PHASE-8-REPORT.md](../../docs/PHASE-8-REPORT.md) | PASCAL Phase 8 · Security Laboratory implementation report | 136 |
| [docs/PHASE-8-TESTS.txt](../../docs/PHASE-8-TESTS.txt) | PHASE 8 TESTS evidence | 728 |
| [docs/PHASE-9-REPORT.md](../../docs/PHASE-9-REPORT.md) | PASCAL Phase 9 · Universal Development Workbench | 166 |
| [docs/PHASE-9-TESTS.txt](../../docs/PHASE-9-TESTS.txt) | PHASE 9 TESTS evidence | 1248 |
| [docs/PLUGIN-SDK.md](../../docs/PLUGIN-SDK.md) | PASCAL plugin SDK 1.0 and repository guide | 169 |
| [docs/PRODUCT.md](../../docs/PRODUCT.md) | PASCAL workstation | 59 |
| [docs/REMOTE-ARCHITECTURE.md](../../docs/REMOTE-ARCHITECTURE.md) | PASCAL authenticated workers | 107 |
| [docs/SECURITY-ARCHITECTURE.md](../../docs/SECURITY-ARCHITECTURE.md) | Security Laboratory architecture and trust boundaries | 52 |
| [docs/SECURITY-LABORATORY.md](../../docs/SECURITY-LABORATORY.md) | PASCAL Security Laboratory · Operator guide | 56 |
| [docs/SECURITY-REVIEW.md](../../docs/SECURITY-REVIEW.md) | Security evidence review | 28 |
| [docs/WORKER-SETUP.md](../../docs/WORKER-SETUP.md) | PASCAL worker setup and operations | 136 |
| [docs/WORKSTATION-INTERFACES.md](../../docs/WORKSTATION-INTERFACES.md) | PASCAL workstation guide | 38 |
| [examples/ai_project/release.md](../../examples/ai_project/release.md) | release · project overview | 3 |
| [examples/ai_project/retrieval.json](../../examples/ai_project/retrieval.json) | Rank and cite allowed chunks | 26 |
| [packaging/editor/package.json](../../packaging/editor/package.json) | package · build packaging and release | 31 |
| [packaging/editor/pnpm-lock.yaml](../../packaging/editor/pnpm-lock.yaml) | pnpm-lock · build packaging and release | 722 |
| [packaging/windows/README.md](../../packaging/windows/README.md) | README · build packaging and release | 39 |
| [pascal_sdk/examples/branch-name.pascal.json](../../pascal_sdk/examples/branch-name.pascal.json) | SDK example package or local catalogue | 63 |
| [pascal_sdk/examples/clean-lines.pascal.json](../../pascal_sdk/examples/clean-lines.pascal.json) | SDK example package or local catalogue | 46 |
| [pascal_sdk/examples/digest-note.pascal.json](../../pascal_sdk/examples/digest-note.pascal.json) | SDK example package or local catalogue | 43 |
| [pascal_sdk/examples/document-stats.pascal.json](../../pascal_sdk/examples/document-stats.pascal.json) | SDK example package or local catalogue | 47 |
| [pascal_sdk/examples/github-status.pascal.json](../../pascal_sdk/examples/github-status.pascal.json) | SDK example package or local catalogue | 37 |
| [pascal_sdk/examples/host-summary.pascal.json](../../pascal_sdk/examples/host-summary.pascal.json) | SDK example package or local catalogue | 43 |
| [pascal_sdk/examples/index.json](../../pascal_sdk/examples/index.json) | SDK example package or local catalogue | 547 |
| [pascal_sdk/examples/json-normalizer.pascal.json](../../pascal_sdk/examples/json-normalizer.pascal.json) | SDK example package or local catalogue | 47 |
| [pascal_sdk/examples/library-search.pascal.json](../../pascal_sdk/examples/library-search.pascal.json) | SDK example package or local catalogue | 43 |
| [pascal_sdk/examples/list-editor.pascal.json](../../pascal_sdk/examples/list-editor.pascal.json) | SDK example package or local catalogue | 52 |
| [pascal_sdk/examples/openrouter-adapter.pascal.json](../../pascal_sdk/examples/openrouter-adapter.pascal.json) | SDK example package or local catalogue | 40 |
| [pascal_sdk/examples/release-label.pascal.json](../../pascal_sdk/examples/release-label.pascal.json) | SDK example package or local catalogue | 47 |
| [pascal_sdk/examples/subnet-info.pascal.json](../../pascal_sdk/examples/subnet-info.pascal.json) | SDK example package or local catalogue | 34 |
| [pascal_sdk/pyproject.toml](../../pascal_sdk/pyproject.toml) | pyproject · plugin ecosystem | 13 |
| [pyproject.toml](../../pyproject.toml) | pyproject · project overview | 26 |
| [requirements.txt](../../requirements.txt) | requirements · project overview | 16 |
| [website/DEPLOYMENT.md](../../website/DEPLOYMENT.md) | DEPLOYMENT · website and deployment | 41 |
| [website/DESIGN.md](../../website/DESIGN.md) | DESIGN · website and deployment | 13 |
| [website/README.md](../../website/README.md) | README · website and deployment | 64 |
| [website/VERIFICATION.md](../../website/VERIFICATION.md) | VERIFICATION · website and deployment | 49 |
| [website/release.json](../../website/release.json) | release · website and deployment | 64 |


## Assets outside the text inventory

[SOURCE VERIFIED] Paths and byte sizes only. Third-party generated editor and terminal bundles are inputs to packaging, excluded from first-party source counts. build/durable11 is a separate checkout. build/editor9 and build/installer-tools contain staging or toolchain materials. Frozen trees and metadata are separate from the editable packages.

| Asset | Bytes |
|---|---|
| `packaging/pascal.ico` | 3709 |
| `pascal/ui/vendor/EDITOR-LICENSES` | 45622 |
| `pascal/ui/vendor/editor.js` | 1029173 |
| `pascal/ui/vendor/XTERM-LICENSE` | 1261 |
| `pascal/ui/vendor/xterm.css` | 5559 |
| `pascal/ui/vendor/xterm.js` | 289441 |
| `website/assets/Geist-LICENSE.txt` | 4460 |
| `website/assets/Geist-Regular.ttf` | 126048 |
| `website/assets/Geist-SemiBold.ttf` | 127872 |
| `website/assets/GeistMono-Regular.ttf` | 148516 |
| `website/assets/github.svg` | 742 |
| `website/assets/icon.svg` | 336 |
| `website/assets/Kokonut-LICENSE.txt` | 1087 |
| `website/assets/mark.svg` | 290 |
| `website/assets/screens/ai.png` | 110389 |
| `website/assets/screens/automation.png` | 110928 |
| `website/assets/screens/classic.png` | 159449 |
| `website/assets/screens/cybersecurity.png` | 120046 |
| `website/assets/screens/developer.png` | 137653 |
| `website/assets/screens/history.png` | 107119 |
| `website/assets/screens/infrastructure.png` | 128787 |
| `website/assets/screens/knowledge.png` | 105614 |
| `website/assets/screens/machines.png` | 108871 |
| `website/assets/screens/modern.png` | 150207 |
| `website/assets/screens/network.png` | 152220 |
| `website/assets/screens/operations.png` | 98813 |
| `website/assets/screens/plugins.png` | 117921 |
| `website/assets/screens/prompt.png` | 105180 |
| `website/assets/screens/providers.png` | 150410 |
| `website/assets/screens/review.png` | 116972 |


[SOURCE VERIFIED] The 175 source paths include Python, JS and adapter modules, styles, HTML, build recipes, service configuration, two desktop SVG assets and test programs. The remaining first-party text paths include manifests, historical reports, notices and example data. External service references cover selected backend modules, models, migrations and service configuration. Generated outputs were not recursively treated as new implementations.

---

[Handbook](README.md) · [Previous](30-GLOSSARY.md) · [Next](32-API-AND-COMPONENT-REFERENCE.md)
