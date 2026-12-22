# Network Laboratory architecture and operating boundaries

The [operator guide](NETWORK-LABORATORY.md) lists the twelve modules, their tool IDs, parameters, request limits and Windows setup. The [verification report](PHASE-7-REPORT.md) separates local measurements, protocol fixtures and untested environments.

## Integration

The Networking branch opens a standard workstation tab. Its launch buttons, tables, dialogs and tabs reuse the existing controls, stylesheet and palette. The tab holds the selected interface, subnet, host and execution machine. A selected network is local to the tab. Filters and node inspection do not make network requests. History and the worker roster are read when the workbench opens. Traffic sampling, capture, hostname lookups and active diagnostics require user action.

| Component | Responsibility |
|---|---|
| pascal/ui/laboratory.js | Navigation, shared context, field rendering, progress, controls, report viewing, route comparisons, node filtering and inspectable SVG topology |
| pascal/lab.py | Registers 13 measurements across 12 modules, plus history, report lookup and knowledge publication. Normalizes operation policy targets and constructs scoped evidence. |
| pascal/netobserve.py | psutil adapter counters and sockets, ipaddress calculations, read-only OS commands, Windows parsing, passive cache lookup and logical topology |
| pascal/netprobe.py | Bounded DNS resolution, verified TLS and HTTP, one-endpoint download and latency sampling |
| pascal/packets.py | Optional Windows Npcap adapter, header decoding, time-limited session controls and truncated PCAP encoding |
| pascal/toolkit.py | Shared HTTP parameter, header and query construction for the existing API tester and new inspector |
| pascal/engine.py, permissions.py, jobs.py | Registry dispatch, exact action approval, project policy, job monitoring, live counters and reviewed native export |
| pascal/desktop.py, cli.py | Authenticated desktop adapter, private capture controls and export, standalone CLI registration |
| pascal/knowledge.py, agents.py, agent_runtime.py | Snapshot policy, explicit agent grants, scoped evidence and separate model interpretation |

The desktop submits typed requests to the existing Jobs instance. CLI and agent adapters enter the same engine. Progress and cooperative cancellation follow the existing lifecycle. Live counters are ephemeral and keyed by run ID. The job owner and project are checked before returning a pending sample. Capture controls additionally check the owning desktop session and project. The worker profile cannot request these operations. There is no new scheduler or network listener.

## Policy

* Local arithmetic is a read. The other lab measurements require network access, including passive machine views. OS command and process capabilities apply where needed. Global-only views cover sockets, capture, Wi-Fi, discovery and topology. Project settings can require review of additional reads.
* HTTP requests, latency, downloads, discovery, topology and capture require an action-specific review. HTTP methods other than GET and HEAD additionally require modification permission. A review binds the private normalized arguments, target, policy revision, account, caller and project. HTTP previews omit paths, query data, bodies and headers. Changes require a new decision. No operation changes an adapter, network configuration, firewall, route or resolver.
* Only explicitly configured and granted agents can use lab.interfaces, lab.subnet, lab.dns and lab.tls. Agent network actions require supervised review. No existing agent gained a new automatic grant. Customize or duplicate an agent to select a laboratory tool. The orchestrator preserves assignment, parent run, agent and project. The evidence adapter omits transient payloads and the model instructions separate hypotheses from measurements. Any model interpretation remains in the existing agent result. A report has no automatically generated interpretation.
* The machine selector reads the existing Machine Manager view. Worker mode shows only known device metadata and available Phase 6 operations. It calls remote.run with the selected ID. No lab tool appears in the worker allowlist. Packaging excludes laboratory modules from both worker distributions. Cross-host and Linux execution remain unqualified.
* The project network permission, agent grant, machine grant and existing approval ledger remain the sources of authorization. A project role or detected executable alone conveys no authority. No hidden service, installed capture driver, automatic elevation, configuration write or active subnet probe is introduced.

## Capture and evidence

Windows capture uses an existing Npcap library at the Windows System32 location. It maps the selected adapter alias to a GUID, requests non-promiscuous Ethernet capture, installs a predefined IP or protocol filter and polls a nonblocking handle. See the Npcap references for [opening a capture device](https://npcap.com/guide/wpcap/pcap_open_live.html) and [nonblocking reads](https://npcap.com/guide/wpcap/pcap_setnonblock.html). A 96-byte snapshot can temporarily include bytes beyond the transport header. Only selected metadata and the fixed Ethernet and IP headers are retained. The optional endpoint filter operates during decoding. IPv6 extension chains, non-Ethernet links, VLAN framing, reassembly and complete packet reconstruction are outside the decoder. Time, count, single-process capture ownership and OS permissions bound the session. Pause closes the adapter. Losing the desktop poll lease stops the loop after about three seconds. The CLI relies on foreground execution and the same duration and count limits. No capture is resumed after restart.

The PCAP export receives a scoped report ID through a separate files.pcap action. Only retained capture rows are eligible. The application regenerates a truncated Ethernet PCAP and verifies the header length before writing the approved destination. It never accepts a client-supplied arbitrary binary blob.

## Storage, reports and knowledge

Schema 8 creates network_reports and the network_scope index in the existing immediate migration. The primary key is the original execution ID. Owner, project, measurement time and operation are lookup metadata. The report is sealed using PASCAL's existing authenticated encryption and a run- and scope-specific context. A missing key can make reports unavailable. Back up complete profiles. No old application table is rebuilt. Worker registration and credential formats are unchanged.

History stores at most 80 reports per owner and scope where history is enabled. Reports larger than 512 KiB retain metadata only. Report contents include measured values, run ID, time, caller, operator, scope, hostname and relevant target, permission and approval references. Tool errors retain the error category. Pre-dispatch denials remain visible through the standard execution and approval records. Availability or certificate failures can be valid diagnostic results even when the dispatch succeeded. No workflow or retry policy automatically repeats active tests.

HTTP bodies, path, query values and headers, raw DNS messages, TXT answer values and free-text socket filters stay out of the persisted report. Immediate results can include sensitive data. Reports can contain host, network and account identifiers. JSON export, knowledge publication and PCAP export have different exposure boundaries. A browser download is local to the browser. Native writes require existing file authorization. A reviewed lab.publish binds a report and collection revision, applies the existing sensitive-document filter and commits a single immutable source, version, document and FTS chunks. Raw packet header blobs are omitted from this copy. Existing collection grants and retrieval filters apply. Registry removal and history clearing do not erase independent knowledge copies. Removing the project clears its scoped diagnostic records.

## Interpretation limits

OS snapshots may change during acquisition. Process ownership can be inaccessible. Missing observations convey no claim of absence. Endpoint response time includes resolution and setup, socket timeouts cannot forcibly interrupt every resolver or OS library call, and cancellation cannot retract a request already sent. Bandwidth measurements are per-transfer. Wi-Fi and ping parsers depend on the OS language. Topology distinguishes default routes, cached mappings and observed connections, and deliberately leaves physical relationships unknown.
