# PASCAL Phase 6 implementation and verification report

16 December 2026 · Authenticated Remote Worker Infrastructure

## 1. Status

**Implemented and verified on Windows loopback. Cross-host qualification remains open.** The existing workstation and CLI enrolled independent workers, enforced separate permissions, reviewed actions, executed actual registered tools, observed progress and recovered or flagged uncertain work. Two simultaneous workers completed distinct operations in separate profiles. No authorized second computer or Linux host was available. The cross-machine definition of done remains unverified. This release makes no production-readiness or clean-install claim.

| Classification | Evidence |
|---|---|
| Implemented | Optional controller, independent headless worker, machine registry, trust, per-scope grants, four read-only operations, receipts, monitoring, cancellation and reconciliation |
| Loopback tested | Windows source processes, Chrome, packaged WebView2 and CLI, standalone Windows worker and Python worker from the source archive, including concurrent dispatch |
| Partially implemented | Windows foreground deployment, optional Linux user service template, PATH inventory, manually mapped project roots and selected single-step workflows. No native Windows service installer or general distributed workflow runner. |
| Deterministic fixtures | Artificial expiry and last-contact timestamps, malformed envelopes, incompatible capability reports, injected migration failure and offline provider fixtures. Real TLS and real worker processes also ran. |
| Not verified | Actual LAN routing, separate computers, Linux runtime and service manager, clean machines, production network conditions and independent security assessment |

## 2. Architecture implemented

The [original plan](PHASE-6-PLAN.md) followed inspection of the shared registry, engine, jobs, approvals, lifecycle, project and agent boundaries, knowledge, memory, provider credentials, SQLite migrations and desktop and CLI adapters. The desktop remains Python, pywebview, WebView2 and HTML/CSS/JavaScript. No new runtime dependency, broker or separate job service was added.

Machines and the CLI invoke one operator service. The existing engine runs remote.run on the controller, consumes a single-use approval and attaches delivery evidence to that run. The worker polls for work and invokes the existing engine locally with a checked Worker claim. Its local run ID links back to the controller execution. See the [architecture, protocol and CLI reference](REMOTE-ARCHITECTURE.md).

## 3. Changed files

All paths are relative to the editable project root.

| Area | Added | Modified |
|---|---|---|
| Core | pascal/remote_schema.py, trust.py, transport.py, machines.py, remote.py, worker.py in pascal/ | pascal/store.py, permissions.py, projects.py, lifecycle.py, agents.py, agent_runtime.py, orchestration.py, desktop.py, cli.py in pascal/ |
| Desktop | pascal/ui/machines.js | pascal/ui/index.html, app.js, workspaces.js, projects.js, agents.js in pascal/ui/ |
| Tests | tests/test_remote.py, machine_smoke.py, worker_distribution_smoke.py in tests/ | tests/legacy_schema.py, test_execution_contract.py, test_agents.py, test_knowledge.py, test_projects.py, desktop_smoke.py, windows_package_smoke.py, knowledge_recovery_smoke.py, verify_distribution.py in tests/ |
| Distribution | PASCAL-Worker.spec, packaging/worker_entry.py, packaging/pascal-worker.service, packaging/workers.py | packaging/portable.py |
| Documentation | docs/PHASE-6-PLAN.md, docs/REMOTE-ARCHITECTURE.md, docs/WORKER-SETUP.md, docs/PHASE-6-TESTS.txt, docs/PHASE-6-REPORT.md | README.md, docs/EXECUTION-ARCHITECTURE.md |

The existing engine.py, jobs.py, desktop spec, runtime requirements, stylesheet, icons and workstation graphics remain unchanged. Older migration fixtures reconstruct the intended historical database before testing the same preservation and rollback guarantees. Package test scripts accept a staging directory and retain their default dist location.

## 4. Machine identity and enrollment

The controller creates a five-minute invitation and stores the token digest. A worker generates a new key, proves possession with a signed request and reserves its installation identity. An operator must independently compare the worker's full public-key fingerprint before issuing a certificate. Expiration, rejection, withdrawal, duplicate installation and duplicate public key checks guard enrollment. Finishing an approved ticket binds the key and issued certificate to the machine UUID. Grants start empty.

## 5. Authentication and trust

The invitation supplies the pinned controller authority and expected host. The worker verifies both. Only enrollment and ticket lookup can occur without a client certificate. Every poll requires a verified client certificate matching a live, unexpired, non-revoked registration and an increasing sequence. Task signatures bind the complete envelope to the controller leaf. Explicit rotation preserves the machine ID, retires the old fingerprint and clears grants. Revocation blocks future delivery but cannot undo an issued operation.

## 6. Transport and credential storage

