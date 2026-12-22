# PASCAL Phase 7 · Network Laboratory

18 December 2026

## Release status

**Implemented all twelve workbench modules. Windows desktop and CLI checks passed. Live packet acquisition remains unverified.** The build host has no Npcap driver. The unavailable-capability path was exercised. Controlled fixtures verified packet parsing, pause, resume, stop, truncation, export approval and replay denial. No live capture or driver installation was performed.

The Network Laboratory is under **Networking → Network Laboratory** in the existing workstation. See [setup and tool reference](NETWORK-LABORATORY.md), [architecture and boundaries](NETWORK-ARCHITECTURE.md) and [complete unittest output](PHASE-7-TESTS.txt).

## What shipped

* Interface and IP inspection cover IPv4, IPv6, masks, usable hosts, local mappings, OS counters and changes. The UI shows live run counters, sample history and measured byte rates.
* DNS, HTTP and TLS inspection include seven DNS types, comparison across configured resolvers, forward and reverse lookup, bounded HTTP methods and bodies, timed responses, JSON formatting and verified TLS peer details when available.
* TCP and UDP observations, route parsing, Wi-Fi, passive device discovery and interactive topology use OS data. A graph edge represents an observation. Physical paths remain unknown. No subnet sweep or automatic network test runs.
* The packet inspector uses an optional preinstalled Windows Npcap library. Capture is bounded to 20 seconds and 256 accepted packet headers. Native PCAP export retains truncated Ethernet and fixed IP headers. The latency and bandwidth views provide individually reviewed ping and bounded single-download measurements.
* The workspace shares machine, adapter, target and network selections. Search, filtering, cancellation, comparison, history, JSON export and optional knowledge publication use existing application controls. The original Command Center render function, CSS, icons and both workstation SVGs matched the verified Phase 6 release.

## Architecture and safety

The shared engine handles thirteen measurements across twelve modules plus history, report inspection and explicit publication. The two performance tests have distinct IDs. Standard jobs, run IDs, project scope, operator identity, activity logging, cancellation and action approval remain in effect. There is no second execution engine or agent-owned transport.

Every active operation requires exact review. Only four explicitly granted lab tools can be assigned to supervised agents. No privilege or remote capability is implicitly granted. An authorized knowledge collection can receive a separately reviewed immutable snapshot. The existing document filter and FTS index are reused. The worker selector displays the approved Phase 6 operations only. Both worker packages exclude the laboratory modules.

HTTP paths, queries, request and response headers and bodies, raw DNS messages, TXT answers and socket search inputs stay out of saved reports. Live views can contain sensitive evidence. Exports still contain identifiers such as hostnames, local accounts, addresses, device identifiers and process names. Review before sharing. No configuration changes, packet injection, background capture, privilege escalation or certificate verification override are available.

## Changed files

| Area | Files |
|---|---|
| New Python modules | pascal/lab.py, pascal/netobserve.py, pascal/netprobe.py, pascal/packets.py |
| Modified Python modules under pascal/ | agent_runtime.py, agents.py, cli.py, desktop.py, engine.py, jobs.py, knowledge.py, permissions.py, projects.py, store.py, toolkit.py |
| Desktop under pascal/ui/ | New laboratory.js. Updated app.js, agents.js, index.html and workspaces.js |
| New tests under tests/ | test_laboratory.py, laboratory_smoke.py, lab_upgrade_smoke.py |
| Existing tests and schema fixtures under tests/ | desktop_smoke.py, windows_package_smoke.py, legacy_schema.py, test_agents.py, test_execution_contract.py, test_knowledge.py, test_projects.py and test_remote.py |
| Packaging | PASCAL-Worker.spec, packaging/portable.py, packaging/workers.py |
| Documentation | README.md, docs/EXECUTION-ARCHITECTURE.md, docs/WORKER-SETUP.md, docs/NETWORK-LABORATORY.md, docs/NETWORK-ARCHITECTURE.md, docs/PHASE-7-TESTS.txt and docs/PHASE-7-REPORT.md |

## Data and migration

Schema 8 adds network_reports and the network_scope lookup index using the existing immediate SQLite transaction. It stores encrypted report snapshots tied to owner, project and the original run. The latest 80 reports per scope are kept when activity history is enabled. Oversize reports retain metadata only. Clearing activity or deleting the project removes its diagnostic reports. Published knowledge copies have separate retention.

* A database created by the Phase 6 packaged CLI was copied into a disposable location. A deliberate DDL conflict rolled back to schema 7 with no partial report table. Two upgrades and reopens preserved all 50 previous tables row for row. Foreign key and SQLite integrity checks passed.
* The packaged cross-release smoke test enrolled a genuine worker with Phase 6, configured separate grants, then upgraded both disposable profiles. All remote tables matched after two reopens. The Phase 7 worker authenticated to the upgraded listener with the original identity and certificate. The permitted operation remained available and revocation succeeded.
* The user's live profile was not used for migration testing. The prior release archives were verified byte for byte in dist/Phase-6 before publication.

## Test results

Before implementation all **168 existing tests passed in 198.841 seconds**. The final suite passed **189 of 189 in 190.958 seconds** with no skips, failures or errors.

| Suite | Passed |
|---|---:|
| Agents | 28 |
| Execution contract | 5 |
| Knowledge | 25 |
| Network Laboratory | 21 |
| Lifecycle | 23 |
| Permissions | 29 |
| Projects | 21 |
| Remote workers | 21 |
| Workstation | 16 |

