# PASCAL Phase 10 · Infrastructure Workspace

**Windows x64 · 19 December 2026**

Use **Containers → Infrastructure Workspace**, the project shortcut or **Ctrl K** to reach the ten modules. Inspections, configuration editing, reviewed operations and monitoring work without an AI provider. The existing desktop framework, Command Center, base workstation stylesheet, icons, CLI and project navigation are retained.

The editable source is in the parent folder of this document. See the [operator guide and capability matrix](INFRASTRUCTURE-WORKSPACE.md), [architecture and access boundaries](INFRASTRUCTURE-ARCHITECTURE.md) and [complete test transcript](PHASE-10-TESTS.txt).

## Before launching

1. Note the existing data location in **Settings → Storage**. The Windows default is `%LOCALAPPDATA%\PASCAL`. Close the workstation, CLI sessions, listeners and workers.
2. Back up the entire closed data directory and any separate worker homes to private locations outside the application tree. Keep the original account, Windows vault entries, provider configuration and project files. The preserved Phase 9 application folder contains no backup of your live data.
3. Use `dist/Phase-10/PASCAL` or extract all of `dist/Phase-10/PASCAL-Windows-x64.zip` to an empty directory. Keep `_internal` beside both executables. Microsoft Edge WebView2 Runtime is required.
4. Launch `PASCAL Workstation.exe` for the desktop or `pascal.exe` for the CLI. Either executable upgrades the selected store automatically to schema 11. Check Projects and Machine Manager, then choose **Sample local health**. Register only authorized targets and begin with a read-only test in a nonproduction environment.
5. To revert, stop all processes and retain a separate copy of the upgraded store. Restore the closed backup and matching `dist/Phase-9` application together. Never run prior binaries against the upgraded database. Reconcile outstanding external operations independently.

## What changed

The dashboard distinguishes installed clients, registered profiles, authenticated worker heartbeats, timestamped results and available operations. Provider metadata drives the manager forms. Workstation, Docker, Kubernetes, AWS, SSH and database adapters supply typed operations. Remote Server Manager uses the Phase 6 inventory and existing authenticated tool. Configuration Manager reuses CodeMirror and Phase 9 path and file checks. Deployment and Rollback Manager and Logs and Monitoring Center share the same records and context.

The ten new registry entries are `infra.home`, `infra.contexts`, `infra.profile`, `infra.revoke`, `infra.inspect`, `infra.plan`, `infra.apply`, `infra.report`, `infra.evidence` and `infra.publish`. Existing CLI and GUI callers resolve them through the same authorization, approval, lifecycle and cancellation services. No extra execution engine or worker entry point was introduced.

Every change requires a scoped preflight, explicit confirmation and independent signed apply approval. Plans last 15 minutes. Matching scope, profile generation, inputs, relevant source digests, permissions and provider state are checked before atomic consumption. A consumed plan cannot be replayed. Ambiguous external effects require reconciliation. Inverse operations are proposed only for supported container transitions, replica counts and deployment revisions. A successful command alone does not establish service health.

Only selected sanitized evidence is eligible for agent analysis. Explicit grants and supervised review are required. Existing agents did not automatically acquire new permissions. Model suggestions are advisory. Publication uses the existing diagnostic indexing service and machine namespace for operation metadata and run references. Logs, credentials and proposed files are excluded from the publication projection. Pattern-based redaction is imperfect. Operators should check reports before exporting or sharing them.

## Data and migration

Schema 11 adds `infra_profiles`, `infra_reports` and the `infra_history` index in the existing SQLite initialization transaction. No prior table is rewritten. Records use authenticated envelopes scoped by operator, project and computer hostname. A hostname is a local namespace, not hardware attestation. Profiles use random revisions. Recent history is limited to 250 records per scope, with up to 200 shown. History clearing invalidates retained plans. Project removal cleans up profiles and reports.

Upgrade verification used separate disposable data. No migration of the user's live data was attempted. The Phase 9 fixture was created by the prior executable and included a real Database Explorer profile and reports. A deliberately conflicting index name tested rollback before two launches with the extracted new CLI. The controller and worker upgrade check separately exercised retained machine identities, reconnect and authorization.

## Provider verification and limits