Worker-initiated TLS 1.3 connections carry bounded JSON frames. Server queuing, frame limits, timeouts and schema checks bound handling. Encrypted P-256 private keys are outside SQLite. Windows uses user-bound DPAPI for passphrases. POSIX relies on private account-owned directories and files for both encrypted key and adjacent passphrase. Controller and worker profiles require separate protected storage. Payloads and evidence use existing authenticated encryption. No controller private key, provider token or approval signing secret is distributed.

## 7. Worker OS qualification

The Windows x64 executable ran on the build host. The Linux-targeted Python source archive was extracted and its worker ran with the Windows interpreter. No Linux kernel, systemd, Linux permissions or Linux dependency installation was tested. No macOS or clean Windows qualification was performed.

## 8. Deployment

Follow [Worker setup and operations](WORKER-SETUP.md). The controller starts only on request. Use a reachable DNS name or IPv4 address, an authorized TCP route and synchronized clocks. Extract the full Windows worker folder or install the Python source package in a private Linux environment. Only the desktop needs WebView2. Use foreground run and Ctrl+C, or opt into the supplied Linux user service after testing. No background service, elevation, firewall change or startup task was installed. The guide covers upgrades, rotation, stop, removal and recovery.

## 9. Capabilities

The worker advertises its OS, version, architecture, resources, mapped project IDs, configured grants and registered handler versions. A fixed PATH inventory reports detected development programs without running them. Presence is distinct from configuration and permission. The controller validates the report and computes eligibility for the selected scope. External tool versions and functional readiness are not independently verified.

## 10. Machine Manager

**Machines → Machine Manager** includes listener controls, pending requests, fingerprint review, invitations, rejection, rotation, role, rename, grouping, group ceilings, access, configuration, refresh, disable, reconnect, disconnect, revocation and removal. **Remote Worker Monitor** shows sampled resources, last contact, pending and active operations, progress, results, uncertainty and cancellation. Registration persists while disconnected. Global mode owns trust management. Project mode limits visibility to authorized associations.

## 11. Execution integration

| Operation | Limit and output |
|---|---|
| system.info | OS, architecture, hardware thread count and version |
| machine.sample | Average CPU over 1–30 seconds with item progress |
| hash.text | SHA-256 of a non-sensitive label up to 120 permitted characters |
| files.hash | SHA-256 of a mapped project file up to 1 GiB with byte progress |

Every action requires review. Approval binds target, normalized arguments, principal, project, certificate, operation version and policy. Consumption ties it to one run. Matching single-step literal system.info and hash.text workflows can be referenced in a direct review. Local execution continues to use the existing paths without a listener.

## 12. Worker-side authorization

A second grant list represents worker consent within the common permission service. The adapter checks the signed audience, deadline, local identity, tool and argument shape, scope, mapping and unique receipt. It rechecks grants against the prepared local run. A trusted certificate cannot issue management commands. The worker accepts no scripts, shell requests or arbitrary executable payloads.

## 13. Project execution

Each worker maps an existing local directory to a controller project ID. Registration elsewhere grants no access. Local project resolution checks the pinned root, links, junctions, hard links and path containment. The file operation rejects traversal, hidden or sensitive names and incompatible resources. Project reads return a digest. The operator is responsible for matching the intended source revisions. No automatic file copying or synchronization occurs.

## 14. Agents and orchestration

A supervised assignment needs grants for remote.run and the underlying operation, current agent identity and version, both machine grants and exact review. The planner can select an eligible worker using operating system, architecture, group, memory, project and operation constraints. It pins the selection before approval. Task, agent, project and parent run IDs remain correlated. Failure requires explicit assessment. Agents have no worker transport API.

## 15. Cancellation and recovery

The controller distinguishes dispatching, issued, accepted, queued, running, cancelled, rejected, failed, completed and unknown delivery states. The worker stores receipts and terminal evidence before acknowledgment. A request to stop is cooperative. An issued operation with no reliable receipt can enter recovery_required. Reconnection can settle the original run from matching evidence. A lost worker execution may require human reconciliation. There is no automatic retry, silent failover or exactly-once guarantee.

## 16. Health

The heartbeat interval is configurable from 1 to 60 seconds. Active polling is more frequent. CPU, memory, storage, queued work and active counts are periodic peer reports. The controller marks samples unavailable after the greater of eight seconds and three intervals. It distinguishes configuration and connection state. Authentication is a transient worker state. Reports from a compromised peer may be inaccurate.

## 17. CLI and developer interface

