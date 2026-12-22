# Phase 12 source audit and decisions

Inspected the Phase 11.1 Windows source before implementation. The command center, desktop framework and global navigation conventions stay intact.

| Existing implementation | Extension boundary |
| --- | --- |
| engine.REGISTRY, prepare and dispatch, lifecycle.Run, permissions.describe, authorize and check_dispatch | Resolve scoped tool definitions on the existing registry. Include package ID, version and installation revision in the binding. Recheck current grants on dispatch. Keep one authorization path for CLI, desktop and coordinated tasks. |
| automation.validate_plugin, extension.run and Community Plugins | Retain legacy transform recipes and their existing restrictions. Introduce a separate versioned package format for new contributions. |
| agents, agent_runtime, orchestration and projects | Provision actual agent profiles without grants. Invalidate their assignments on withdrawal. Only bounded pure plugin tools qualify for delegation. |
| providers, assistant and credential_service | Resolve provider descriptors per scope in Setup Center. Bind custom endpoints to the existing public HTTPS checks, host transport and vault. Keep project tokens origin-bound. |
| studio, durable and the scheduler | Supply compatible local nodes via tool choices and trigger presets via Studio scheduling. Keep native Durable definitions restricted to its registered task types. |
| knowledge, development, infrastructure, lab, security, machines and remote.policy | Offer narrowly selected broker operations with the same normalized arguments and reviews. Leave remote plugin code disabled. |
| store.initialize, dev_state.scope and agents.seal | Add a transactionally versioned extension schema under the existing migration lock. Scope private state to owner, project and controller. Preserve projects, versioned workflows, existing credential references and execution history. |
| Desktop.dispatch, workspace pages, tool forms and palette | Reuse native controls, registration, navigation, review dialog, monitor and export. Use text-only host-rendered panels. |

## New components

The Python authoring SDK emits a strict JSON protocol. Packages contain data, never executable imports. Host-defined transformations have bounded size and step counts. A developer may generate packages using a separate trusted interpreter. No third-party interpreter, shell, HTML or downloaded module runs as a plugin. This is a restricted declarative runtime, with no OS sandbox or container guarantee. Trust never unlocks executable code.

The repository format carries full versioned manifests. An offline bundled index, local files, GitHub raw references and HTTPS indexes use the same validators. Integrity and local publisher pins are separate from permission grants. No hosted service or external publication is required. Existing cryptography support provides [Ed25519 signatures](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/ed25519/). No custom cryptographic implementation is needed.

Verification will exercise the actual application and CLI against disposable profiles, approved registration, history, dependency failures, stale approvals, project boundaries, provider fixtures, workflow execution, migration rollback, browser and packaged Windows surfaces, and byte-level archive checks.
