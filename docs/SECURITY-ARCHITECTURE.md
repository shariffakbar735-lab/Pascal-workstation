# Security Laboratory architecture and trust boundaries

## Execution path

The existing Cybersecurity tree opens one workstation tab. The tab uses the registered tool descriptions and field controls, submits through Desktop and polls the existing Jobs service. The CLI and supervised tasks use the same engine. The engine validates fields, obtains the caller from the adapter, resolves project and agent permissions, checks policy, consumes the exact approval if required and enters the handler. There is no security-specific scheduler, shell, policy store or broker.

A successful inspection returns an assessment and a separate transient object. Reads, comparisons and decisions return structured results. Failure, cancellation and timeout use the existing execution record. An incomplete inspection does not create a successful report. A committed snapshot or sent request can survive a late cancellation. Recheck the timeline and target before repeating an operation. These tools have no automatic retry entry.

## Operations and authority

| Tool IDs under security.* | Request and approval | Scope |
|---|---|---|
| assess, auth | Local inspection of declared inputs | Current workspace, no installation or discovery |
| jwt, crypto | Direct GUI or standalone CLI only | Local computation, no model or delegation |
| files, forensics, dependencies | Reviewed file read plus directory read for a directory | Selected local files and metadata fingerprint |
| network | Reviewed selection of existing reports | Same account, workspace and local hostname |
| web, osv | Single-use network review, Global and project network policy | One approved URL or a fixed OSV service and public coordinate |
| audit | Reviewed process read and application execution | Global, local Windows only, fixed PowerShell script with no input interpolation |
| history, report, compare | Local reads, agent reads separately reviewed | Stored report IDs scoped by owner, workspace and machine |
| status, publish | Reviewed record update or immutable knowledge copy | Current revision and destination, no target changes |

There is no laboratory tool for privileged configuration changes, package installation, credential attempts, scanner execution or arbitrary commands. The separate existing tools keep their own approvals. Do not put credentials in public identifiers, labels, URLs, directory names or manifest coordinates. Approval metadata can contain paths, machine names, selected IDs, package names and versions. The URL target retains an origin and page digest, and the encrypted preview includes the exact URL for review. A digest does not hide a guessable value.

Local file selection checks paths, project roots, protected names, links, device type and limits before returning a review. The binding includes a digest over paths, file identities, sizes and modification times. Identity is checked at acquisition and after reading. Content is processed in memory. This reduces accidental substitutions. It cannot defeat privileged local manipulation, a filesystem that lies about metadata or every concurrent replacement. Prefer offline copies on a trusted local volume. Manifests and logs are data, never instructions. The Windows audit uses a fixed absolute native executable, OS module directory, no profile, no elevation, no credentials and a bounded read-only script. Counts do not establish effective ACLs, firewall reachability or service necessity.

## Findings, evidence and transaction model

Schema 9 adds three tables and three indexes in the existing SQLite initialization transaction. There is no data rewrite, schema downgrade or automatic deletion of old assessments.

| Table | Key and linkage | Content |
|---|---|---|
| security_assessments | run, equal to the execution ID | Owner, project, machine, timestamp, registered operation and authenticated encrypted report |
| security_findings | unique finding ID, cascading assessment reference | Mutable status and integer revision |
| security_changes | decision execution ID, cascading finding reference | Timestamp, local actor, approval ID, previous status and new status |

The scope index covers owner, project, hostname and timestamp. Secondary indexes cover assessment membership and chronological finding decisions. The payload uses the existing AES-GCM envelope with authenticated context for the assessment ID, user, workspace and hostname. The mutable decision tables rely on the local database access boundary. They are review history, not an immutable forensic ledger. The standard signed approval record and execution event provide additional correlation.

An assessment contains acquisition and completion times, caller, operator, optional agent and task IDs, approval, operation, tool and ruleset versions, target, evidence and findings. Each finding records its assessment, unique ID, category, title, description, classification, severity, confidence, affected component, machine, project, evidence, reference, advisory identifiers, method, rule, versions, timestamp and recommendation. The raw files, live tokens, key material, supplied claims, HMAC values, random outputs, log text, cookies and page bodies are excluded. The service keeps selected derived evidence, which may include filenames, hashes, local addresses, executable imports and dependency names. The source payload is immutable. Reads overlay the current state and decision trail.

A write transaction checks scope and the execution stop state. Status requests also verify the consumed signed target, expected old state, status revision and requested decision. The decision, revision increment and normal run event commit together. Publication similarly verifies the current assessment decision count and collection revision. The optional history preference controls new snapshots. Clearing history requires the existing direct operator review. Project removal cascades through this project's assessment rows. Independent published snapshots use Knowledge Manager retention and deletion.

Severity order is Critical, High, Medium, Low and Informational. Confidence is separate. Direct checks describe observations. Affected versions, broad policies and possible exposure require contextual verification. The current rules do not establish exploitability or mark any CVE confirmed through active testing. Unknown advisory severity stays informational. A coverage observation means no applicable rule matched the inspected evidence. Missing fields, parse failures, truncation and access restrictions must be reviewed. A comparison reports rule changes, other differences and priorities, without certifying remediation or changing status. Source snapshots are limited to 128 findings and 1 MiB serialized. A larger report is refused.

## Integration and disclosure

* Existing agent definitions and grants stay intact. New Security templates list assess, dependencies, network, report and compare. Each requires an explicit active grant, a trusted matching assignment and separate action review. Global and project grants remain distinct. Limited tests, arbitrary workflows, scripts, plugins, schedules and direct AI tool calls cannot run these operations. Other configured roles may use the same narrow reviewed set. Network agents can supply approved diagnostics, research agents can retrieve authorized documents and coding or testing agents can review existing evidence. There is no agent status, publication, live URL or privileged action grant.
* The orchestrator can propose project dependency inspection. It does not manufacture authority. Tools-only results remain useful offline. The existing supervised model step has a separate disclosure review. Model conclusions are task output and never overwrite measurements, change statuses or authorize actions.
* Knowledge publication calls the existing immutable diagnostic indexer, document secret filter and full-text index. A machine namespace and matching project predicate limit retrieval even when a Global collection is shared later. Source inspection and management check the same machine namespace. Authorized readers of a published snapshot see its indexed text. The knowledge index and exported JSON do not retain the report's encrypted envelope. Protect backups, exports, the local key file and the OS account.
* Association uses the existing local OS identity and computer hostname. Hostname changes can make records inaccessible. It is not hardware attestation and does not establish trust in a copied profile. Phase 6 keeps exactly four remote operations. Neither worker package includes the laboratory implementations. No command tunnels or remote security jobs were added.
* Phase 7 provides selected encrypted diagnostics, certificate metadata and transport handling. The web tool uses the same verified TLS connection and a HEAD-specific header observer. No unverified fallback or redirects. The single-process semaphore is a concurrency cap, not a global multi-process rate limit. Local operators must have authority for the exact endpoint. Network correlation issues no new traffic.

See the [operator guide](SECURITY-LABORATORY.md) for coverage and sources and the [verification report](PHASE-8-REPORT.md) for supported platforms, build commands and unresolved limits.