| Provider | Implemented | Evidence and remaining qualification |
| --- | --- | --- |
| Workstation | CPU, memory, storage, services, processes, network, environment names, project files and logs | Real Windows samples, temporary project files, Chrome and WebView2. Manual snapshots only. |
| Docker Manager | Local engine, containers, images, layers, usage, networks, volumes, Compose, lifecycle and builds | CLI fixtures exercised container changes, inverse plans, drift, network membership, volume refusal, image layers, build staging and Compose. Docker was unavailable for live qualification. Trusted local endpoint and bounded self-contained build directories only. |
| Kubernetes Manager | Context and namespace selection, API version, nodes, workloads, metadata, logs, events, scale, restart, reviewed manifests and revision undo | Kubeconfig fixture and mocked kubectl, including name and namespace binding, Secret metadata, server dry-run arguments, scale and rollout. No live cluster or kubectl. Static supported authentication only. Diff is a projection and the submitted artifact. |
| Cloud Infrastructure Manager | boto3, STS account verification, regional EC2 and networking, S3 metadata, IAM, EKS, CloudWatch, approved instance tagging | Seven SDK models loaded, 24 offline calls checked with Botocore Stubber. Account mismatch, expected-owner checks and tag dry run used fixtures. No live AWS account, SSO chain, cloud resource provisioning or general cloud deployment. |
| Remote Server Manager | Visible worker identity, grants, authentication, recent tasks and reviewed system information and CPU samples | Windows loopback workers. No second physical computer or Linux runtime. The four Phase 6 worker operations remain unchanged. Remote service, process and network inventory and deployments are unavailable without worker support. |
| SSH and Remote Access Manager | Server profiles, pinned host, selected agent identity, SFTP metadata, directory views and new-file downloads | Real SSH handshake and SFTP transfer to a loopback test server with ephemeral keys and a substituted agent. Incorrect host pin blocked before key access. No independent SSH server or Windows key-agent service tested. No upload or shell. |
| Database Infrastructure Manager | Phase 9 profiles, read-only health, metrics, schema, project logs, new SQLite backup and reviewed SQL handoff | Local SQLite and Windows vault verified. MySQL and PostgreSQL query routing used fixtures. No live SQL server, restore automation or server-side backup management. |
| Infrastructure Configuration Manager | Project-restricted configuration editor, syntax and structural checks, unified diff, digest-checked replacement | Actual approved edit preserving CRLF in Chrome and WebView2. Dockerfile and Terraform checks are structural. No Terraform apply or OS-wide environment editing. |
| Deployment and Rollback Manager | Profile and environment, impact, prerequisites, reference hashes, Git commit when available, progress, cancellation, receipts and conditional inverse planning | Real project configuration change, SQLite backup, SFTP download and fixture-based Docker and Kubernetes changes. Provider state can change between preflight and submission. No automatic reversal or remote provisioning. |
| Logs and Monitoring Center | Time, source and outcome filters, content and severity search, previous observation, export and explicit knowledge publication | Real local log files and publication checks. Provider logs used fixtures. Time range uses collection time. Bounded tails and first-page inventory are samples. |

## Test results

The Phase 9 baseline and a regression-only integration run both passed 244 of 244. The final combined run passed **276 of 276** in **292.683 seconds**, including all 244 prior test names and 32 new infrastructure tests. No unittest failures or skips occurred in the final run.

Earlier qualification found a Compose codec typo, a lifecycle assertion in the wrong project scope and an ambiguous browser selector. The first combined run also found two failures in legacy Git tests. A Windows test fixture restored the full environment, removing empty Git values from child processes. The correction substitutes the infrastructure module's environment view only. An ordered six-test rerun including both Git cases passed before the full suite. No existing test was removed. Earlier migration fixtures now expect schema 11 and future-version rejection uses schema 12.

PyInstaller reported optional pycparser table modules and Windows UI Automation API-set names referenced by OpenConsole. Loopback SSH shutdown can generate socket reset diagnostics after the test peer disconnects. Clean installations, Linux execution, independent servers and physical multi-machine deployments remain unqualified.

## Changed files

