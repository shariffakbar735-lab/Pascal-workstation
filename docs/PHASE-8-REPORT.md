# PASCAL Phase 8 · Security Laboratory implementation report

**18 December 2026 · Windows x64**

The editable source, Windows desktop, CLI and portable distributions are updated. The workstation has ten Security Laboratory areas and sixteen registered security operations. All core inspections run without an AI provider. No live user database was opened for testing. The release was verified against disposable profiles, including a real prior-release enrollment and diagnostic. The published files match the verified staging directory. The previous release remains in `dist/Phase-7`.

## Before first launch

1. In the previous installation, note the data location shown by **Settings → Storage** if available. The default is `%LOCALAPPDATA%\PASCAL`. Check for a custom `PASCAL_DATA_DIR` and any separate worker homes.
2. Finish or cancel active work. Close all PASCAL desktops, terminals running the CLI, listeners, schedulers and workers. Back up every complete profile directory, including hidden key files, SQLite and its sidecars, to a separate protected location. Keep the same OS account and any Windows Credential Manager entries. A copy of the old executable does not back up user data.
3. Use **dist/PASCAL/PASCAL Workstation.exe** in this project. For the portable download, extract the complete ZIP to a separate location, keep the sibling `_internal` folder, then run the desktop with Microsoft Edge WebView2 installed.
4. The first desktop, CLI or worker opening a profile migrates that profile to schema 9. Open **Cybersecurity → Security Laboratory**. Check the workspace and hostname. Open the registered project before inspecting its files. Switch to Global for Windows settings.
5. For recovery, close all instances, preserve the upgraded profile separately and restore the entire matching pre-upgrade backup with the previous release. Do not point Phase 7 at a schema 9 database.

## Delivered capability

| Module | Implemented behavior | Evidence and limits |
|---|---|---|
| Vulnerability Assessment | Checks declared software versions, user-supplied current releases, offline advisory ranges and a separately reviewed public OSV query. Links into local audit and Network assessment. | Published CVEs, severity, available score or vector, version evidence and upgrade guidance. Matching versions are potential exposure. No installed-software crawler or exploit confirmation. |
| Web Application Security | One reviewed HEAD request, HTTP header and cookie control checks, redirect classification, CORS, metadata presence and verified TLS leaf inspection. | No crawling, query strings, auth, redirect following or response bodies. Socket timeout and single-process concurrency cap. Tested against a local HTTP endpoint and controlled response fixtures. |
| Network Security Assessment | Correlates up to ten selected Phase 7 snapshots for interfaces, listeners, routes, cached neighbors, topology, DNS, Wi-Fi and TLS. Can compare compatible historical snapshots. | No new probes, remote port discovery or assertion of Internet reachability. Same-machine report provenance required. |
| File and Malware Analysis | Bounded batch hashing, file signatures, PE library names, ELF fields, selected printable identifiers, transparent extension and malformed-header checks, local indicator comparison. | Static analysis without execution, dynamic sandbox, Authenticode validation, YARA runtime or external sample upload. An indicator match needs independent review. |
| Authentication and JWT | Local compact JWT inspection and optional RS256 or Ed25519 verification against a supplied public key. Inspects expiry and time conflicts. Reviews declared password storage, MFA and session controls. | No raw token or claim values retained in reports. A valid signature does not decide application authorization. No credential tests. |
| Cryptography Workbench | SHA-256/512, HMAC-SHA256 generation and constant-time comparison, random values, Base64, public keys, X.509 and detached signatures. Reviews legacy algorithms. | Reuses standard library, existing toolkit and cryptography. Live output excluded from report export and knowledge. No private-key operations. |
| Digital Forensics | Read-only in-memory acquisition, SHA-256/512, per-file source and time metadata, manifest digest, selected text-log timeline and before/after comparison. | No EVTX or disk imaging. Host access times may change. No legal chain-of-custody guarantee. |
| Security Auditing | Reviewed, fixed Windows read-only queries for firewall profiles and inbound rules, services, startup, UAC, Defender, local accounts, password requirements and Program Files ACL indications. | Aggregate results only. ACL allow entries do not calculate effective access. The release test retrieved all ten categories. Missing categories are marked unavailable. |
| Dependency Security | Static detection of 11 Python, JavaScript, Rust, Maven, vcpkg and Conan files, declared and locked versions, available licenses, parent relationships, supplied release baselines, hashes and project repository association. | Bounded inventory. No build, resolver, install, automatic update or upload of private manifests. Complex requirements and indirect relationships may be missed. |
| Hardening and Remediation | Severity-prioritized actions, six auditable triage states, same-scope comparisons, verification hints and rollback guidance. | No configuration-changing laboratory commands. Changes happen separately under the owning system's permissions. No automatic closure or privileged agent actions. |

