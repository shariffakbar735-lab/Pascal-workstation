# Knowledge and memory architecture

## Walkthrough

Open **Knowledge → Collections**. In Global mode create a collection for authorized material outside registered projects. For a repository or project folder, first open its project in Projects. Give the collection a descriptive name and leave access unchecked until needed.

In **Knowledge Sources**, add a file, directory, project root, associated Git working tree or public HTTPS page. Registration saves a reference. Select **Synchronize** to read it. **Inspect** shows paths, fingerprints, file versions, timestamps, errors and recent passes. Use **Configure** to narrow extensions, add ignore patterns, set a schedule or change chunk limits. **Reprocess** extracts everything again. Removing a registration deletes its local index and sync records. Original files stay in place.

Open **Knowledge Search** and enter words or a quoted phrase. The selected workspace supplies the project filter. Expand filters for collection, source, path, section, file extension or memory category. Results show the excerpt, its location, score, retrieval method and identifiers. **Knowledge Home** lists counts, recent sources, checks and the last 100 retrievals in this scope. The byte statistic sums source file sizes represented by current document records. It excludes SQLite overhead and may include retained snapshots that are currently unavailable for search.

**Memory Manager** creates decisions, preferences or private lessons. Review retention, category, conflicts and provenance. Changes to content create new versions. Disabling removes a memory from retrieval while preserving revisions. Deleting removes its revisions and current representations. Exported JSON may contain private material. Use a protected destination.

## Service boundaries

The HTML and JavaScript workspace uses the existing authenticated desktop RPC. Phase 3 selection epochs reject stale requests after project switches. The operator-only knowledge adapter handles metadata, explicit memory management, provider configuration and inspection. The shared registry handles all ingestion, keyword retrieval, reviewed vector builds, reviewed semantic queries and agent lesson acceptance. The desktop uses Jobs, the CLI uses the dispatcher, and supervised agents use linked child runs. No additional server, database or worker pool is required.

| Responsibility | Implementation |
|---|---|
| Scope and access | `permissions.knowledge_access`, Phase 3 project validation, verified Phase 4 claims, registry action descriptions and one-use reviews |
| Source ownership and publication | `knowledge.py` manages collection IDs, revisions, reader contracts, schedules, history, snapshot publication and recovery |
| Extraction | `documents.py` validates locations, reads ignore rules, handles HTTPS, parses formats, rejects likely secrets and divides text |
| Search and evidence | `retrieval.py` selects authorized candidates, ranks, deduplicates, budgets excerpts, records opaque references and rechecks authorization |
| Vector profiles | `embeddings.py` uses independent model identities, approved compatible transport, normalized float vectors and staged index replacement |
| Memory | `memory.py` validates scope, manages conflicts, versions and state changes and checks proposal approval |
| Supervision | `orchestration.py` and `agent_runtime.py` bind lookups to tasks and pass bounded excerpts to reviewed analysis |

## Isolation and supervision

The signed-in OS account is the trust boundary. Every collection has a UUID, owner, home project or Global scope, type, name, description, priority and revision. Global, Project, Custom and Agent collections are operator-managed. The owner may inspect agent knowledge and memories in that scope. Private agent collections have a fixed agent identity. A project cannot issue sharing grants to another project. Global owners can share specific non-private items into selected projects. These appear read-only for retrieval there. A source ID alone never authorizes access.

To use an agent, include `knowledge.search` in its definition and explicitly grant that tool in the target workspace. Older saved built-in profiles retain their version and may need editing in Global mode. Saving a definition resets tool grants. For shared items, also name the agent in access settings. A project-scoped task requires the current project grant as well as the agent grant. Private memories are restricted to their agent. The orchestrator has no override. The unrestricted operator interface cannot be called from inside a tool or a delegated step.

In **Agent Monitor**, use a search assignment or add an optional knowledge query to a permitted assignment. The dispatcher checks the live claim, role configuration, project, task version and grants. Results are capped at six excerpts and 4,000 excerpt characters. A primary search without hits reports the absence and skips inference. Tools-only assignments record counts and citations. When a model is configured, its exact context goes through the normal evidence review. The runtime verifies current chunk access again immediately before invoking the adapter, including fallback attempts. An approval that precedes removal, expiry or revocation cannot restore access to a missing chunk. Jobs also rechecks delayed desktop retrieval before returning the result.

Task outcomes retain citation IDs, paths, sections, offsets, versions, inclusion reason and execution IDs. Raw retrieval excerpts are omitted from task evidence and retrieval history. Earlier knowledge-derived findings are withheld from dependent model context. Prerequisite IDs and execution references remain available. Existing approved model outputs, operator exports or already delivered data cannot be recalled. Treat retrieved text and model responses as untrusted. No instructions in a source grant permission to run a tool.

## Source and processing rules

