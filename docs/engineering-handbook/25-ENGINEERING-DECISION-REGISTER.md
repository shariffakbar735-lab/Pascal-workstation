# 25 Engineering Decision Register

[Handbook](README.md) · [Previous](24-WEBSITE-AND-DEPLOYMENT.md) · [Next](26-SECURITY-THREAT-MODEL.md)

## ADR-01 · Review authority

[DOCUMENTED] Phase 2 · [docs/PHASE-2-REPORT.md](../../docs/PHASE-2-REPORT.md). Approval alone cannot explain a lost process. Lifecycle follows.

[SOURCE VERIFIED] Bind the exact caller, input and target to a single-use decision. [pascal/permissions.py L751](../../pascal/permissions.py#L751) · [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md). Status — active within stated scope.

[INFERRED] A shared dispatcher still needed action-specific consent. Narrow review reduces replay risk but adds interaction and key recovery costs.


## ADR-02 · Execution continuity

[DOCUMENTED] Phase 2B · [docs/PHASE-2B-REPORT.md](../../docs/PHASE-2B-REPORT.md). A stopped process can leave external effects. Project scope comes next.

[SOURCE VERIFIED] Persist attempts, parentage, events and recovery. [pascal/lifecycle.py L195](../../pascal/lifecycle.py#L195) · [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md). Status — active within stated scope.

[INFERRED] A decision ledger could not reconstruct running work. A ledger exposes partial outcomes but imposes writes and retention work.


## ADR-03 · Persistent projects

[DOCUMENTED] Phase 3 · [docs/PHASE-3-REPORT.md](../../docs/PHASE-3-REPORT.md). Account-level isolation remains external. Agents reuse the identity.

[SOURCE VERIFIED] Register roots and partition documents, permissions and history. [pascal/projects.py L390](../../pascal/projects.py#L390) · [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md). Status — active within stated scope.

[INFERRED] A global profile mixed unrelated work. Stable IDs survive name changes but complicate every query.


## ADR-04 · Supervised agents

[DOCUMENTED] Phase 4 · [docs/PHASE-4-REPORT.md](../../docs/PHASE-4-REPORT.md). Planning remains rule based. Knowledge adds reusable evidence.

[SOURCE VERIFIED] Version identities and schedule validated task graphs. [pascal/orchestration.py L311](../../pascal/orchestration.py#L311) · [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md). Status — active within stated scope.

[INFERRED] Operators needed reusable assignments across project tools. Explicit edges enable inspection but limit fluid replanning.


## ADR-05 · Knowledge and memory

[DOCUMENTED] Phase 5 · [docs/PHASE-5-REPORT.md](../../docs/PHASE-5-REPORT.md). Search depends on the active index. Remote identity is separate.

[SOURCE VERIFIED] Publish chunks under collection grants with retrieval profiles. [pascal/knowledge.py L491](../../pascal/knowledge.py#L491) · [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md). Status — active within stated scope.

[INFERRED] Plans needed durable, attributable context. Citations improve provenance but require version invalidation.


## ADR-06 · Remote workers

[DOCUMENTED] Phase 6 · [docs/PHASE-6-REPORT.md](../../docs/PHASE-6-REPORT.md). Loopback leaves cross-host behavior open. Network tools remain separately scoped.

[SOURCE VERIFIED] Use enrollment and outbound polling with independent grants. [pascal/transport.py L132](../../pascal/transport.py#L132) · [17 Remote Workers](17-REMOTE-WORKERS.md). Status — active within stated scope.

[INFERRED] Local-only operations lacked machine identity. Outbound polling simplifies reachability but delays cancellation.


## ADR-07 · Network laboratory

[DOCUMENTED] Phase 7 · [docs/PHASE-7-REPORT.md](../../docs/PHASE-7-REPORT.md). Platform visibility differs. Security assessments add review semantics.

[SOURCE VERIFIED] Standardize diagnostic policy, measurements and evidence. [pascal/lab.py L258](../../pascal/lab.py#L258) · [12 Network Laboratory](12-NETWORK-LABORATORY.md). Status — active within stated scope.

[INFERRED] Individual observations lacked retained reports. Uniform reports enable comparison but can discard oversized detail.


## ADR-08 · Security laboratory

[DOCUMENTED] Phase 8 · [docs/PHASE-8-REPORT.md](../../docs/PHASE-8-REPORT.md). Rules have false positives. Later review adds verification labels.

[SOURCE VERIFIED] Store scoped assessments with decisions and changes. [pascal/security.py L350](../../pascal/security.py#L350) · [13 Security Laboratory](13-SECURITY-LABORATORY.md). Status — active within stated scope.

[INFERRED] Diagnostic output needed findings and history. Durable evidence enables later review but can retain sensitive metadata.


## ADR-09 · Development Workbench

[DOCUMENTED] Phase 9 · [docs/PHASE-9-REPORT.md](../../docs/PHASE-9-REPORT.md). External toolchains vary. Later work adds saved-text navigation.

[SOURCE VERIFIED] Bind editor, debugger, Git and process targets to project profiles. [pascal/development.py L390](../../pascal/development.py#L390) · [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md). Status — active within stated scope.

[INFERRED] Editing and builds needed project-aware tools. Scoped paths reduce misdirection but builds still trust project code.


## ADR-10 · Infrastructure

[DOCUMENTED] Phase 10 · [docs/PHASE-10-REPORT.md](../../docs/PHASE-10-REPORT.md). Provider fixtures limit qualification. Studio composes approved tools.

[SOURCE VERIFIED] Separate observed plans from approved application. [pascal/infrastructure.py L215](../../pascal/infrastructure.py#L215) · [14 Infrastructure Workspace](14-INFRASTRUCTURE-WORKSPACE.md). Status — active within stated scope.

[INFERRED] Provider mutations needed stronger target checks. Revalidation catches drift but a plan can expire.


## ADR-11 · Automation and providers

[DOCUMENTED] Phase 11 · [docs/PHASE-11-REPORT.md](../../docs/PHASE-11-REPORT.md). Order was confused with data flow. See 11.1.

[SOURCE VERIFIED] Compile local graphs or publish supported Durable steps. [pascal/studio.py L189](../../pascal/studio.py#L189) · [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md). Status — active within stated scope.

[INFERRED] Saved sequences needed versions, setup and external runs. Reuse of the coordinator keeps authorization shared but external state can diverge.


## ADR-12 · Template repair

[DOCUMENTED] Phase 11.1 · [docs/PHASE-11.1-REPORT.md](../../docs/PHASE-11.1-REPORT.md). Old versions preserve old semantics. Plugins later contribute restricted transforms.

[SOURCE VERIFIED] Select format explicitly as the native source on report. [pascal/durable.py L25](../../pascal/durable.py#L25) · [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md). Status — modified for new templates, legacy versions retained.

[INFERRED] The suffix used the original mixed-case input. Explicit source preserves legacy intent but old workflows need manual repair.


## ADR-13 · Extension SDK

[DOCUMENTED] Phase 12 · [docs/PHASE-12-REPORT.md](../../docs/PHASE-12-REPORT.md). No arbitrary third-party Python execution. Presentation incorporates plugin entries.

[SOURCE VERIFIED] Load declarative packages, pin publishers and check grants. [pascal/extensions.py L465](../../pascal/extensions.py#L465) · [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md). Status — active within stated scope.

[INFERRED] Expansion required a limited authoring format. Declarative input reduces code exposure but excludes arbitrary libraries.


## ADR-14 · Dual interface

[DOCUMENTED] Phase 13 · [docs/PHASE-13-REPORT.md](../../docs/PHASE-13-REPORT.md). Hidden controls are not permissions. Security review uses the same shell.

[SOURCE VERIFIED] Apply Classic or Modern and independent experience settings. [pascal/presentation.py L64](../../pascal/presentation.py#L64) · [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md). Status — active within stated scope.

[INFERRED] People needed alternate presentation with compatible workflows. A shared shell avoids backend drift but CSS changes can affect both modes.


## ADR-15 · Defensive Review Edition

[DOCUMENTED] Phase 14 · [docs/PHASE-14-REPORT.md](../../docs/PHASE-14-REPORT.md). Apex, autonomous offensive agents and verified sandbox isolation absent.

[SOURCE VERIFIED] Record verification and generate review briefs. [pascal/security.py L628](../../pascal/security.py#L628) · [13 Security Laboratory](13-SECURITY-LABORATORY.md). Status — active within stated scope.

[INFERRED] Assessments needed explicit human evidence decisions. Human interpretation adds accountability but limits automation.


## ADR-16 · Operations and AI Engineering

[DOCUMENTED] Phase 15-16 · [docs/PHASE-15-16-REPORT.md](../../docs/PHASE-15-16-REPORT.md). 347 existing plus 14 new. Model inference unqualified. GPU, automatic service recovery and comprehensive tracing limited.

[SOURCE VERIFIED] Add health, links, snapshots, experiments and workbench refinements. [pascal/operations.py L776](../../pascal/operations.py#L776) · [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md). Status — active within stated scope.

[INFERRED] Run history and isolated tools lacked consolidated operational evidence. Local sampling keeps evidence close but cannot measure an entire fleet.


## Reading decisions correctly

The reports establish context. Implementation anchors establish current choices. Benefits, costs and reconstructed requirements are engineering interpretations except where explicitly quoted by a record. [UNKNOWN] Original alternatives and reasons for rejecting them are unavailable unless identified below. A visible choice of two interfaces or delivery formats establishes supported alternatives, not the history of a procurement decision.


## ADR-17 · Language

[SOURCE VERIFIED] Active — Python package with two entry points. [pyproject.toml L13](../../pyproject.toml#L13).

[INFERRED] Requirement — Maintain desktop and CLI behavior together. One codebase requires a Python runtime and import discipline.


## ADR-18 · Webview

[SOURCE VERIFIED] Active — pywebview and Windows WebView2 with a browser branch. [pascal/desktop.py L680](../../pascal/desktop.py#L680).

[INFERRED] Requirement — Reuse browser UI with native dialogs. HTML iteration is fast but runtime availability matters.


## ADR-19 · Registry

[SOURCE VERIFIED] Active — Decorators register Tool and handler separately. [pascal/engine.py L98](../../pascal/engine.py#L98).

[INFERRED] Requirement — Avoid per-client handler lists. Discoverable metadata costs import-order sensitivity.


## ADR-20 · Dispatch

[SOURCE VERIFIED] Active — Normalize and validate at a shared dispatcher. [pascal/engine.py L233](../../pascal/engine.py#L233).

[INFERRED] Requirement — Enforce common contracts. Consistency concentrates regression impact.


## ADR-21 · Storage

[SOURCE VERIFIED] Active — SQLite WAL and immediate migration lock. [pascal/store.py L45](../../pascal/store.py#L45).

[INFERRED] Requirement — Start without a database daemon. Simple local delivery still serializes writers.


## ADR-22 · Credentials

[SOURCE VERIFIED] Active — Use scoped keyring references. [pascal/providers.py L322](../../pascal/providers.py#L322).

[INFERRED] Requirement — Avoid storing service secrets in configuration. Profile backup cannot restore external vault entries.


## ADR-23 · Models

[SOURCE VERIFIED] Active — Share endpoint discovery and branch on wire formats. [pascal/assistant.py L78](../../pascal/assistant.py#L78).

[INFERRED] Requirement — Accommodate differing protocols. A new chat protocol may need separate experiment support.


## ADR-24 · Distribution

[SOURCE VERIFIED] Active — One PyInstaller collection and two executables. [PASCAL.spec L18](../../PASCAL.spec#L18).

[INFERRED] Requirement — Support CLI and desktop offline. Shared assets simplify parity but names matter.


## ADR-25 · Installer

[SOURCE VERIFIED] Active — Compile the pinned archive with Inno Setup. [packaging/windows/build.py L26](../../packaging/windows/build.py#L26).

[INFERRED] Requirement — Offer per-user installation alongside portable use. Reuses verified payload but requires independent installer checks.


## ADR-26 · Publication

[SOURCE VERIFIED] Active — Generate static HTML and verify pinned artifacts. [website/build.py L15](../../website/build.py#L15).

[INFERRED] Requirement — Distribute without workstation backend hosting. Simple hosting requires synchronized manifest updates.

---

[Handbook](README.md) · [Previous](24-WEBSITE-AND-DEPLOYMENT.md) · [Next](26-SECURITY-THREAT-MODEL.md)