The [operator guide](SECURITY-LABORATORY.md) lists input formats, explicit limits and CLI usage. The [architecture guide](SECURITY-ARCHITECTURE.md) documents the contracts, permission matrix and storage model.

## Integration decisions

The Security Laboratory tab stays in the existing blue-grey-white workstation. The Command Center rendering code, CSS, icon library and two SVGs matched the Phase 7 build. Security operations use the shared tool registry, Desktop job service, standalone CLI, execution timeline, stop checks, progress events, scoped approvals and agent assignments. There is no new framework, execution queue, mandatory dependency or remote protocol.

A result separates structured evidence and rule findings from ephemeral token, key and cryptographic output. Model explanations remain separate task output. The status workflow records Open, Acknowledged, In progress, Resolved, Accepted risk or False positive. A reviewed status update checks the exact finding, revision and old and new state against the signed review, then commits the decision and standard run event transactionally. History is paged, searchable and filterable. Native JSON export uses existing reviewed file export. Browser export uses a user-triggered download.

Security templates expose five supervised tools. Existing definitions and grants are preserved. The operator must add and grant the relevant tools in the active scope. The orchestrator can propose a dependency assessment and accepts explicit reviewed evidence, network and comparison assignments. No agent can request a live web review, submit packages externally, access raw token tools, publish snapshots or change triage through these operations. Testing covered a tools-only assignment and the existing provider disclosure controls. No live cloud AI provider was needed or qualified for these additions.

File selection rejects out-of-scope roots, recognized secrets, PASCAL state, links, device paths and unsafe selections. The shared approval binds file identities, sizes and modification times. An in-memory read checks changes around acquisition. Security snapshots published into Knowledge Manager use existing indexing, source removal, permission checks and secret detection. The original workspace and machine remain required during retrieval, including when a Global collection is subsequently shared. Indexed snapshots and exports contain sensitive inventory in readable form. Give access only to appropriate readers.

## Database and data preservation

Schema 8 → 9 runs under the existing SQLite immediate migration transaction. It creates `security_assessments`, `security_findings`, `security_changes` and three scope or relation indexes. No existing table is rewritten. The original assessment is authenticated and encrypted using the existing local envelope, scoped to run, owner, project and hostname. Mutable triage state and decisions reference the assessment and standard approvals. Cascades clean up dependent records during reviewed history clearing or project removal. Independent knowledge snapshots remain until removed in Knowledge Manager.

A disposable Phase 7 CLI created an actual schema 8 profile and network report. An intentional index conflict rolled back every new table and left the schema version and all prior rows unchanged. After removing only the injected fault, two initializations preserved all 51 original tables. SQLite integrity and foreign keys passed. The extracted Phase 8 CLI returned the original report unchanged. A separate cross-release test enrolled a real loopback worker using Phase 7, reopened both profiles twice under Phase 8, compared all remote tables, confirmed the original certificate, reconnected under the existing grant and verified revocation.

## Advisory sources and freshness

