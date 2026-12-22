# PASCAL Phase 5 implementation and verification report

**16 December 2026 · Windows x64 · Persistent Knowledge and Memory Architecture**

## 1. Release status

The consolidated local milestone is implemented and packaged. Keyword and full-text search, memory, source management, scheduling, supervision and access controls operate without an AI service. The Windows desktop and CLI were tested together against disposable profiles. The existing workstation database remained at schema 5 during development. It will upgrade when the new application first opens it. Back up the full data directory before that launch.

| Qualification | Finding |
|---|---|
| Implemented and verified locally | Collections, local indexing, project and agent grants, FTS5, memory revisions and review, CLI, desktop, scheduled and manual refresh, cancellation and recovery |
| Live platform verified | Windows Credential Manager from Python and packaged WebView2. Real local Git working tree, Windows filesystem, SQLite, browser, desktop and embedded PowerShell |
| Implemented with deterministic provider tests | Compatible embedding transport, index replacement, semantic and hybrid scoring and exclusion. Reviewed model context, fallback and agent lesson proposals |
| Partially supported | Public HTTPS page ingestion under conservative restrictions. Working-tree Git indexes reflect current disk bytes. Format support targets extracted text and selected structure |
| Live verification unavailable | Configured Local generation endpoint refused connections. No embedding provider was configured. Public page handling used fixtures. Clean-machine and other OS compatibility were not tested |
| Deferred | Third-party source adapters, live GitHub refresh, OCR, automatic reranking, unrestricted collection, remote or collaborative indexing and autonomous memory modification |

## 2. Architecture implemented

The existing Python, pywebview, WebView2 and HTML/CSS/JavaScript stack remains in place. Knowledge is an additional navigation group and an entry in the project workspace. Operator metadata requests use the existing desktop adapter. The shared execution registry handles `knowledge.sync`, `knowledge.search`, `knowledge.embed`, `knowledge.semantic` and `knowledge.accept`. These use the existing Phase 2A review ledger, Phase 2B run and cancellation services, Phase 3 project selection, Phase 4 claims and the existing scheduler. See [architecture, usage and recovery](KNOWLEDGE-ARCHITECTURE.md) and the [initial consolidated plan](PHASE-5-PLAN.md).

## 3. File inventory

Paths below are relative to the editable PASCAL project folder.

| Area | Added or modified files |
|---|---|
| New Python modules | `pascal/knowledge_schema.py`, `pascal/knowledge.py`, `pascal/documents.py`, `pascal/retrieval.py`, `pascal/embeddings.py`, `pascal/memory.py` |
| Integrated services | `pascal/store.py`, `pascal/projects.py`, `pascal/permissions.py`, `pascal/engine.py`, `pascal/jobs.py`, `pascal/lifecycle.py`, `pascal/automation.py`, `pascal/desktop.py`, `pascal/cli.py` |
| Agent supervision | `pascal/agents.py`, `pascal/agent_runtime.py`, `pascal/orchestration.py` |
| New workspace | `pascal/ui/knowledge.js` |
| Navigation and existing forms | `pascal/ui/index.html`, `pascal/ui/app.js`, `pascal/ui/workspaces.js`, `pascal/ui/projects.js`, `pascal/ui/agents.js` |
| Dependencies | `requirements.txt` adds pypdf and pathspec. The existing pyproject reads this file dynamically. The build used pypdf 7.4.0 and pathspec 1.1.1 |
| New checks | `tests/test_knowledge.py`, `tests/legacy_schema.py`, `tests/knowledge_smoke.py`, `tests/vault_smoke.py`, `tests/knowledge_recovery_smoke.py`, `tests/verify_distribution.py` |
| Existing checks | `tests/test_agents.py`, `tests/test_projects.py`, `tests/test_lifecycle.py`, `tests/test_execution_contract.py`, `tests/desktop_smoke.py`, `tests/windows_package_smoke.py` |
| Documentation | `README.md`, `docs/PHASE-5-PLAN.md`, `docs/KNOWLEDGE-ARCHITECTURE.md`, `docs/EXECUTION-ARCHITECTURE.md`, `docs/PHASE-5-REPORT.md` |
| Generated release | `dist/PASCAL/` including both executables, bundled runtime, UI, readme and licenses, and `dist/PASCAL-Windows-x64.zip` |

## 4. Storage and migration

The existing immediate SQLite migration advances version 5 to 6 with 13 application tables, one FTS5 virtual table, its internal SQLite structures, foreign keys, indexes and two maintenance triggers. Collection access, sources, manifests, current documents, chunks, memory history, vector profiles, vectors, sync runs, errors and retrieval history share the workstation store. A stable integer key keeps FTS mapping intact across VACUUM. The architecture guide lists every table, backup considerations and deletion behavior.

A disposable schema 5 database was generated using the actual Phase 4 executable with a project, seeded agents, a hash execution and a pending copy approval. A deliberate table conflict forced rollback. The prior schema version and all 20 legacy tables were preserved. Removing the conflict and initializing twice yielded schema 6, identical prior rows, a valid pending approval signature and no foreign-key errors. The automated suite also injects a failure after all migration statements. Older migration fixtures remove the new tables before reconstructing earlier schemas. The previous regression cases remain enabled.