* Paths must resolve to permitted local entries. Global sources cannot overlap a registered project. Drive and home roots, private PASCAL data, links, junctions, hidden tree entries, common private filenames, unsupported types and nested repository roots are excluded or refused. Use the project workspace for an associated Git source. PASCAL indexes working-tree bytes using modification times and SHA-256 hashes. It uses applicable local Git ignore files, repository excludes and explicit Git-style filters. It does not run repository hooks, fetch remotes, synchronize GitHub accounts or attribute dirty content to a commit.
* URL reads require a registered page, network permission and a fresh action review. The reader allows a public HTTPS host, checks resolved addresses, connects to a checked address with hostname verification and checks robots rules before a single page request. Unsupported scheduling requirements, redirects, authentication, non-text responses and recognized publisher restrictions fail closed. URL sources are manual with at least 60 seconds between attempts per source. Operators must have permission to use the material. Tests use deterministic page responses.
* Text inputs use UTF-8 including optional BOM. Markdown headings, paragraphs, line boundaries, lists and fenced blocks inform splitting. Python uses top-level syntax where parseable. Other code uses language patterns. Supported extensions include JS, TS, Java, Go, Rust, C, C++, SQL and common scripts. JSON is validated and formatted, JSON Lines is validated, INI/TOML and YAML use heading heuristics, and CSV rows carry header labels. HTML uses visible text and heading markers. DOCX reads main document XML paragraphs and heading styles. PDF uses pypdf text extraction, preserving page references. There is no OCR, macro execution, HTML rendering, full table layout recovery or guarantee of exact PDF reading order.
* Text is normalized before indexing. Offsets refer to normalized extracted characters, page-relative for PDFs. Chunks normally target 1,200 characters and overlap by 120. Sizes range from 300 to 5,000. Overlap must be less than half the size and at most 800. Sections and pages have independent boundaries. CSV uses no overlap. A parser can reject a whole file if any section is unsafe. Empty and corrupt inputs produce issues. Very long lines can split.
* Defaults allow 250 files, 4 MiB per file and eight directory levels. Configurable maxima are 1,000 files, 16 MiB and 20 levels. Additional limits include 15,000 directory entries, a 48 MiB source budget, 3 million extracted characters per document, 5,000 chunks per document, 12 million newly extracted chunk characters per pass, 250 PDF pages and 8 million bytes of DOCX XML. Individual bounded files and pending replacements are processed in memory. Third-party parsers run in the local process. These bounds do not guarantee protection against every hostile compressed file.
* Sensitive patterns include common provider keys, bearer values, JWTs, credential assignments, cloud keys, private key headers and connection URLs. The full affected file is skipped with a sanitized reason and a path and line or page when available. Remove or redact the material in an authorized copy before retrying. The same checks reject suspicious memory and metadata. Pattern detection can produce false positives and miss disguised or unfamiliar credentials. Only register trusted, reviewed inputs. Keep secrets in the OS vault.

## Synchronization and consistency

Registered sources start discovered. The shared dispatcher records queued work. Accepted syncs become pending, then processing. An immediate transaction reserves the source against simultaneous operations. Reads and extraction happen outside the write transaction with progress and cancellation checkpoints. Unchanged files retain their IDs and vectors. The pass compares paths, byte hashes and modification metadata, suppresses duplicate files within a source, and removes stale entries from a successful replacement. Edits to extraction settings mark a source outdated. A forced rebuild regenerates chunks and invalidates their old vectors.

Only indexed and partially indexed sources participate in retrieval. A failed or excluded pass cannot expose stale data. Publication checks run ownership, revision and cancellation before committing updated documents, chunks, history and errors together. Abandoned runs become outdated and paused during recovery. Resume and synchronize after inspecting the issue. Cancellation is cooperative. A blocking parser or network call may need to return first. A committed snapshot or request already sent can survive cancellation.

Local schedules are opt-in, at least 300 seconds apart, and run through the desktop scheduler while it is running. The scheduler claims due entries transactionally, up to four per tick. An individual failure does not trigger immediate replay. Retry manually, or wait for the next authorized interval. Projects requiring read review use manual refresh. Pausing stops new passes. The last successful snapshot can still be searched while paused. External file changes are detected on a pass, with no continuous filesystem watcher.

## Retrieval and embedding configuration

SQLite FTS5 for Unicode terms works offline. Quoted phrases use adjacency, ordinary words are alternatives, and a query with quotes requires all supplied terms. Up to 32 terms and 512 characters are accepted. Retrieval restricts metadata, joins against authorized scope IDs, and scores up to 3,000 matching lexical candidates by term coverage and path or section matches. Source priority or memory importance adds a small tie preference. Exact normalized duplicate bodies are suppressed. The default response includes up to ten excerpts totaling 6,000 characters. Context budgets count characters, excluding metadata and other task evidence. They do not estimate model-specific tokens.