* The offline snapshot was checked on 18 December 2026. It includes [GHSA-9wx4-h78v-vm56](https://github.com/advisories/GHSA-9wx4-h78v-vm56) for PyPI requests below 2.32.0, CVE-2024-35195, CVSS 3.1 score 5.6, and [GHSA-35jh-r3h4-6jhm](https://github.com/advisories/GHSA-35jh-r3h4-6jhm) for npm lodash and lodash-es below 4.17.21, CVE-2021-23337, score 7.2. These are issue-specific thresholds. This small subset has no scheduled updates.
* [OSV package query](https://google.github.io/osv.dev/post-v1-query/) is optional, manually reviewed and limited to one supplied public package and numeric release. The extracted Windows CLI queried PyPI requests 2.31.0 on 18 December 2026 at 16:16:07 UTC. It returned **six non-withdrawn advisory records**, with no partial-response flag. This was a public sample coordinate, not an assessment of the user's installed software. Upstream data can change. The retrieval timestamp is not a guarantee of source freshness.
* The offline and live results illustrate the coverage difference. Unrated entries remain informational. No CVSS score was calculated locally. Documentation includes primary references for JWT validation, password storage and HTTP controls.

## Verification results

The [full log](PHASE-8-TESTS.txt) includes each test name, both regression passes, the focused run, combined results, live checks and packaging output. Baseline and new test identifiers were compared with the final run as sets.

| Check | Actual result |
|---|---|
| Baseline before changes | 189/189 passed in 168.172 s |
| Intermediate repeat of existing suite | 189/189 passed in 228.556 s |
| Focused Phase 8 tests | 26/26 passed in 13.118 s |
| Final combined suite | **215/215 passed in 183.885 s**, zero skipped |
| Existing test breakdown | 28 agents, 5 execution contracts, 25 knowledge, 21 networking, 23 lifecycle, 29 approvals, 21 projects, 21 remote, 16 workstation |
| Unit and controlled fixture checks | Version ranges, CVSS provenance, OSV response filtering, HTTP policy, PE and ELF structure, signed tokens, MAC and detached signatures, expired certificate, account and firewall fixtures, manifest formats and evidence integrity passed |
| Integration checks | Real engine, SQLite, local HTTP HEAD, approval mutation and replay denial, agent grant enforcement, session cancellation and timeout, workspace boundaries, stale decisions, snapshot access and removal, rollback and idempotent upgrade passed |
| Browser | Chrome headless passed the existing desktop suite and Security Laboratory navigation, offline advisory, reviewed triage, search, filtering, transient digest and Windows audit. Additional home layout check found no horizontal document overflow at 1360×880 or 800×600. |
| Native Windows | Packaged WebView2 passed desktop and CLI digest parity, scope and file controls, live progress, approval and replay, embedded PowerShell, Security Laboratory, Network Laboratory and worker enrollment. |
| Windows vault and recovery | Credential Manager scope, retrieval, replay boundaries, revocation, cleanup and SQLite scans passed. Interrupted indexing exposed no partial files. Resume indexed 181 files with exclusions and PDF page citation. |
| Live external source | OSV returned six records for the sample coordinate. Header and redirect fixtures are separate from this live lookup. No external application security assessment was run. |
| Distribution | Workstation ZIP CRC, exact list and bytes for 181 files, 16 UI assets and 39 compiled Python modules in each executable passed. Windows worker verified 25 modules and 128 members. Linux source archive verified 31 files. |
| Cross-release and workers | Schema 8 → 9 controller and worker migration, original identity reconnect, two independent extracted workers on Windows loopback, concurrent reviewed digest operations and selective revocation passed. |
| Static checks | Ruff formatting for 68 Python files and E9, F, I checks passed. Node syntax check passed. |
| Final publication | All 312 files matched staging by SHA-256 and name. Seventeen files were added or changed compared with Phase 7. The prior 310-file release was preserved. |

Testing caught a path object conversion error, a Windows field name triggering the secret filter, a browser control named length shadowing a collection property and test harness issues with project review scope, duplicate navigation targets and first-launch timing. These were corrected before the final checks. The secret filter remains enabled. No original test was removed. Prior-schema fixtures remove the new tables in dependency order and migration assertions now expect version 9. The unsupported future-version test uses version 10.

## Changed-file inventory

| Purpose | Files |
|---|---|
| Registry, findings, permissions, Windows and network rules | `pascal/security.py`, `pascal/security_checks.py`, `pascal/security_crypto.py`, `pascal/security_dependencies.py`, `pascal/security_files.py` |
| Shared integration | `pascal/cli.py`, `pascal/desktop.py`, `pascal/permissions.py`, `pascal/store.py`, `pascal/projects.py`, `pascal/agents.py`, `pascal/orchestration.py` |
| Network and knowledge reuse | `pascal/lab.py`, `pascal/netprobe.py`, `pascal/knowledge.py`, `pascal/retrieval.py` |
| Workstation UI | `pascal/ui/security.js`, `pascal/ui/app.js`, `pascal/ui/index.html`, `pascal/ui/workspaces.js`, `pascal/ui/agents.js` |
| New tests | `tests/test_security.py`, `tests/security_smoke.py`, `tests/security_distribution_smoke.py` |
| Existing test adapters and release qualification | `tests/desktop_smoke.py`, `tests/windows_package_smoke.py`, `tests/lab_upgrade_smoke.py`, `tests/legacy_schema.py`, `tests/test_agents.py`, `tests/test_execution_contract.py`, `tests/test_knowledge.py`, `tests/test_laboratory.py`, `tests/test_projects.py`, `tests/test_remote.py` |
| Packaging | `PASCAL-Worker.spec`, `packaging/portable.py`, `packaging/workers.py` |
| Documentation | `README.md`, `docs/WORKER-SETUP.md`, `docs/SECURITY-LABORATORY.md`, `docs/SECURITY-ARCHITECTURE.md`, `docs/PHASE-8-REPORT.md`, `docs/PHASE-8-TESTS.txt` |
| Release outputs | `dist/Phase-8`, `dist/PASCAL`, `dist/PASCAL-Worker` and the three archives below. Build logs and a local screenshot are in `build`. |

## Release and reproduction

| Artifact in dist | Bytes | SHA-256 |
|---|---:|---|
| PASCAL/PASCAL Workstation.exe | 8,687,538 | `9F0249DFFFC70CDB7A34B808782430F8E94C4C204932CF435AF688488A214C26` |
| PASCAL/pascal.exe | 8,692,658 | `684FB0E8C9F368D8764F248130616370B3C6582C5D4E9918971E1BA8B3D10BFF` |
| PASCAL-Windows-x64.zip | 31,922,391 | `F922E24B1BA61B7F34E94E61D0FD3F89CFE7F79271F389FD25E30272ADAEEA9E` |
| PASCAL-Worker-Windows-x64.zip | 20,019,620 | `3C12A48803346C907C7D6B8427B1A0EDC98161109E62FA6EB58953A5ECA4E158` |
| PASCAL-Worker-Linux-source.tar.gz | 115,109 | `4D3E33B92DF58E55BAAC49C1068F5C0CED769591D4DA1E9FA2E5C2FECB712A94` |

Use the project's Windows build environment and a fresh staging path. This run used Python 3.11.9, cryptography 51.0.1 and PyInstaller 6.22.3. The existing browser and native tests need Playwright, Chrome and WebView2. Run commands from the source root, checking each result before continuing.

~~~powershell
python -m unittest discover -s tests -v
python tests/desktop_smoke.py --browser "C:\Program Files\Google\Chrome\Application\chrome.exe"
$env:PASCAL_DIST_DIR = Join-Path (Get-Location) "dist\verification"
python -m PyInstaller --distpath $env:PASCAL_DIST_DIR PASCAL-Worker.spec
python -m PyInstaller --distpath $env:PASCAL_DIST_DIR PASCAL.spec
python tests/windows_package_smoke.py
python tests/vault_smoke.py
python tests/knowledge_recovery_smoke.py
python packaging/portable.py
python tests/verify_distribution.py
python packaging/workers.py
python tests/worker_distribution_smoke.py
python tests/security_distribution_smoke.py --previous dist/Phase-7 --current $env:PASCAL_DIST_DIR
python tests/lab_upgrade_smoke.py --previous dist/Phase-7 --current $env:PASCAL_DIST_DIR --from-schema 8 --to-schema 9
~~~

The optional `--live` flag on security_distribution_smoke.py runs a local Windows inventory and sends the fixed public test coordinate to OSV. The standard invocation remains offline. Stage separately and verify the previous release before copying any application files. Executable and archive digests verify the recorded artifacts. They do not establish publisher signing.

## Supported platforms and residual risks

| Environment | Qualification |
|---|---|
| Windows x64 build computer | Native desktop, CLI, local review, credential vault, Windows inventory, browser and worker tested. Clean-machine installation remains unverified. |
| Windows loopback workers | Native executable and worker source run on Windows. Four reviewed Phase 6 operations retained. No Security Laboratory operation is remotely enabled. |
| Linux worker | Source packaging and extraction checked on Windows. Linux execution unverified. |
| Other hosts and platforms | No second physical machine, macOS workstation or Linux workstation qualification. Windows audit fields are unavailable outside Windows. |

PyInstaller warned about pycparser.lextab and pycparser.yacctab and unresolved OpenConsole dependencies ext-ms-win-uiacore-l1-1-0.dll and ext-ms-win-uiacore-l1-1-1.dll. The native desktop and embedded shell passed here. Validate on a clean target before wider deployment.

The most important remaining limitations are advisory breadth and freshness, small static parser coverage, hostname-based local machine association, lack of guaranteed forensic custody and the absence of live multi-computer qualification. The YARA Python library was unavailable. No YARA engine or dynamic sandbox was shipped. Cancellation may wait on an OS or DNS call. Selected paths and identifiers are sensitive. Keep knowledge collections, exports and profile backups private.

**Recommended next milestone** is broader defensive qualification with a maintained signed advisory feed, diverse manifest fixtures, a clean Windows deployment and independent Linux and second-machine checks. No subsequent product phase has been started.