## 5–7. Knowledge Manager, sources and ingestion

Knowledge Home shows collections, recent sources, synchronization, counts and a retrieval log. Collections supports naming, descriptions, priority, agent and project sharing, content inspection and metadata export. Knowledge Sources handles registration, type and path filters, processing limits, synchronization, inspection, pause, retry, reprocessing and removal. Knowledge Search supports filters, highlighted text, excerpts and citations. Memory Manager supports creation, history, correction, review, export, disablement and deletion.

Authorized inputs include individual files, directories, project roots, working trees of associated local Git repositories and restricted single public HTTPS pages. Text PDFs, main DOCX content, UTF-8 text, Markdown, HTML, CSV, JSON, JSON Lines, source and configuration formats are supported. Processing uses heading and paragraph splits, Python syntax and code patterns, PDF page boundaries, header-labelled CSV rows and configuration sections. Normalized offsets, page numbers, file paths, source and file versions and chunk IDs support citations. Size limits, duplicate suppression, ignore rules and sensitive-data checks run before publication. Empty and damaged documents generate issues.

## 8–9. Retrieval and embedding support

SQLite FTS5 supports words and exact phrases offline. Collection, source, selected workspace, path, section and format filters narrow the candidate set. Excerpts are ranked and deduplicated within a character budget. The audit stores opaque chunk IDs, method, scores, time and execution references without raw queries or snippets. Authorization is checked again on delivery to a waiting desktop.

Local loopback and compatible HTTPS embedding profiles are separate from generation. The implementation supports reviewed vector builds and queries, per-model versioning, normalized SQLite float vectors, cosine search and weighted hybrid ranking. A replacement must pass response validation and scope and chunk checks before becoming active. New and edited documents require an explicitly reviewed rebuild for vector coverage. Builds disclose all active owned text and memories in the scope, including private agent entries. Shared Global content stays out of a project's vector build. The deterministic transport tests establish the request and scoring logic. Real semantic relevance, provider interoperability and model quality remain unqualified.

## 10–11. Memory scopes and policy

Global, Project and Agent entries use explicit ownership and grants. Entries carry content, subject, category, reliability, importance, provenance, version, timestamps, optional expiry and state. Normalized duplicates are rejected. Subject and category collisions warn of conflicts. Important content edits require explicit confirmation. Pending agent lessons stay outside search until accepted through a single-use approval. Edits to pending lessons preserve review status. Active edits replace old representations. Disabling and deleting invalidate current FTS and vector entries. Versions remain until deletion. Expiry filters retrieval without physically purging records.

## 12. Synchronization

A manual pass or an opted-in local schedule uses the existing dispatcher and execution history. A pass detects changes via working-tree contents, SHA-256 and modification metadata. Successful snapshots preserve unchanged chunks. Obsolete files and associated vectors are removed atomically. Status includes discovered, pending, processing, indexed, partially indexed, failed, outdated and excluded. Scheduled refresh runs only while the desktop or CLI scheduler is active. URLs require manual review. Retry failures explicitly or at the next configured local interval. No watch service or autonomous directory scan runs by default.

In an independent check, the packaged CLI was terminated while indexing a disposable Git repository. On restart, recovery recorded an interrupted execution, paused the outdated source and exposed zero partial files. Manual resume and packaged sync indexed 181 files, ignored the excluded file, passed index consistency and returned the correct PDF page 2.

## 13–15. Isolation, sensitive data and agents

A project cannot retrieve another project's sources using guessed IDs. Global sharing requires explicit project IDs. Agent retrieval requires a live task claim, configured tool, current grant, project permission when scoped, and access to the item. Agent-private notes and collections are restricted to the selected agent and managing owner. Checks cover cross-project and cross-agent attempts, stale results after revocation, disabled memories, deleted vectors, untrusted delegated callers and withheld dependent findings.

The extractor rejects common secret assignments, provider tokens, private-key markers, connection strings and cloud credentials. A rejected file produces a location and a generic reason. Test markers were absent from chunks, FTS, memory, errors, retrieval history and run rows. These controls are heuristic. Keep credentials and sensitive documents outside inputs, protect local data and review each disclosure. Copies exported or transmitted before revocation cannot be withdrawn.

Agent Monitor accepts a primary search task or a supplementary query. Results are limited to six excerpts and 4,000 excerpt characters. Model analysis is reviewed through the existing agent operation. The test that revoked access during review confirmed zero provider calls. Primary searches with zero hits skip inference. Linked citations remain inspectable. Successful tasks may propose private inferred lessons with project, agent, objective, task and execution provenance. No automatic promotion occurs.

## 16. Windows credential vault

The installed Windows WinVaultKeyring backend was exercised with random test credentials under disposable project IDs. The live checks passed creation and retrieval, separate references, a different purpose, wrong origin, wrong project, retrieval in a fresh Python process, revocation, externally missing key handling and deletion. UTF-8 and UTF-16LE scans found no test values in the disposable application data files. The packaged desktop created a real Windows entry, an independent keyring lookup matched, the reference listing omitted the secret, deletion removed the entry and the packaged SQLite scan found no plaintext marker. Test entries were cleaned up. No real user secret was printed or used.

