# 30 Glossary

[Handbook](README.md) · [Previous](29-RESUME-AND-INTERVIEW-GUIDE.md) · [Next](31-SOURCE-FILE-INDEX.md)

[INFERRED] Short definitions interpreted in this application. Follow each chapter for source evidence.

| Term | Plain explanation | Study |
|---|---|---|
| AES-GCM | Authenticated encryption used for protected material and snapshots. Recovery needs the correct key. | [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) |
| API boundary | A contract across which a caller passes data. POST /api separates the DOM from Python. | [32 Api And Component Reference](32-API-AND-COMPONENT-REFERENCE.md) |
| Application lifecycle | Startup, active ownership and shutdown of Desktop, the server and background work. | [04 Application Startup](04-APPLICATION-STARTUP.md) |
| Artifact | A built deliverable such as a ZIP, installer or static asset with a specific digest. | [23 Build Packaging And Release](23-BUILD-PACKAGING-AND-RELEASE.md) |
| Asynchronous execution | Submission returns a handle before the job finishes. collectRun uses that handle. | [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) |
| Authentication | Establish which session or machine is speaking. | [17 Remote Workers](17-REMOTE-WORKERS.md) |
| Authorization | Decide whether that identity may act on this resource now. | [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) |
| CSS design system | Reusable colors, dimensions, selectors and component states that keep views consistent. | [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) |
| Capability | A specific required power, such as network.access. Effective policy can still deny it. | [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) |
| Concurrency | Work overlaps in time. Two approval consumers can race even on a single machine. | [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) |
| ContextVar | A value associated with the current execution context. Scope must survive asynchronous handoffs correctly. | [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) |
| Cryptographic signature | Evidence that bytes were signed with a particular key. A publisher pin supplies a separate trust decision. | [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) |
| DAG | A directed acyclic graph. Completed prerequisites unlock eligible tasks. | [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) |
| Database migration | A controlled change to persistent structure, checked against a known version. | [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) |
| Dependency injection | Supply a collaborator to a component, such as passing Jobs and a stop event to Coordinator. | [08 Agents And Orchestration](08-AGENTS-AND-ORCHESTRATION.md) |
| Desktop bridge | Authenticated loopback requests from the webview to Python. Native dialogs require a native window. | [04 Application Startup](04-APPLICATION-STARTUP.md) |
| Distributed execution | Two independently failing systems coordinate work through messages and receipts. | [17 Remote Workers](17-REMOTE-WORKERS.md) |
| Epoch | A changing selection number used to reject stale frontend requests. | [07 Projects And Isolation](07-PROJECTS-AND-ISOLATION.md) |
| Event-driven architecture | A listener responds when a user or timer produces an event. Follow a delegated click in app.js. | [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) |
| FTS5 | SQLite full text index used for lexical candidates. Its shadow tables are engine managed. | [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) |
| Fixture | Controlled test data or environment that makes an assertion repeatable. | [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) |
| Frontend state | Current selection, cached pages and preferences used to render the interface. | [20 Ui And Frontend Engineering](20-UI-AND-FRONTEND-ENGINEERING.md) |
| HMAC | A keyed integrity check for data shared inside the profile. It does not hide the data. | [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) |
| Idempotency | Recognize a repeated intent using a stable key. The key alone cannot prevent every external effect. | [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) |
| Lease | A time-bound claim on external worker activity that can expire when a worker disappears. | [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) |
| Message passing | Exchange structured commands or observations instead of sharing live objects, as in worker polling. | [17 Remote Workers](17-REMOTE-WORKERS.md) |
| Mock | A substitute collaborator. Its response cannot prove an external service works. | [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) |
| Model context | The actual prompt and supplied evidence for one call, distinct from all saved knowledge. | [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md) |
| Observability | Reconstruct behavior from measurements, events and correlated evidence. | [18 Operations And Observability](18-OPERATIONS-AND-OBSERVABILITY.md) |
| PTY | Terminal interface to a child shell. It can execute programs under the local account. | [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) |
| Persistent workflow | A saved definition and execution evidence that outlive a process. A worker must still recover pending work. | [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) |
| Plugin registry | A scoped set of contributions resolved by identity and live grants. | [16 Plugin Ecosystem](16-PLUGIN-ECOSYSTEM.md) |
| Process isolation | Separate address spaces limit direct memory sharing. A child with the same user may still access the same files. | [11 Development Workbench](11-DEVELOPMENT-WORKBENCH.md) |
| Queue | Waiting work behind an admission limit. A full queue can reject a new run. | [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) |
| RAG | Retrieval augmented generation. Find permitted evidence and include selected text in a model request. | [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) |
| Receipt | A persistent record of a specific decision or dispatch. Check its owner and type before drawing conclusions. | [06 Permissions And Security](06-PERMISSIONS-AND-SECURITY.md) |
| Reconciliation | Determine what happened at the target when local history is uncertain. | [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) |
| Rollback | Restore an earlier compatible state. SQL rollback and undoing an external effect are different operations. | [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) |
| Smoke test | A narrow end-to-end path chosen to detect gross integration failures. | [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) |
| State machine | A set of allowed transitions. lifecycle.move checks a run before recording its next state. | [05 Core Execution Engine](05-CORE-EXECUTION-ENGINE.md) |
| Thread | A flow of control sharing a process and memory. The HTTP server uses handler threads. | [04 Application Startup](04-APPLICATION-STARTUP.md) |
| Tool calling | A structured request to use a capability. Model output is only a proposal until execution is authorized. | [09 Ai Provider Architecture](09-AI-PROVIDER-ARCHITECTURE.md) |
| Transaction | A group of changes committed together or rolled back. Schema changes share a write boundary. | [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) |
| Vector embedding | Numeric representation of content. Compare only under compatible embedding profiles. | [10 Knowledge Memory And Rag](10-KNOWLEDGE-MEMORY-AND-RAG.md) |
| WAL | SQLite write-ahead log. Recent committed pages may still be outside the main file. | [19 Database And Persistence](19-DATABASE-AND-PERSISTENCE.md) |
| WebView2 | The Windows browser runtime used to display the native workstation UI. | [04 Application Startup](04-APPLICATION-STARTUP.md) |
| Worker process | A separate executor, either a PASCAL peer or a Durable consumer. Their protocols differ. | [17 Remote Workers](17-REMOTE-WORKERS.md) |

---

[Handbook](README.md) · [Previous](29-RESUME-AND-INTERVIEW-GUIDE.md) · [Next](31-SOURCE-FILE-INDEX.md)