| Area | Relative paths |
| --- | --- |
| Registry, provider interface and storage | `pascal/infrastructure.py`, `pascal/infra_core.py`, `pascal/infra_state.py` |
| Providers | `pascal/infra_docker.py`, `pascal/infra_kube.py`, `pascal/infra_cloud.py`, `pascal/infra_access.py`, `pascal/infra_local.py` |
| Shared integrations | `pascal/agents.py`, `pascal/cli.py`, `pascal/desktop.py`, `pascal/host.py`, `pascal/permissions.py`, `pascal/projects.py`, `pascal/store.py` |
| Frontend | `pascal/ui/infrastructure.js`, `pascal/ui/infrastructure.css`, `pascal/ui/app.js`, `pascal/ui/development.js`, `pascal/ui/index.html`, `pascal/ui/projects.js`, `pascal/ui/workspaces.js` |
| Tests and smoke runners | `tests/test_infrastructure.py`, `tests/infrastructure_smoke.py`, `tests/infrastructure_protocol_smoke.py`, `tests/infrastructure_distribution_smoke.py`, `tests/desktop_smoke.py`, `tests/windows_package_smoke.py` |
| Earlier schema fixtures and assertions | `tests/legacy_schema.py`, `tests/development_distribution_smoke.py`, `tests/security_distribution_smoke.py`, `tests/test_agents.py`, `tests/test_development.py`, `tests/test_execution_contract.py`, `tests/test_knowledge.py`, `tests/test_laboratory.py`, `tests/test_projects.py`, `tests/test_remote.py`, `tests/test_security.py` |
| Build and runtime | `requirements.txt`, `PASCAL-Worker.spec`, `packaging/portable.py`, `packaging/workers.py`. boto3 and Paramiko are workstation dependencies only. |
| Documentation | `README.md`, `docs/WORKER-SETUP.md`, `docs/INFRASTRUCTURE-WORKSPACE.md`, `docs/INFRASTRUCTURE-ARCHITECTURE.md`, `docs/PHASE-10-REPORT.md`, `docs/PHASE-10-TESTS.txt` |

## Release verification

Chrome and the native packaged Windows WebView2 desktop passed all ten module navigation checks, local metric collection, profile registration, reviewed YAML editing, CRLF preservation, execution history and filtering. Existing agent, knowledge, project, lab, terminal, replay refusal and worker checks passed. The standalone editor check covered 18 modes. The separate pytest demonstration includes an intentional skipped fixture outside the regression suite. WinVault storage, retrieval, deletion and isolation passed. Interrupted knowledge indexing showed no partial files and resumed with 181 files.

Schema 10 rollback and two extracted launches preserved all 56 earlier tables, SQLite integrity and foreign keys. Older schema 9 and 8 fixtures preserved 54 and 51 tables respectively. The enrolled controller and worker upgraded, reconnected with the same identity and retained scoped permissions. Two separate workers passed simultaneous loopback requests and selective revocation on Windows.

The Windows workstation archive has 2,895 files. Its CRC, membership and bytes match the unpacked release. Both binaries match 53 compiled Python modules each, and the package matches 22 UI assets and both debugger adapters. The archived Windows worker contains 129 members. The Linux source archive contains 31 files. The original main release matched all 946 files of the Phase 9 backup before publication. After the older desktop closed, 2,097 files were added or updated without removing existing paths. The main distribution and `dist/Phase-10` match by SHA-256 across 3,027 files including the archives. The Phase 9 backup is retained separately. These checks establish local file integrity. They do not establish publisher identity.

| Artifact relative to dist | SHA-256 |
| --- | --- |
| `PASCAL-Windows-x64.zip` | `52E64E98823E0B2C3F0253314A5DDA8110251201A6C832772B2CBD98E4ADCA9B` |
| `PASCAL-Worker-Linux-source.tar.gz` | `47EE7FF441574978D5CADB900C5007E29E56AA02A934A8B52F4ECDC03AD61270` |
| `PASCAL-Worker-Windows-x64.zip` | `4044B2751D3BD26DD85062FD60BC7ABCF21B37930D898456615525A3D42DB7DC` |
| `PASCAL-Worker/pascal-worker.exe` | `7C4FC72CCD06F275307E865A39326FC6A70F83DC2F2836356B8F09D3FB5564B2` |
| `PASCAL/PASCAL Workstation.exe` | `227CC81638BAB4CD46A8B522955060E0E3D5224298F78E5B8B480828B8CF4305` |
| `PASCAL/pascal.exe` | `84320FC02282DA1D611FEEFBD823485F5CA2995A0FE086974F4C4AD8C21B35B9` |

## Recommended next verification

Before using production targets, qualify the actual supported clients and credentials against disposable authorized infrastructure. Begin with read-only inspection, confirm redaction and authorization refusal, then independently verify a reversible change and its inverse. Test a physical Linux worker, external SSH host and the intended SQL engines separately. No further development phase has been started.
