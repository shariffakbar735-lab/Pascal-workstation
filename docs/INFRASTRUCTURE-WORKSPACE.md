# Infrastructure Workspace operator guide

## First launch

1. Close the desktop, CLI sessions and workers. Back up the entire folder identified by **Settings → Storage** and any separate worker home while closed. The default controller folder is `%LOCALAPPDATA%\PASCAL`. Preserve the existing OS account, vault and project files. Do not put the backup in the program directory.
2. Keep the Phase 9 binaries in a separate folder. Extract the whole Windows archive into an empty directory or use the verified `dist/PASCAL` folder. Keep `_internal` beside both executables. Install Microsoft Edge WebView2 Runtime if missing.
3. Start **PASCAL Workstation.exe**. The desktop and CLI automatically migrate their selected store to schema 11. Do not open the upgraded store with older binaries. To revert, close everything, preserve the new store separately, and restore the matching closed backup and prior application together.
4. Open **Containers → Infrastructure Workspace**, **Projects → Infrastructure Workspace** or search for a module with **Ctrl K**. Select an existing project to work with its files, databases and grants. Start with **Sample local health**. Opening the dashboard reads saved records and client availability. It does not sign in to external services.
5. Enable only required global and project permissions. Use a nonproduction target for the first live provider check. Name profiles distinctly and verify the active account, environment and exact target at each review.

## Infrastructure Dashboard

Filter profiles by environment, group by provider or environment and search for resources. Select a profile to open its manager. The latest sample links to its source. Refresh reads saved state and the Phase 6 registry. Request a new inspection for a new observation. A profile is a named reference scoped to operator, PASCAL project or Global, and workstation hostname. Revocation removes this reference and invalidates prior plans. Reusing a name generates a different revision. Historical evidence remains until cleared or pruned.

A detected executable or SDK is only a prerequisite. A saved profile is configuration. A successful provider response demonstrates access for that request at its timestamp. Action permissions can differ even on the same account. Check **Execution History** for activity in progress, denials and outcomes requiring reconciliation. A remote worker's connected state comes from its authenticated heartbeat. An SSH test is a short session and closes immediately.

## CLI operation and supervised automation

From the extracted PASCAL folder the following commands read this workspace's registry and request a local health sample.

~~~powershell
.\pascal.exe infra.home
.\pascal.exe infra.inspect --profile Local --action Health
~~~

For a reviewed operation the first call returns a pending approval ID. Inspect it in PASCAL or use the same CLI account, project and arguments. The following PowerShell example shows the approval and resubmission pattern for a project. Substitute the actual project and approval IDs.

~~~powershell
.\pascal.exe --project <project-id> infra.inspect --profile Local --action "Project configurations"
.\pascal.exe --project <project-id> approvals review <approval-id>
.\pascal.exe --project <project-id> infra.inspect --profile Local --action "Project configurations" --approval-id <approval-id>
~~~

Use the provider action names and field labels from `infra.home`. Parameters are `--resource`, `--option` and `--file` as applicable. Use `infra.plan` for changes, then `infra.report --report <plan-run>` to retrieve the proposed effect. `infra.apply --report <plan-run> --confirm "<exact displayed text>"` starts a separate review. After approval repeat the exact apply request with its approval ID. Do not put secret material on a command line.

Scripts may prepare requests, read receipts and pause at each review. An approval for an inspection or preflight cannot approve a subsequent change. Workflow, scheduled, plugin and agent callers cannot bypass the local operator interface to make live infrastructure calls. The existing worker workflow contract remains separate.

## Provider capability matrix

| Source | Prerequisite | Inspection | Reviewed change |
| --- | --- | --- | --- |
| Workstation | Local account | CPU sample, memory and disk bytes, service status, processes, interfaces, environment names, project logs and files | Existing supported configuration file |
| Docker | Trusted Docker CLI on PATH and local engine permission, Compose v2 for projects | Engine, containers, logs, usage, images, layers, networks, volumes, Compose | Container lifecycle, build, pull, image removal, network and volume lifecycle, selected Compose actions |
| Kubernetes | Trusted kubectl on PATH, supported kubeconfig | Context, API version, nodes, workloads, events, logs, rollout and resource details | Restart, scale, apply one manifest, undo deployment |
| AWS | Bundled boto3, named credentials, STS, IAM and region | Identity, EC2 and networking, S3 metadata, IAM, EKS and CloudWatch | One EC2 instance tag after a successful dry run |
| Windows or Linux worker | Phase 6 enrollment and explicit per-machine operation grant | System info and short health samples when supported | No deployment or shell |
| SSH | Bundled Paramiko, verified host fingerprint and key held by an SSH agent | Test, server version, SFTP directory and regular-file metadata | New project file from a bounded SFTP download |
| Database | Project Database Explorer profile and vault entry if needed | Health, size, version, schema, metrics and authorized project log | New SQLite backup or separately reviewed SQL in Development Workbench |