The [CLI reference](REMOTE-ARCHITECTURE.md#standalone-cli) describes machines serve, invite, pending, approve, reject, withdraw, configure, group, grant, list, status, capabilities, logs, refresh, connection controls, revoke, remove, runs, run and cancel. Pending review exits with code 3. Use desktop Permissions or interactive approvals review before resubmitting identical arguments and the approval ID. Worker commands include status, enroll, finish, allow, map, unmap, run and forget. The machine management surface stays restricted to the operator.

## 18. Migration

Schema 6 upgrades to 7 in the existing immediate transaction. Ten new tables cover controller configuration, machines, groups, invitations, grants, revoked certificates, audit, dispatch, worker configuration and receipts. No previous application table is replaced. See the [schema inventory](REMOTE-ARCHITECTURE.md#database-and-audit).

A disposable database created by the previous packaged Phase 5 CLI provided the upgrade fixture. An injected table-name collision forced failure during DDL. The version remained 6, earlier rows matched and no partial controller table remained. After removing the isolated fault, two initializations succeeded. The same check passed with the final packaged CLI upgrading and reopening a fresh copy. **All 40 previous tables matched row for row**, the foreign-key check returned no violations and integrity_check returned ok. The user's working database was not used as a migration fixture. Back up the entire storage folder before opening a live profile.

## 19. Phase 6 security and failure tests

All 21 tests in tests/test_remote.py passed. The [unittest transcript](PHASE-6-TESTS.txt) includes each method and result.

| Tests | Result | Observations |
|---|---|---|
| Invitations and duplicate registration | 2/2 | Single use, bad token, repeated installation, fingerprint mismatch, rejection, withdrawal and expiry |
| TLS, identity and replay | 2/2 | Missing certificate, wrong authority, wrong hostname, mismatched key, sequence replay, peer impersonation, rotation, prior-key denial, revocation and removal |
| Capabilities and group policy | 2/2 | Expired registration, absent or mismatched tools, invalid claims, incompatible runtime, group ceilings, refresh, stale samples and disable/reconnect |
| Authorization, envelope and secrecy | 5/5 | Management refused to worker, blocked indirect callers and arbitrary tools, unsafe paths, tampering, deadline, duplicate request or approval, local denial, token and private-key table scan, encrypted key files, changed machine/resource/revision |
| Transport and migration faults | 2/2 | Socket read timeout, oversized frame, injected DDL error, rollback, repeated upgrade and row preservation |
| Live worker execution | 3/3 | Saved workflow, one-use review, CLI evidence, mapped file, missing file, project denial, changed root, progress and confirmed cancellation |
| Process and connection loss | 3/3 | Terminated CLI, lost worker, disconnected listener, restart, retained evidence, unresolved outcome and reconciliation without duplicate delivery |
| Agent integration | 2/2 | Incompatible preference, pinned assignment, explicit review, principal separation, parent correlation and no silent reroute after disconnect |

Expiry and stale-heartbeat cases changed stored timestamps. These checks do not demonstrate a real certificate aging through expiry. Malformed envelopes and capability mismatches were deterministic fixtures. The timeout fixture used a local socket pair. Tests also used real TLS handshakes, independent processes, filesystem reads and forced process termination. No external network fault injection or penetration assessment was performed.

## 20. Regression and desktop results

The pre-change suite passed 147 tests in 106.886 seconds. The complete final unittest run passed **168 of 168 in 267.524 seconds**, with no failures, errors or skips. A previous interrupted run was excluded from these results.

| Suite | Passed |
|---|---:|
| Agents | 28 |
| Execution contract | 5 |
| Knowledge | 25 |
| Lifecycle | 23 |
| Permissions | 29 |
| Projects | 21 |
| Remote | 21 |
| Workstation | 16 |

Additional checks passed separately from the 168 tests.

* **Chrome desktop** covered launch, setup, tools, terminal parity, workflows, palette, approvals, audit, progress, cancellation, limits, project discovery and import, settings, scoped reads, agents, knowledge, machines, every navigation page and compact layout.
* **Native Windows WebView2** verified packaged CLI and GUI digest parity, copy approval and replay denial, byte progress, project isolation, agents, knowledge, credential vault, independent worker enrollment and review, digest, monitoring, revocation, listener shutdown and embedded PowerShell output of 2954.
* **WinVault** exercised disposable real credentials, retrieval across processes, two references, incorrect purpose, origin and project, revocation, missing entry, plaintext scan and cleanup.
* **Knowledge recovery** interrupted a packaged sync. Restart paused the source with zero partial files visible. Manual resume indexed 181 files, excluded a Git-ignored file and cited PDF page 2.
* **Extracted package smoke** launched a packaged CLI controller and two workers with independent certificates. Separate approval records produced two correct digests, distinct controller and worker IDs and linked evidence. Revoking the first left the second eligible.
* **Static and dependency checks** passed Ruff E9, F and I checks and format checks on 53 Python files, Node syntax checks on seven UI scripts and pip check.
* **UI preservation** verified all 175 previous portable files against the previous ZIP before publication. The Command Center render function, stylesheet, icons and both SVGs matched the previous release. This was a source comparison and functional smoke test, not a pixel-by-pixel visual comparison.

## 21. Multi-machine verification

All worker traffic in these tests used 127.0.0.1 on one Windows host. **No real two-computer test was run.** No authorized second endpoint, Linux machine or installed WSL environment was available. A second process is insufficient evidence of LAN connectivity. On an authorized isolated network, repeat the [setup guide](WORKER-SETUP.md) with distinct hosts. Verify a worker-only project digest, concurrent sampling, both scopes, interruption during execution, profile restart, reconciliation and revocation. Repeat for Linux foreground mode and the optional service before claiming support.

## 22. Packaging and integrity

Built with Python 3.11.9 and PyInstaller 6.22.3. The previous desktop was open during staging, so the new release was verified under dist/Phase-6 first. After that session closed, the [previous Phase 5 ZIP](../dist/Phase-5/PASCAL-Windows-x64.zip) was preserved and the verified files were copied to the usual dist location. The versioned staging copy remains. The final desktop, native and extracted package checks passed again from the published paths.

* Desktop ZIP passed CRC, list and byte comparisons for 177 files. All 14 UI assets matched source. Each desktop and CLI executable matched all 30 compiled application modules.
* Windows worker ZIP passed CRC, list and byte comparisons for 128 files. Its 25 bundled application modules matched source. The embedded archive excludes the desktop and webview.
* Linux source tarball matched all 31 prepared files and contains the optional user service unit. It requires Python and dependency installation. It is not a compiled Linux binary.
* PyInstaller reported missing optional pycparser.lextab and pycparser.yacctab imports and two unresolved OpenConsole dependencies, ext-ms-win-uiacore-l1-1-0.dll and ext-ms-win-uiacore-l1-1-1.dll. The tested Windows terminal and worker paths succeeded on the build host. Clean-machine behavior remains unknown.

| Artifact | Bytes | SHA-256 |
|---|---:|---|
| [Workstation](<../dist/PASCAL/PASCAL Workstation.exe>) | 8,578,861 | 2CE6CE2E7B136EC68044F0E618A013F319C1525453C9DE38478BC5F44A258AB8 |
| [Controller CLI](../dist/PASCAL/pascal.exe) | 8,583,981 | 38AB890E7921C5B5563B5435001B0F356DA09D8A75A23DCECD6F27CD7AD7FC3C |
| [Portable workstation ZIP](../dist/PASCAL-Windows-x64.zip) | 31,680,841 | 3FEF6423934D5C54C1E5D00D2298920D147F772C56478D9ECBC624EBF2A75532 |
| [Windows worker](../dist/PASCAL-Worker/pascal-worker.exe) | 8,070,483 | 098F988D6E0612ACDD49BD544E06673F8A88AAAD5A7FD572A3A6848DB4FAF53E |
| [Windows worker ZIP](../dist/PASCAL-Worker-Windows-x64.zip) | 20,018,273 | 75858647E04D30631093E24FBF8EEC1A1AAD8D293F8A6D6F959F6ACB97085F7A |
| [Linux source](../dist/PASCAL-Worker-Linux-source.tar.gz) | 113,957 | E17B4A543CBBDF3C0AED02B3737E873D0F7AF589D234C36BF69F41BEC17182F4 |

## 23. Known risks and limitations

* The initial invitation channel and independent fingerprint comparison matter. Compromised controller or worker accounts can undermine local evidence. A worker can misreport its own results. Controller approval is attested by its signing key. Audits have no independent external integrity ledger.
* Use private routed connectivity and trusted hosts. There is no public relay, automatic firewall configuration or internet exposure qualification. Clocks, DNS, host access controls and version matching affect connectivity.
* A single worker runs one task at a time. Samples can become stale. Active operations can outlive revocation or connection loss. Missing credentials or lost receipts can prevent automatic settlement. Rotation and key retirement require operator action.
* Worker project mapping is manual. Files may change between validation and use. Only the four reviewed operations are eligible. No general build or testing tool, arbitrary workflow, desktop session or remote command is exposed.
* Account permissions protect the POSIX passphrase file. Protect both the key and passphrase at rest. Removal retains history and key files. Storage retention, unattended CA replacement, code signing and clean-machine installation remain operational concerns.

## 24. Deferred capabilities

Multi-controller federation, public relays, automatic NAT traversal, multi-region and cloud management, Kubernetes orchestration, enterprise identity, organizational tenancy, advanced scheduling, automatic distributed file synchronization and distributed knowledge indexing remain outside this release. Unrestricted remote shell, desktop control and autonomous elevation are excluded.

## 25. Recommendation

Close the cross-host and Linux qualification gaps before operational deployment. The next major roadmap milestone is **Phase 7, durable workflow execution**. Reuse the existing approval and recovery contracts for explicit checkpoints, recovery and safe retries. Preserve compatibility with current workflows and keep uncertain remote outcomes under review. No Phase 7 work was started.
