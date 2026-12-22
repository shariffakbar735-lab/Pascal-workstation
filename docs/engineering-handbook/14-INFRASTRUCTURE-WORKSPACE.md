# 14 Infrastructure Workspace

[Handbook](README.md) · [Previous](13-SECURITY-LABORATORY.md) · [Next](15-AUTOMATION-AND-DURABLE.md)

[SOURCE VERIFIED] A profile selects a provider and approved configuration. Bind the concrete target, permit only the relevant operation and compute impact. Docker/Compose, Kubernetes, cloud, local inventory and access adapters have different dependency and trust requirements. Inspect each bind function before assuming a shared field means the same thing. [pascal/infrastructure.py L47](../../pascal/infrastructure.py#L47) [pascal/infra_docker.py L205](../../pascal/infra_docker.py#L205) [pascal/infra_kube.py L145](../../pascal/infra_kube.py#L145) [pascal/infra_cloud.py L80](../../pascal/infra_cloud.py#L80) [pascal/infra_local.py L184](../../pascal/infra_local.py#L184) [pascal/infra_access.py L67](../../pascal/infra_access.py#L67).

### Example change review

A user chooses a registered target and requests a plan. prepare compares current binding with prior evidence. Review the concrete impact. Apply still goes through action authorization. perform records the provider result or an unconfirmed effect. A supported inverse supplies input for another reviewed change. It cannot guarantee restoration. Keep the report and reconcile against provider state if a response is lost. [pascal/infrastructure.py L215](../../pascal/infrastructure.py#L215) [pascal/infrastructure.py L278](../../pascal/infrastructure.py#L278) [pascal/infrastructure.py L334](../../pascal/infrastructure.py#L334) [pascal/infrastructure.py L303](../../pascal/infrastructure.py#L303).

[DOCUMENTED] Phase 10 describes a 15-minute plan and independent approval. Its provider verification matrix identifies CLI fixtures and external gaps. [docs/PHASE-10-REPORT.md L33](../../docs/PHASE-10-REPORT.md#L33).

### Maintenance exercise

[INFERRED] Read a fixture that changes provider state between plan and apply. Locate the binding comparison and verify that a new plan is required. When adding an adapter, test stale state, missing dependencies, unknown outcome and report redaction independently.

**Tests to read**  [tests/test_infrastructure.py](../../tests/test_infrastructure.py), [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Provider by provider

[SOURCE VERIFIED] These are implementation boundaries. The historical qualification column summarizes the linked [DOCUMENTED] Phase 10 results. No live provider was invoked for this handbook.

| Adapter and source | Prerequisite and calls | Output and failure modes | Historical scope |
|---|---|---|---|
| [pascal/infra_local.py L251](../../pascal/infra_local.py#L251) | OS account, local inventory and project files | Metrics and local evidence. Inaccessible resources can leave partial data. | Windows samples [docs/PHASE-10-REPORT.md L37](../../docs/PHASE-10-REPORT.md#L37) |
| [pascal/infra_docker.py L251](../../pascal/infra_docker.py#L251) | Docker CLI and local engine access, registry credentials where required. Listing, inspection and Compose commands. | Container, image and resource summaries. Require new review after binding drift. | CLI fixtures, no live Docker qualification [docs/PHASE-10-REPORT.md L38](../../docs/PHASE-10-REPORT.md#L38) |
| [pascal/infra_kube.py L188](../../pascal/infra_kube.py#L188) | kubectl, exact context and namespace, HTTPS and embedded CA with static authentication. Resource reads, logs and reviewed changes. | Projected metadata. Unsupported credential execution and sensitive manifests rejected. | Configuration and CLI fixtures [docs/PHASE-10-REPORT.md L39](../../docs/PHASE-10-REPORT.md#L39) |
| [pascal/infra_cloud.py L102](../../pascal/infra_cloud.py#L102) | Named shared credentials file entry, boto3, region and STS get_caller_identity. EC2 descriptions, S3 listings and selected reviewed tags. | Compare actual account before regional calls. Missing profile, rejected account and IAM errors are distinct. | SDK models and offline checks [docs/PHASE-10-REPORT.md L40](../../docs/PHASE-10-REPORT.md#L40) |
| [pascal/infra_access.py L35](../../pascal/infra_access.py#L35) | Registered authenticated machine, grants and capabilities. Reuse remote worker controls. | Recent jobs and samples. Stale worker state may prevent dispatch. | Windows loopback [docs/PHASE-10-REPORT.md L41](../../docs/PHASE-10-REPORT.md#L41) |
| [pascal/infra_access.py L85](../../pascal/infra_access.py#L85) | Paramiko transport, pinned host fingerprint and one selected local agent key. SFTP metadata and new-file transfer. | Reject changed host or absent identity. Never assume an interrupted transfer completed. | Local protocol harness [docs/PHASE-10-REPORT.md L42](../../docs/PHASE-10-REPORT.md#L42) |
| [pascal/infra_local.py L302](../../pascal/infra_local.py#L302) | Database Explorer profile, SQLite or appropriate database driver and scoped credential. Health, metadata and backup operations. | Inspect read-only results. A backup target must be safe. Review writes via the existing workbench. | Local SQLite and fixtures for server routing [docs/PHASE-10-REPORT.md L43](../../docs/PHASE-10-REPORT.md#L43) |
| [pascal/infra_local.py L105](../../pascal/infra_local.py#L105) | Scoped project data, format checks and diff before save. | Digest conflict requires reread. Structural validation does not execute deployment code. | Local approved file change [docs/PHASE-10-REPORT.md L44](../../docs/PHASE-10-REPORT.md#L44) |
| [pascal/infrastructure.py L334](../../pascal/infrastructure.py#L334) | Reviewed deployment input and target. Action-specific provider call. | Retain outcome and conditional inverse. Unconfirmed effects block blind retries. | Selected local changes [docs/PHASE-10-REPORT.md L45](../../docs/PHASE-10-REPORT.md#L45) |
| [pascal/infrastructure.py L67](../../pascal/infrastructure.py#L67) | Scoped profiles and reports. Filter existing evidence before export. | Logs describe a bounded time window. Inspect redaction. | Local evidence and monitoring [docs/PHASE-10-REPORT.md L46](../../docs/PHASE-10-REPORT.md#L46) |

---

[Handbook](README.md) · [Previous](13-SECURITY-LABORATORY.md) · [Next](15-AUTOMATION-AND-DURABLE.md)