## 17. Live AI qualification

The authorized Global Local endpoint was configured at `http://127.0.0.1:11434/v1`. The limited synthetic generation request and a model catalog probe both failed with connection refused. This verifies the unavailable-service condition. It does not establish live authentication, model availability, basic generation, structured output, provider tool calling, live timeout behavior or live failover. No other provider credentials were requested or created. No real embedding service was configured.

An existing compatible loopback HTTP fixture and controlled responses exercised model handling, invalid JSON, timeout, fallback and reviewed edits. Phase 5 added a deterministic HTTP embedding fixture covering vector generation, dimension checks, hybrid ranking, HTTP 429 and safe replacement. Robots restrictions and HTML extraction used controlled fixtures. Live public site compatibility remains unverified.

## 18. Test results

The baseline suite passed **122 of 122** in 185.504 seconds. The final `python -m unittest discover -s tests -v` run passed **147 of 147** in 155.994 seconds with zero failures, errors or skips.

| Suite | Passed |
|---|---:|
| Agents | 28 |
| Execution contracts | 5 |
| Knowledge and memory | 25 |
| Lifecycle | 23 |
| Permissions | 29 |
| Projects | 21 |
| Workstation | 16 |
| **Total** | **147** |

Ruff E9, F and I checks passed. All 40 Python package and test files passed formatting checks. Node syntax checks passed for the UI JavaScript files. The build environment reported no broken dependencies. Live vault, browser, migration, process interruption and packaging checks are additional to the 147 unit and integration tests.

## 19. Desktop, CLI and packaging

* Installed Chrome passed the source desktop smoke test across all workspaces, compact layout, palette, terminal, workflow, approvals, execution history, progress and cancellation, project configuration and switching, custom agent creation, project Research Agent inspection and a two-agent objective. Knowledge checks covered registration, indexing, citation, escaped previews, memory, disabled state, deletion and preservation of the original file.
* Verified the previous archive against all 172 files before replacement. The Command Center render function matched after newline normalization. The stylesheet, icons and two SVGs matched byte-for-byte.
* Python 3.11.9 and PyInstaller 6.22.3 built both Windows executables. Native WebView2 passed the project and agent checks, knowledge workflow and WinVault checks. The packaged CLI returned both hits from a desktop-created document and memory and verified index consistency. The CLI and desktop produced identical digests. Reviewed copying ran once, replay failed, byte progress appeared, an outside-project path was denied, and embedded PowerShell returned 2954.
* The replacement ZIP passed CRC and file-list checks. All 175 files matched the tested directory byte-for-byte. All 13 bundled UI files matched source. Each executable's 24 embedded application modules matched code compiled from the tested Python source.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| [Windows desktop](../dist/PASCAL/PASCAL%20Workstation.exe) | 8,513,394 | `28C4C1414042A58DB19F06998E265374A1D7AFB45A0D4BBB24CA7723C13D23A5` |
| [Windows CLI](../dist/PASCAL/pascal.exe) | 8,518,514 | `0F9195DC00011ADC8A43D48C52CABCD603F25574FB5A4F9205680F982374D7F2` |
| [Portable ZIP](../dist/PASCAL-Windows-x64.zip) | 31,540,208 | `1145E1F6B9291837B4579CABBD6B2E45F2D446E96532DCC3114F4751EA9CCB6D` |

## 20. Limitations and deferred work

* The current OS account and local runtime are trusted. SQLite knowledge text is readable. Regex checks do not guarantee secret detection. Prior backups, WAL pages, approved outputs and exports may retain copies after deletion. This release has no independent security audit.
* Working-tree hashes track local Git bytes. Remote GitHub synchronization, generic database and API connectors, automatic discovery, OCR, full preservation of complex layouts and optional reranking remain future work. URL reads are intentionally narrow. Third-party parsers run in-process. Large inputs can require narrowing or splitting.
* Character budgets do not measure exact model tokens. Builds support up to 4,000 active local chunks per scope. Semantic lookup uses a linear vector scan. External changes become visible on synchronization. Cooperative cancellation cannot retract a network transmission or guarantee immediate interruption of a parser.
* PyInstaller warned about `pycparser.lextab`, `pycparser.yacctab` and the OpenConsole dependencies `ext-ms-win-uiacore-l1-1-0.dll` and `ext-ms-win-uiacore-l1-1-1.dll`. Native smoke tests passed on this host. Clean-machine and cross-platform compatibility remain unverified.
* No distributed or collaborative indexing, enterprise federation, cloud hosting, external knowledge marketplace, advanced multimodal or graph reasoning, unrestricted crawler or autonomous memory rewriting was implemented.

## 21. Recommended next milestone

Follow the [roadmap](EXECUTION-ARCHITECTURE.md) with a read-only remote worker pilot. Require authenticated enrollment, revocable machine identity, project-specific grants, execution correlation and disconnect recovery. Keep knowledge local by default. Qualify a user-selected live text and embedding service before enabling any broader model disclosure. No remote execution work was started.