The new tests exercise all twelve modules, invalid parameters and resource ceilings, authorization and replay, private report boundaries, agent supervision, machine restrictions, project isolation, knowledge indexing, cancellation and timeouts, error handling and schema rollback. Early focused checks caught a resolver exception without response metadata, a loopback HTTP fixture that did not consume its request body, an inconsistent mask field and different TLS context setup. The fixes were applied before the final suite.

| Additional verification | Evidence |
|---|---|
| Live Windows OS inspection | A local sample returned 6 adapters, 285 socket entries, 31 route entries and readable WLAN data. Two ICMP loopback samples returned. Counts change over time. |
| Live protocol checks | Disposable localhost HTTP server, measured bounded downloads, body truncation, all six methods, request timeouts, real TLS handshake using a temporary test authority and rejection of an untrusted issuer. No public bandwidth endpoint or external resolver was exercised. |
| Fixtures | DNS success and failure responses, wrong hostname, route and Wi-Fi output, interface transitions, discovery cache, graph links, timing and loss, packet reader and packet metadata. A separate export check used an injected packet and a test file picker. It verified distinct approvals, exported header bytes and replay refusal. |
| Chrome and native Windows WebView2 | Both passed laboratory navigation, IPv6, adapters, route inspection, reviewed loopback ping and scoped history. Existing project, agent, knowledge, worker and terminal checks passed. The packaged embedded PowerShell returned 2954. |
| Credential vault and recovery | Real disposable WinVault credentials passed access, scope, revocation and cleanup checks. A forced packaged knowledge-sync interruption exposed no partial files. Resume indexed 181 files, preserved Git exclusions and cited PDF page 2. |
| Static checks | Ruff E9, F and I and format checks passed on 60 Python files. Node checked all 8 top-level UI scripts. pip check reported no broken requirements. |

## Windows and worker packaging

Python 3.11.9 and PyInstaller 6.22.3 built the workstation and independent worker. WebView2 smoke tests used the staged application. The usual dist paths were updated from the verified staging folder. The final CLI calculated an IPv6 range and retrieved the same stored report from a second process.

* The published workstation archive passed CRC, file-list and byte checks on 179 files. All 15 UI assets matched source. The desktop and CLI each matched 34 compiled PASCAL modules.
* The Windows worker matched 25 compiled application modules and 128 ZIP members. The Linux-targeted source archive matched all 31 prepared files. The three published archives matched the tested staging archives byte for byte.
* The extracted CLI controller, standalone Windows worker and Python source worker passed independent enrollment, concurrent reviewed digests and selective revocation on Windows loopback. This does not qualify Linux, clean Windows installations or an actual second computer.
* Build warnings concerned missing pycparser.lextab and pycparser.yacctab and unresolved OpenConsole references to ext-ms-win-uiacore-l1-1-0.dll and ext-ms-win-uiacore-l1-1-1.dll. The tested native terminal and packaged application worked on this host.

| File | Bytes | SHA-256 |
|---|---:|---|
| [Workstation](<../dist/PASCAL/PASCAL Workstation.exe>) | 8,624,111 | 8C85F9980EE116918F3DE9CB0535034E93678F0EBFC3283ABB762B772150DAB0 |
| [CLI](../dist/PASCAL/pascal.exe) | 8,629,231 | E7A1B2C7C36CA015FF2DF66B6DF38B2131F27F766594C877B67138101850C21A |
| [Portable workstation](../dist/PASCAL-Windows-x64.zip) | 31,784,435 | E3A8007C980DA2F3DD879E30AE20D40D4B9EF2774DE539425FCAE5D6B2933F9D |
| [Windows worker](../dist/PASCAL-Worker/pascal-worker.exe) | 8,071,380 | EDF6DB013CE0367DD88C11107E28561F8148C5A79CA5DF1B10F5FB7D39E6CEB6 |
| [Worker ZIP](../dist/PASCAL-Worker-Windows-x64.zip) | 20,018,204 | FE01EB956FCDEA2E9E3A437AAC9B0AB4BB90F807CDDA4773319AB162976CC2B3 |
| [Worker source](../dist/PASCAL-Worker-Linux-source.tar.gz) | 114,411 | A46D6C169AF280FE36924DB6A8802C7D3711571F16928A188A90BE3772C096D0 |

## Launch and remaining qualification

1. Close older PASCAL processes and back up the complete data folder from Settings → Storage. The default controller location is %LOCALAPPDATA%\PASCAL. Keep any separate worker profile backup private. Never use the Phase 6 executable against an upgraded profile.
2. Launch the executable in dist/PASCAL, or extract the entire portable ZIP first. Keep _internal alongside both executables. The Windows desktop requires WebView2. First use upgrades the workspace to schema 8.
3. Open Networking → Network Laboratory → Interface Monitor. Run the diagnostic and select the desired adapter. Approve active tests only for an authorized target. No provider, worker or packet driver is required for the rest of the workbench.

Remaining qualification covers actual Windows Npcap devices, live PCAP interoperability, OS locale differences, other operating systems and separate-host worker deployments. Cached neighbors can be stale, OS permissions can obscure socket owners, and header-only capture intentionally omits payloads. A blocking system call can delay cancellation. A transmitted HTTP mutation can outlive cancellation and needs outcome review. The network topology shows logical observations only. No external security assessment or production readiness is claimed.
