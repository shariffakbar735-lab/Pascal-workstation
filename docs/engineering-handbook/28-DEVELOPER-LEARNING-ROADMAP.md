# 28 Developer Learning Roadmap

[Handbook](README.md) · [Previous](27-TROUBLESHOOTING-RUNBOOK.md) · [Next](29-RESUME-AND-INTERVIEW-GUIDE.md)

[INFERRED] Use a private development copy and a fresh PASCAL_DATA_DIR. Follow these eight stages in order. Write down a prediction before running anything and explain any mismatch. Commands assume the environment in [21 Command And Script Reference](21-COMMAND-AND-SCRIPT-REFERENCE.md). Replace placeholder values only with your own test resources. The study does not require a paid provider, real worker or deployment.


## 1 · Application

Prerequisite — Python imports and PowerShell paths. Read [00 Project Overview](00-PROJECT-OVERVIEW.md) → [02 Tech Stack](02-TECH-STACK.md) → [04 Application Startup](04-APPLICATION-STARTUP.md).

Source order — [workstation.py](../../workstation.py) → [pascal/desktop.py L656](../../pascal/desktop.py#L656) → [pascal/store.py L39](../../pascal/store.py#L39) → [pascal/cli.py L427](../../pascal/cli.py#L427)

```powershell
python -m pascal gui --browser
```

**Exercise** — Start in a disposable profile. Trace creation of Desktop, server and first state request. Close the parent with Ctrl+C.

**Pass criterion** — Explain which file persisted and why a new session gets a new URL.

**Common mistake** — Editing the extracted distribution confuses source and artifacts.


## 2 · UI

Prerequisite — HTML, CSS specificity, DOM events and promises. Read [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) → [32 Api And Component Reference](32-API-AND-COMPONENT-REFERENCE.md) → [G Change And Extension Examples](appendices/G-CHANGE-AND-EXTENSION-EXAMPLES.md).

Source order — [pascal/ui/index.html](../../pascal/ui/index.html) → [pascal/ui/workstation.css](../../pascal/ui/workstation.css) → [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120) → [pascal/ui/app.js L344](../../pascal/ui/app.js#L344) → [pascal/presentation.py L64](../../pascal/presentation.py#L64)

```powershell
python -m pascal gui
```

**Exercise** — Add the study button in a private copy. Toggle both interfaces and change the label without changing its action.

**Pass criterion** — Trace POST, job collection and returned output. Explain what persists on reopen.

**Common mistake** — Attaching another listener on every refresh duplicates requests.


## 3 · Backend

Prerequisite — Python callables, decorators, validation and exceptions. Read [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) → [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) → [I Tool Catalogue](appendices/I-TOOL-CATALOGUE.md).

Source order — [pascal/toolkit.py L185](../../pascal/toolkit.py#L185) → [pascal/engine.py L98](../../pascal/engine.py#L98) → [pascal/engine.py L233](../../pascal/engine.py#L233) → [pascal/jobs.py L29](../../pascal/jobs.py#L29)

```powershell
python -m pascal run hash.text --text Atlas
```

**Exercise** — Change only the existing tool description in a scratch copy. Test a rejected algorithm and then the original valid input.

**Pass criterion** — Show CLI metadata, validation failure and unchanged valid digest. Restore the description.

**Common mistake** — Calling the Python handler directly bypasses the path being tested.


## 4 · Database and permissions

Prerequisite — SQL, transactions, identifiers and basic integrity checks. Read [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) → [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) → [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) → [C Database Schema](appendices/C-DATABASE-SCHEMA.md).

Source order — [pascal/store.py L39](../../pascal/store.py#L39) → [pascal/permissions.py L751](../../pascal/permissions.py#L751) → [pascal/permissions.py L847](../../pascal/permissions.py#L847) → [tests/test_permissions.py L226](../../tests/test_permissions.py#L226)

```powershell
python -m unittest discover -s tests -p test_permissions.py -v
```

**Exercise** — Trace one approved operation into its receipt and run. Compare policy change and duplicate consumption.

**Pass criterion** — Explain why two reviewers cannot cause two handler dispatches and why a missing key stops reuse.

**Common mistake** — Confusing a valid session with authorization for a specific file.


## 5 · AI and agents

Prerequisite — HTTP JSON, DAGs and document search. Read [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) → [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md) → [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md).

Source order — [pascal/agents.py L193](../../pascal/agents.py#L193) → [pascal/orchestration.py L166](../../pascal/orchestration.py#L166) → [pascal/agent_runtime.py L157](../../pascal/agent_runtime.py#L157) → [pascal/retrieval.py L98](../../pascal/retrieval.py#L98)

```powershell
python -m pascal agents list
```

**Exercise** — Configure a Tools only agent in the study profile. Inspect a local read plan without an inference request.

**Pass criterion** — Explain assignment, model choice, retrieval scope and an unavailable grant independently.

**Common mistake** — A provider catalogue is not proof that a model can run.


## 6 · Automation and distributed state

Prerequisite — Step order, durable identifiers and recovery. Read [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) → [17 Remote Workers](17-REMOTE-WORKERS.md) → [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md).

Source order — [pascal/studio.py L400](../../pascal/studio.py#L400) → [pascal/durable.py L25](../../pascal/durable.py#L25) → [build/durable11/backend/app/tasks.py L186](../../build/durable11/backend/app/tasks.py#L186) → [pascal/remote.py L141](../../pascal/remote.py#L141)

```powershell
python -m unittest discover -s tests -p test_studio.py -v
```

**Exercise** — Run the full local example in chapter 15. Trace the alternate native chain on paper including a lost response.

**Pass criterion** — Predict all three observations and show why an absent native source changes the outcome.

**Common mistake** — A dependency is not a data binding. A new nonce is a new intent.


## 7 · Advanced subsystems

Prerequisite — Scopes, adapters, reports and process boundaries. Read [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) → [12 Network Laboratory](12-NETWORK-LABORATORY.md) → [13 Security Laboratory](13-SECURITY-LABORATORY.md) → [14 Infrastructure Workspace](14-INFRASTRUCTURE-WORKSPACE.md) → [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) → [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md).

Source order — [pascal/extensions.py L155](../../pascal/extensions.py#L155) → [pascal/development.py L339](../../pascal/development.py#L339) → [pascal/security.py L350](../../pascal/security.py#L350) → [pascal/operations.py L169](../../pascal/operations.py#L169)

```powershell
python -m pascal_sdk check pascal_sdk/examples/clean-lines.pascal.json
```

**Exercise** — Trace a local Operations sample from the workspace to op_samples. Compare with plugin manifest validation and infrastructure review.

**Pass criterion** — Identify the view, operation, scope filter, evidence table and cleanup rule.

**Common mistake** — A signed package is not evidence of least privilege.


## 8 · Maintenance

Prerequisite — Testing, release control, backup and diagnosis. Read [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) → [23 Build Packaging And Release](23-BUILD-PACKAGING-AND-RELEASE.md) → [24 Website And Deployment](24-WEBSITE-AND-DEPLOYMENT.md) → [25 Engineering Decision Register](25-ENGINEERING-DECISION-REGISTER.md) → [26 Security Threat Model](26-SECURITY-THREAT-MODEL.md) → [27 Troubleshooting Runbook](27-TROUBLESHOOTING-RUNBOOK.md) → [33 Verification And Limitations](33-VERIFICATION-AND-LIMITATIONS.md).

Source order — [tests/test_execution_contract.py](../../tests/test_execution_contract.py) → [PASCAL.spec](../../PASCAL.spec) → [packaging/portable.py](../../packaging/portable.py) → [website/build.py L343](../../website/build.py#L343)

```powershell
python -m unittest discover -s tests -v
```

**Exercise** — Make the small local change in appendix G and add one success and one rejection test. Build in a clean release copy using appendix B. Extract to another folder and rerun the CLI plus native smoke.

**Pass criterion** — Compare source and frozen output, launch both interfaces and verify all hashes. Produce a private release note and stop before publishing.

**Common mistake** — A passing source suite cannot prove correct packaging.

---

[Handbook](README.md) · [Previous](27-TROUBLESHOOTING-RUNBOOK.md) · [Next](29-RESUME-AND-INTERVIEW-GUIDE.md)