## Docker Manager

Register a Docker profile and environment. The provider targets the standard local named pipe on Windows or Unix socket on Unix. It never starts the daemon, elevates access, selects a remote Docker endpoint or changes contexts. Inspect Engine, Containers and Usage first. Container detail includes state, image, network membership, ports and variable names. Logs are bounded. Images expose tags, sizes and layer metadata. Pull and build require an explicit tag.

For a build use a dedicated project subdirectory containing a Dockerfile and only the material to send to Docker. Use UTF-8 text, at most 150 files, 512 KiB per file and 4 MiB total. Hidden files, ignore files, links and detected secrets are rejected. All admitted files go to an isolated build directory. Inspect their content, base images and commands first. A build runs code with the authority of the local Docker installation.

Inspect Networks or Volumes before removing anything. System or nonempty networks and attached or non-local volumes are refused. No force or automatic prune. Stop a container before removal. Back up persistent data independently before considering volume removal. There is no general undelete.

**Compose projects** lists local projects. Use the exact project name, optional service and project-relative file for status, logs, configuration or operations. Supported files are self-contained service definitions with images or `build: .`. Includes, host mounts, external files, interpolation, implicit environment imports and privileged options are excluded. Rebuild stages the reviewed directory. Up runs without a build. Verify the project name even if the file has no explicit name. See [Docker Compose](https://docs.docker.com/reference/cli/docker/compose/), [container inventory](https://docs.docker.com/reference/cli/docker/container/ls/), [statistics](https://docs.docker.com/reference/cli/docker/container/stats/) and [volume listing](https://docs.docker.com/reference/cli/docker/volume/ls/).

## Kubernetes Manager

Choose **Read context names** to review the current context and available names from `~/.kube/config`. Register each context and namespace separately. Switching the selected PASCAL profile leaves kubectl's global context alone. Use a trusted, single-document kubeconfig with HTTPS, embedded CA and either a static token or embedded client certificate and key. Exec plugins, insecure TLS, external references and proxy options are excluded. Keep the original file protected.

Use Cluster for API version, nodes for availability, and the resource menus for pods, deployments, ReplicaSets, StatefulSets, DaemonSets, Jobs, CronJobs, services, ingress, namespaces, PVs and PVCs. Enter a name to inspect projected details. Secrets and ConfigMaps return metadata columns. Fetch pod logs by name and optional container. Use events and rollout status to check a change.

Scale with a workload name and an option such as `deployments:3` or `statefulsets:2`. Apply accepts one explicit-namespace Deployment, StatefulSet, Service, Job or nonsensitive ConfigMap. Review the desired document and projected live differences. This projection omits arbitrary live annotations, environment values and data. Preflight requests a server dry run. The API server performs final validation and admission on submission. Privileged or secret-bearing templates are restricted. Check the context, API URL, namespace, resource name and impact. Undo requires a retained deployment revision and restores its template only. Check [context selection](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/) and [kubectl authorization](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/).

## Cloud Infrastructure Manager

Register a named AWS shared credentials entry, the expected 12-digit account and a region. Manage credentials outside PASCAL. The adapter selects only the requested entry in `~/.aws/credentials`, including a session token if supplied. It does not perform SSO login, role chaining, credential-process execution or instance metadata fallback. Temporary credentials must be refreshed externally. Use a least-privilege profile. Each request starts with STS identity verification. Select **Identity** before inventory.

Regional EC2 views cover instances, VPCs, subnets, groups, Elastic IPs and EBS. Use exact identifiers to narrow inventory. S3 supports bucket listing, prefix listing and object headers with expected-owner checks, excluding content and user metadata. Some AWS services operate globally. IAM views show users, roles, policies, attached role policies and projected policy statements. EKS shows clusters and details. CloudWatch supports log groups, recent events and EC2 CPU aggregates over a requested 1–1440 minute window. Views are bounded first-page samples. Missing permissions are possible even after identity succeeds.

Review all requests for API costs. Tagging requires an instance ID and a non-sensitive `Key=value`. A dry run must confirm permission, and the principal, account and current tag digest must still match before writing. Tags can trigger cost allocation, access changes or automation. No resource provisioning or cloud deployment is provided. See [AWS credentials](https://boto3.amazonaws.com/v1/documentation/api/latest/guide/credentials.html), [caller identity](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/sts/client/get_caller_identity.html) and [S3 inventory](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3/client/list_buckets.html).

## Remote Server Manager and SSH

Enroll Windows or Linux workers through [Machine Manager](WORKER-SETUP.md). Grant only the required operation for this project. Select a machine for identity, status, last contact, capability metadata and recent runs. The two health actions use the original reviewed remote tool. Service, process and network lists in this module apply to the local workstation. A worker without those operations cannot supply them. Use Remote Worker Monitor for task evidence, cancellation and reconciliation.

For SSH, independently verify the server public key fingerprint with the server administrator. Supply that SHA256 fingerprint and the selected public key fingerprint from your local SSH agent, together with the hostname or IP, port and username. Never paste a password or private key. A mismatch stops the connection before offering an identity. Investigate rotations independently. Revoke the old registration before registering a changed pin. Profile revocation does not remove a key from the server. See [Paramiko transport](https://docs.paramiko.org/en/stable/api/transport.html).

Use an authorized absolute SFTP path for a directory or file. A download preflight reads up to 512 KiB to bind content and metadata. The apply step checks the source again and exclusively creates a new project file. Check for confidential content and treat downloads as untrusted. Upload, port forwarding and remote shell commands are unavailable.

## Database Infrastructure Manager

Create the SQLite, PostgreSQL or MySQL profile in [Development Workbench](DEVELOPMENT-WORKBENCH.md) first. Use its exact project vault credential for a server. Register the profile name in Infrastructure. Health and schema checks use fixed read-only queries. Server metrics depend on privileges. SQLite shows file size, local storage, pages and quick check. PostgreSQL reports visible activity counters and MySQL reports visible sessions and table storage. Server filesystem free space, server backups and inaccessible logs are unknown.

For SQLite backups choose a read and write profile, a new project database filename and a secure location. Inspect the backup receipt and quick check, especially after interruptions. Use **Profiles, vault and reviewed SQL** for explicit administrative SQL subject to the existing controls. There is no automatic restore or migration of application databases.

## Infrastructure Configuration Manager

Open a project and choose Project configurations, then Open configuration using a relative path. Use the editor to validate and preview changes. Supported formats include YAML, JSON, TOML, INI and assignments. Dockerfile instructions and Terraform delimiters receive structural checks. Run the relevant provider validators separately before deployment. No Terraform apply or OS-wide environment mutation is performed. Secrets, private paths, aliases and oversized files may be refused. Use the project vault for credentials. Only variable names are reported for the local process.

## Deployment and Rollback Manager

Select a target profile and operation or use a provider manager. Preflight requires its own approval and can contact the target. Inspect the exact profile, environment, resource, projected prior state, intended change, artifact digest or tag, commit when available and impact. The signed apply approval is separate. Type the confirmation shown in the plan and choose **Review and apply**. Plans expire after 15 minutes and are consumed once. Retained history is required for deployment plans.

Check status and fresh logs after the command returns. A command receipt does not establish long-term health. For supported container state changes, workload scale and deployment revisions, **Plan rollback** proposes a separate operation with fresh checks and approvals. Data, images, credentials and external side effects are not restored. Use **Cancel execution** for an ongoing request and **Execution History** for unresolved effects. If the endpoint may have committed, inspect it before planning another change. No deployment handler exists for the Phase 6 worker or generic AWS deployments.

## Logs and Monitoring Center

Choose a profile and inspection. Docker, Kubernetes, CloudWatch and authorized application or database log files supply bounded samples. Use the machine controls for worker results. Filter historical records by source, collection time, outcome or search text. Open Details to search within a sample, filter by severity text, compare the preceding matching operation, or export a report. Collection time and provider event time can differ. Refresh is manual. No background telemetry service runs. Review the sample for sensitive business data before sharing or exporting.

**Knowledge and agents** publishes only record metadata to an owned collection, with a machine-bound source and run reference. Register provider documentation separately in Knowledge Manager. Grant `infra.evidence` to a selected agent in Agent Manager and explicitly allow it in the project. Updated templates do not silently upgrade existing agents. Start the proposed supervised objective in Agent Monitor and review its evidence request. Additional agents can analyze the selected evidence under their own grants. Treat logs and provider text as untrusted. Only an operator can turn a proposal into a reviewed change.