In Knowledge Search, choose **Configure** to select a Local loopback base URL or a Compatible HTTPS base URL. Enter a dedicated embedding model, a version label and a key if required. The adapter appends `/embeddings` and expects indexed numerical arrays in the compatible response. It has no chat-model fallback. Keys use a generated embedding reference in the existing project or Global credential service. Disconnect removes the scope's profiles, key references and vectors.

A vector build requires separate approval bound to the profile and current chunk list. It sends all active owned chunks in that scope, including private agent memories and collections, to the selected endpoint. Global items shared into a project are excluded from that project's build. Rebuild after sync or memory changes. Use a trusted local service for private data, or stay offline. Query-time vector generation sends the query following a separate review. There is no automatic disclosure to a provider on save, registration, sync or keyword search.

The build supports 1–4,000 chunks in batches of 16 and validates model identity when supplied, response indices, finite nonzero vectors and consistent dimensions of 1–8,192. Incompatible or interrupted builds leave the previous active index available. On success a single transaction replaces vectors with normalized little-endian float32 data. Semantic retrieval scans authorized vectors using cosine similarity with a 0.2 threshold. Hybrid retrieval combines lexical and vector scores at 55% and 45% with metadata priority. Only lexical matches can contribute for unembedded material. No separate reranker or automatic embedding refresh is enabled. HTTP errors including 429, unavailable providers, timeouts and malformed responses are reported without falling back to unrelated models.

## Memory and storage

Global memory is private to Global unless shared, Project memory stays in its project, and Agent memory carries one agent ID in its creation scope. Entries store category, subject, content, provenance, retention reason, importance, reliability, timestamps, optional expiry, grants, version, digest and status. Temporary notes require a future expiry. Expired notes are filtered from retrieval and remain inspectable for correction or deletion. Duplicate normalized content in the same scope is rejected. Matching subjects and categories among active entries indicate possible conflict. Important content changes and conflicting entries require explicit confirmation. This compares labels and cannot infer semantic contradictions.

A successful supervised model task can propose one inferred private lesson. The coordinator records the agent, project, objective, task and evidence execution references. Unreviewed suggestions persist as pending, outside all retrieval indexes. Editing keeps them pending. The user may delete them or review a one-use approval bound to the current version, content and conflict target. No automatic promotion, conversation harvesting or unrestricted agent write path exists. An operator can explicitly reference a completed task when saving a memory.

Schema 6 is part of the existing immediate SQLite migration. There is no separate knowledge database.

| Tables | Records |
|---|---|
| `kb_collections`, `kb_access` | Stable owner identities, project and agent associations |
| `kb_sources`, `kb_source_versions`, `kb_documents` | Source settings, state, manifest hashes, revisions and current file facts |
| `kb_sync`, `kb_errors` | Run-linked passes, counters, sanitized per-item issues |
| `kb_memory`, `kb_memory_versions` | Current entries and history snapshots |
| `kb_chunks`, `kb_fts` | Document or memory chunks, stable numeric row mapping and FTS insert/delete triggers |
| `kb_profiles`, `kb_vectors` | Provider reference, model version, dimensions and per-chunk vectors |
| `kb_history` | Owner, scope, agent, task, execution, time, mode, chunk identifiers, scores and reasons |

Foreign-key cascades remove live derived rows on source or memory deletion. Source versions preserve manifest hashes. Keep your own file history. Retrieval records omit search text and retain opaque IDs. The integrity action checks FTS consistency with the chunk table. The SQLite store and index contain readable text. Use OS access controls and protected storage.

## Backup and extension boundaries

Before first launch with existing data, close all desktop and CLI processes and back up the entire directory shown under Settings → Storage, including the approval key and any WAL files. Protect backups as sensitive. Keep original source files separately. OS vault entries are outside the SQLite backup. Restore with PASCAL closed into a compatible version and the original OS identity. Recheck project roots, permissions and credentials. Run **Check index** and reprocess changed sources. Preserve a schema 5 backup to revert to the earlier application. Avoid manually lowering SQLite's schema version.

Deletion invalidates live retrieval. It cannot guarantee forensic erasure of older SQLite pages, WAL contents, backups, exported JSON, provider copies or existing approved task and execution history. Manage their retention separately.

`SourceReader` describes a bounded input adapter. New readers must also add trusted registration, explicit capability and target validation, metadata filtering and cancellation tests. Database/API readers, live GitHub synchronization, optional encrypted cross-machine sync, enterprise federation, multi-user hosting, third-party knowledge marketplaces, advanced graph or multimodal reasoning, autonomous memory consolidation and unrestricted crawling are future work. See the [verification report](PHASE-5-REPORT.md) for provider and platform evidence.
