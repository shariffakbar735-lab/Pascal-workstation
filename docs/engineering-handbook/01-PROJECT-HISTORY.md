# 01 Project History

[Handbook](README.md) · [Previous](00-PROJECT-OVERVIEW.md) · [Next](02-TECH-STACK.md)

## What can be reconstructed

[UNKNOWN] The desktop root has no .git directory or parent worktree available here. Its original commits, branches, tags, individual diffs, blame, rejected designs and author attribution cannot be reconstructed. The phase sequence below uses surviving engineering records. Today's module names and related tests are inspection anchors, not a claim that a particular line was introduced in that phase.

[DOCUMENTED] Early intent and baseline — [docs/PRODUCT.md](../../docs/PRODUCT.md) and [docs/EXECUTION-ARCHITECTURE.md](../../docs/EXECUTION-ARCHITECTURE.md) describe a workstation and shared execution architecture. [docs/PHASE-2-REPORT.md L48](../../docs/PHASE-2-REPORT.md#L48) records 21 baseline tests. The surviving code has engine, store, host and automation layers. A standalone Phase 0 audit and immutable Phase 1 source snapshot were not found. First appearance dates of individual features are [UNKNOWN].


## Phase 2A · Review authority

[DOCUMENTED] [docs/PHASE-2-REPORT.md](../../docs/PHASE-2-REPORT.md) · plan and related records —. Recorded suite — 50 passing. [docs/PHASE-2-REPORT.md L49](../../docs/PHASE-2-REPORT.md#L49). Approval alone cannot explain a lost process. Lifecycle follows.

[INFERRED] Problem at the preceding boundary — A shared dispatcher still needed action-specific consent. Engineering objective — Bind the exact caller, input and target to a single-use decision.

[SOURCE VERIFIED] Current implementation anchor — [pascal/permissions.py L751](../../pascal/permissions.py#L751). Persistence — 2 approvals and receipts. See [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) and related checks [tests/test_permissions.py](../../tests/test_permissions.py), [tests/vault_smoke.py](../../tests/vault_smoke.py).


## Phase 2B · Execution continuity

[DOCUMENTED] [docs/PHASE-2B-REPORT.md](../../docs/PHASE-2B-REPORT.md) · plan and related records [docs/PHASE-2B-PLAN.md](../../docs/PHASE-2B-PLAN.md). Recorded suite — 73 passing. [docs/PHASE-2B-REPORT.md L45](../../docs/PHASE-2B-REPORT.md#L45). A stopped process can leave external effects. Project scope comes next.

[INFERRED] Problem at the preceding boundary — A decision ledger could not reconstruct running work. Engineering objective — Persist attempts, parentage, events and recovery.

[SOURCE VERIFIED] Current implementation anchor — [pascal/lifecycle.py L195](../../pascal/lifecycle.py#L195). Persistence — 3 runs and keys. See [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) and related checks [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py).


## Phase 3 · Persistent projects

[DOCUMENTED] [docs/PHASE-3-REPORT.md](../../docs/PHASE-3-REPORT.md) · plan and related records [docs/PHASE-3-PLAN.md](../../docs/PHASE-3-PLAN.md). Recorded suite — 94 passing. [docs/PHASE-3-REPORT.md L52](../../docs/PHASE-3-REPORT.md#L52). Account-level isolation remains external. Agents reuse the identity.

[INFERRED] Problem at the preceding boundary — A global profile mixed unrelated work. Engineering objective — Register roots and partition documents, permissions and history.

[SOURCE VERIFIED] Current implementation anchor — [pascal/projects.py L390](../../pascal/projects.py#L390). Persistence — 4 projects and scoped keys. See [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) and related checks [tests/test_projects.py](../../tests/test_projects.py).


## Phase 4 · Supervised agents

[DOCUMENTED] [docs/PHASE-4-REPORT.md](../../docs/PHASE-4-REPORT.md) · plan and related records [docs/PHASE-4-PLAN.md](../../docs/PHASE-4-PLAN.md). Recorded suite — 122 passing. [docs/PHASE-4-REPORT.md L62](../../docs/PHASE-4-REPORT.md#L62). Planning remains rule based. Knowledge adds reusable evidence.

[INFERRED] Problem at the preceding boundary — Operators needed reusable assignments across project tools. Engineering objective — Version identities and schedule validated task graphs.

[SOURCE VERIFIED] Current implementation anchor — [pascal/orchestration.py L311](../../pascal/orchestration.py#L311). Persistence — 5 agents, grants and objectives. See [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) and related checks [tests/test_agents.py](../../tests/test_agents.py), [tests/agent_smoke.py](../../tests/agent_smoke.py).


## Phase 5 · Knowledge and memory

[DOCUMENTED] [docs/PHASE-5-REPORT.md](../../docs/PHASE-5-REPORT.md) · plan and related records [docs/PHASE-5-PLAN.md](../../docs/PHASE-5-PLAN.md). Recorded suite — 147 passing. [docs/PHASE-5-REPORT.md L87](../../docs/PHASE-5-REPORT.md#L87). Search depends on the active index. Remote identity is separate.

[INFERRED] Problem at the preceding boundary — Plans needed durable, attributable context. Engineering objective — Publish chunks under collection grants with retrieval profiles.

[SOURCE VERIFIED] Current implementation anchor — [pascal/knowledge.py L491](../../pascal/knowledge.py#L491). Persistence — 6 kb tables and FTS. See [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) and related checks [tests/test_knowledge.py](../../tests/test_knowledge.py), [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py), [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py).


## Phase 6 · Remote workers

[DOCUMENTED] [docs/PHASE-6-REPORT.md](../../docs/PHASE-6-REPORT.md) · plan and related records [docs/PHASE-6-PLAN.md](../../docs/PHASE-6-PLAN.md). Recorded suite — 168 passing. [docs/PHASE-6-REPORT.md L125](../../docs/PHASE-6-REPORT.md#L125). Loopback leaves cross-host behavior open. Network tools remain separately scoped.

[INFERRED] Problem at the preceding boundary — Local-only operations lacked machine identity. Engineering objective — Use enrollment and outbound polling with independent grants.

[SOURCE VERIFIED] Current implementation anchor — [pascal/transport.py L132](../../pascal/transport.py#L132). Persistence — 7 rm tables. See [17 Remote Workers](17-REMOTE-WORKERS.md) and related checks [tests/test_remote.py](../../tests/test_remote.py), [tests/machine_smoke.py](../../tests/machine_smoke.py), [tests/worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py).


## Phase 7 · Network laboratory

[DOCUMENTED] [docs/PHASE-7-REPORT.md](../../docs/PHASE-7-REPORT.md) · plan and related records —. Recorded suite — 189 passing. [docs/PHASE-7-REPORT.md L49](../../docs/PHASE-7-REPORT.md#L49). Platform visibility differs. Security assessments add review semantics.

[INFERRED] Problem at the preceding boundary — Individual observations lacked retained reports. Engineering objective — Standardize diagnostic policy, measurements and evidence.

[SOURCE VERIFIED] Current implementation anchor — [pascal/lab.py L258](../../pascal/lab.py#L258). Persistence — 8 network reports. See [12 Network Laboratory](12-NETWORK-LABORATORY.md) and related checks [tests/test_laboratory.py](../../tests/test_laboratory.py), [tests/laboratory_smoke.py](../../tests/laboratory_smoke.py), [tests/lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py).


## Phase 8 · Security laboratory

[DOCUMENTED] [docs/PHASE-8-REPORT.md](../../docs/PHASE-8-REPORT.md) · plan and related records —. Recorded suite — 215 passing. [docs/PHASE-8-REPORT.md L63](../../docs/PHASE-8-REPORT.md#L63). Rules have false positives. Later review adds verification labels.

[INFERRED] Problem at the preceding boundary — Diagnostic output needed findings and history. Engineering objective — Store scoped assessments with decisions and changes.

[SOURCE VERIFIED] Current implementation anchor — [pascal/security.py L350](../../pascal/security.py#L350). Persistence — 9 security records. See [13 Security Laboratory](13-SECURITY-LABORATORY.md) and related checks [tests/test_security.py](../../tests/test_security.py), [tests/test_security_review.py](../../tests/test_security_review.py), [tests/security_review_smoke.py](../../tests/security_review_smoke.py).


## Phase 9 · Development Workbench

[DOCUMENTED] [docs/PHASE-9-REPORT.md](../../docs/PHASE-9-REPORT.md) · plan and related records —. Recorded suite — 244 passing. [docs/PHASE-9-REPORT.md L38](../../docs/PHASE-9-REPORT.md#L38). External toolchains vary. Later work adds saved-text navigation.

[INFERRED] Problem at the preceding boundary — Editing and builds needed project-aware tools. Engineering objective — Bind editor, debugger, Git and process targets to project profiles.

[SOURCE VERIFIED] Current implementation anchor — [pascal/development.py L390](../../pascal/development.py#L390). Persistence — 10 dev profiles and reports. See [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) and related checks [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py).


## Phase 10 · Infrastructure

[DOCUMENTED] [docs/PHASE-10-REPORT.md](../../docs/PHASE-10-REPORT.md) · plan and related records —. Recorded suite — 276 passing. [docs/PHASE-10-REPORT.md L50](../../docs/PHASE-10-REPORT.md#L50). Provider fixtures limit qualification. Studio composes approved tools.

[INFERRED] Problem at the preceding boundary — Provider mutations needed stronger target checks. Engineering objective — Separate observed plans from approved application.

[SOURCE VERIFIED] Current implementation anchor — [pascal/infrastructure.py L215](../../pascal/infrastructure.py#L215). Persistence — 11 infra profiles and reports. See [14 Infrastructure Workspace](14-INFRASTRUCTURE-WORKSPACE.md) and related checks [tests/test_infrastructure.py](../../tests/test_infrastructure.py), [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py), [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py).


## Phase 11 · Automation and providers

[DOCUMENTED] [docs/PHASE-11-REPORT.md](../../docs/PHASE-11-REPORT.md) · plan and related records [docs/PHASE-11-ACCEPTANCE.md](../../docs/PHASE-11-ACCEPTANCE.md), [docs/PHASE-11-ARCHITECTURE.md](../../docs/PHASE-11-ARCHITECTURE.md), [docs/PHASE-11-PLAN.md](../../docs/PHASE-11-PLAN.md). Recorded suite — 298 passing. [docs/PHASE-11-REPORT.md L39](../../docs/PHASE-11-REPORT.md#L39). Order was confused with data flow. See 11.1.

[INFERRED] Problem at the preceding boundary — Saved sequences needed versions, setup and external runs. Engineering objective — Compile local graphs or publish supported Durable steps.

[SOURCE VERIFIED] Current implementation anchor — [pascal/studio.py L189](../../pascal/studio.py#L189). Persistence — 12 studio versions, triggers and receipts. See [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) and related checks [tests/test_studio.py](../../tests/test_studio.py), [tests/studio_smoke.py](../../tests/studio_smoke.py), [tests/studio_durable_smoke.py](../../tests/studio_durable_smoke.py).


## Phase 11.1 · Template repair

[DOCUMENTED] [docs/PHASE-11.1-REPORT.md](../../docs/PHASE-11.1-REPORT.md) · plan and related records —. Recorded suite — 301 passing. [docs/PHASE-11.1-REPORT.md L29](../../docs/PHASE-11.1-REPORT.md#L29). Old versions preserve old semantics. Plugins later contribute restricted transforms.

[INFERRED] Problem at the preceding boundary — The suffix used the original mixed-case input. Engineering objective — Select format explicitly as the native source on report.

[SOURCE VERIFIED] Current implementation anchor — [pascal/durable.py L25](../../pascal/durable.py#L25). Persistence — 12 unchanged. See [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) and related checks [tests/test_studio.py](../../tests/test_studio.py), [tests/studio_smoke.py](../../tests/studio_smoke.py), [tests/studio_durable_smoke.py](../../tests/studio_durable_smoke.py).


## Phase 12 · Extension SDK

[DOCUMENTED] [docs/PHASE-12-REPORT.md](../../docs/PHASE-12-REPORT.md) · plan and related records [docs/PHASE-12-ARCHITECTURE.md](../../docs/PHASE-12-ARCHITECTURE.md). Recorded suite — 325 passing. [docs/PHASE-12-REPORT.md L72](../../docs/PHASE-12-REPORT.md#L72). No arbitrary third-party Python execution. Presentation incorporates plugin entries.

[INFERRED] Problem at the preceding boundary — Expansion required a limited authoring format. Engineering objective — Load declarative packages, pin publishers and check grants.

[SOURCE VERIFIED] Current implementation anchor — [pascal/extensions.py L465](../../pascal/extensions.py#L465). Persistence — extension_schema 1. See [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) and related checks [tests/test_extensions.py](../../tests/test_extensions.py), [tests/extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [tests/extension_smoke.py](../../tests/extension_smoke.py).


## Phase 13 · Dual interface

[DOCUMENTED] [docs/PHASE-13-REPORT.md](../../docs/PHASE-13-REPORT.md) · plan and related records [docs/PHASE-13-ARCHITECTURE.md](../../docs/PHASE-13-ARCHITECTURE.md). Recorded suite — 334 passing. [docs/PHASE-13-REPORT.md L33](../../docs/PHASE-13-REPORT.md#L33). Hidden controls are not permissions. Security review uses the same shell.

[INFERRED] Problem at the preceding boundary — People needed alternate presentation with compatible workflows. Engineering objective — Apply Classic or Modern and independent experience settings.

[SOURCE VERIFIED] Current implementation anchor — [pascal/presentation.py L64](../../pascal/presentation.py#L64). Persistence — Preference fields in existing profile. See [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) and related checks [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py).


## Phase 14 · Defensive Review Edition

[DOCUMENTED] [docs/PHASE-14-REPORT.md](../../docs/PHASE-14-REPORT.md) · plan and related records —. Recorded suite — 347 passing. [docs/PHASE-14-REPORT.md L64](../../docs/PHASE-14-REPORT.md#L64). Apex, autonomous offensive agents and verified sandbox isolation absent.

[INFERRED] Problem at the preceding boundary — Assessments needed explicit human evidence decisions. Engineering objective — Record verification and generate review briefs.

[SOURCE VERIFIED] Current implementation anchor — [pascal/security.py L628](../../pascal/security.py#L628). Persistence — Existing security storage. See [13 Security Laboratory](13-SECURITY-LABORATORY.md) and related checks [tests/test_security.py](../../tests/test_security.py), [tests/test_security_review.py](../../tests/test_security_review.py), [tests/security_review_smoke.py](../../tests/security_review_smoke.py).


## Phase 15-16 · Operations and AI Engineering

[DOCUMENTED] [docs/PHASE-15-16-REPORT.md](../../docs/PHASE-15-16-REPORT.md) · plan and related records [docs/PHASE-15-16-ARCHITECTURE.md](../../docs/PHASE-15-16-ARCHITECTURE.md). Recorded suite — 361 passing. [docs/PHASE-15-16-REPORT.md L44](../../docs/PHASE-15-16-REPORT.md#L44). 347 existing plus 14 new. Model inference unqualified. GPU, automatic service recovery and comprehensive tracing limited.

[INFERRED] Problem at the preceding boundary — Run history and isolated tools lacked consolidated operational evidence. Engineering objective — Add health, links, snapshots, experiments and workbench refinements.

[SOURCE VERIFIED] Current implementation anchor — [pascal/operations.py L776](../../pascal/operations.py#L776). Persistence — op_schema 1, op and ai tables. See [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) and related checks [tests/test_operations.py](../../tests/test_operations.py), [tests/operations_smoke.py](../../tests/operations_smoke.py), [tests/operations_upgrade.py](../../tests/operations_upgrade.py).


## Distribution and separate histories

[DOCUMENTED] Windows setup and the static portal are represented by [packaging/windows/README.md](../../packaging/windows/README.md), [website/VERIFICATION.md](../../website/VERIFICATION.md) and [website/DEPLOYMENT.md](../../website/DEPLOYMENT.md). The portable ZIP remained a separate download. See the release and website chapters.

[GIT HISTORY] website/publish is a non-shallow main checkout tracking origin/main. The two observed commits were `338eef8004cfb7c1b2e6186b64c64c038008cf3d` on 2026-12-21 at 17:17:56 +0530, Classic desktop publication, and `c27a09dcadca5072cdf0a1949245b7ceb43460ed` at 18:16:25 +0530, 14 binary image changes. Blame on site.css lines 19–25 points to the first commit. No local website tags were found. Generated pages do not establish desktop source lineage.

[GIT HISTORY] build/durable11 is a shallow separate main checkout at `7b8d9f454310d444782f248b041ab909f465364d`. Its worker and recovery history belongs to the external engine. Earlier ancestry is unavailable locally.

## Future roadmap only

[DOCUMENTED] The supplied handover status says Phase 17 has not started. Final milestone work and further public release qualification remain prospective. A working site or a build folder does not establish completion of a later product phase.


## Repository checks

[GIT HISTORY] The publication origin is [pascal-website](https://github.com/shariffakbar735-lab/pascal-website). The service origin is [durable-workflow-engine](https://github.com/shariffakbar735-lab/durable-workflow-engine). Both inspected checkouts have main and origin/main, with no local tags observed. The service also records origin/HEAD. These local refs cannot establish un-fetched branches.

[INFERRED] Run the read-only commands below from the project root. Status checks the worktree. Branch and tag enumerate local references. Rev-parse identifies shallow history. Show enumerates the latest changed paths. Review remote URLs privately because other clones may have sensitive configuration.

```powershell
git --no-optional-locks status -sb
foreach ($tree in @('website/publish','build/durable11')) {
    git -C $tree branch -a
    git -C $tree tag --list
    git -C $tree rev-parse --is-shallow-repository
    git -C $tree show --stat -1
    git -C $tree remote -v
}
```

---

[Handbook](README.md) · [Previous](00-PROJECT-OVERVIEW.md) · [Next](02-TECH-STACK.md)
