# PASCAL defensive evidence review

## Release scope

**Partial implementation of the Phase 14 request.** This separate Windows edition provides local record review, human decisions and redacted reports in the existing Security Laboratory. The requested autonomous vulnerability assessment platform and its sandbox are absent. The Phase 13 desktop and default portable distribution remain in place. Phase 15 was not started.

### Integration boundary

The [public Apex description](https://github.com/pensarai/apex) identifies it as an autonomous penetration testing project. Review stopped at that product boundary. No operational repository audit, adapter, download, installation, daemon, command runner, API integration or tested commit is included. No Apex version is pinned or supported.

There is no mechanism in this change to run target software, clone or import a target repository, launch a testing container, scan a network, probe application endpoints, generate exploits, use testing identities, provision credentials or delegate offensive operations. The Docker executable was unavailable on this test machine. The review settings display the existing dependency detector's CLI status. This says nothing about daemon availability, isolation or ability to run workloads. There is no host execution fallback. **Zero sandbox or isolation tests were run.** Network egress, filesystem confinement, runtime limits, termination and container cleanup are unverified. No sandbox security guarantees are made.

### Source assessment

The implementation review covered the Phase 13 service tree, shared desktop UI, test harnesses, CLI and packaging entry points. It traced relevant paths through the security and network laboratories, desktop RPC, shared dispatcher and lifecycle, authorization, project resolver, desktop export, knowledge publication, provider and agent boundaries and worker packaging. Existing project, development, network, extension, infrastructure, remote and Studio interfaces are available through the same desktop. Their execution capabilities were not expanded. No full line-by-line audit of every subsystem or third-party component was conducted.

The Security Laboratory already binds encrypted assessments to the OS operator, selected project and hostname. A report references its originating run. Findings and operator decisions already have revision and approval records. This made it possible to add review and export without another database, broker, permission system, model provider or execution engine.

## User workflow

* Choose an existing PASCAL project or Global scope. Open **Cybersecurity → Security Overview** or use **Ctrl+K**. Both Classic and Modern share the page and the existing Simple and Advanced settings. The legacy **Security Laboratory** route remains available.
* The overview shows the saved assessment total in scope and separately marked current-page counts. Counts are observations, not unique vulnerabilities. The history window covers 20 assessments per page. Consult existing Execution History for live or unsuccessful operations. A failed operation without a saved report is not presented as a completed assessment.
* **Findings** filters by text, severity, verification and remediation state. Select an observation to see the local evidence, original recommendation, provenance and decision history. **Review evidence** records a human judgment. A model cannot confirm it. Newly read records without a verification decision default to Needs Manual Review. Potential, Probable, Confirmed and False Positive are available choices.
* **Record status** keeps the existing statuses and adds Fixed, Reassessment required and Verified. These are operator assertions. A false-positive classification must be reconsidered before marking that observation fixed. The pre-existing chronological comparison checks two comparable records. No patch, branch, repository write, automated retest or GitHub push occurs.
* **Security Reports** opens saved records. Select All or one severity, then request PDF or JSON. Both formats preserve the assessment and finding IDs, include UTC timestamps and explain limitations. Consult [the review guide](SECURITY-REVIEW.md) for controls and recovery.

### Data contract and approvals

The existing authenticated desktop and CLI dispatchers enforce scope before reading a saved record. `security.verify` and `security.brief` require action-specific approval. The browser receives an approved snapshot and saves it through its own download manager. In Windows, `files.brief` is a GUI-only interactive export. The save dialog supplies the destination, and the file policy checks project scope, the protected data area, the filename and the requested extension. The renderer regenerates the report from the stored record. A GUI caller cannot supply arbitrary binary file content. The writer uses exclusive creation and refuses to overwrite existing files. File creation is subject to global and project modification policies. No additional agent, plugin or worker grants were added.

The decision transaction compares the current finding revision and signed request before updating. Both kinds of decision increment one revision. Verification records use the existing security_changes journal with an explicit Verification prefix. The original encrypted assessment stays intact. The report selector binds the saved ID, decision count, severity filter and output format. A stale request is rejected. A cancellation or storage error after writing begins may leave a file. Check the chosen location before retrying. There is no automatic repeat of a protected action.

SQLite user_version stays **12**, extension schema stays **1**. No DDL migration or bulk backfill is needed. Older observations are interpreted on read. Existing false-positive dispositions are recognized. The decision journal and findings follow the existing history deletion rules. Hostname changes and changes of Windows identity can affect access. A copied data folder alone is not a credential backup.

### Reporting limitations

The report writer uses deterministic templates. The summary describes the source method and coverage. The detail section includes severity, original confidence, evidence classification, verification, remediation state, evidence digest, generic category-level potential impact and existing recommendations. Approved JSON also lists the filtered decision timeline. Recorded CVE and GHSA identifiers are filtered and deduplicated within each observation. The exporter does not derive CVSS, invent advisory references, merge unrelated observations or independently verify advisory applicability.

The shareable export omits target labels, raw source, paths, live input, request data and operator names. It retains identifiers and digests so evidence can be reconciled locally. Treat them as sensitive. The previous full local JSON action remains separately labeled and can contain local identifiers. Keep that file private. PDF rendering uses standard Western fonts. Unsupported characters may be substituted. JSON preserves Unicode. The export is limited to 2,000,000 bytes before Base64 encoding. There is no export from an incomplete action that never saved evidence.

### Ownership and deployment

* The local workstation owns all review operations. Existing supervised agent access is unchanged. No new model calls, AI verification, cloud provider, external assessment or paid credentials are needed. The application remains useful offline.
* ReportLab 4.5.1 is pinned in requirements.txt for PDF generation. The build environment resolved Pillow 13.0.0 and charset-normalizer 3.5.3 with it. The desktop portable archive includes dependencies. The worker specification excludes the new report module and ReportLab. The reviewed desktop is a separate optional distribution.
* Before first use, open **Settings → Storage** in your current application, let operations settle and close all desktop, CLI, listener and worker processes. Back up the entire closed controller data folder, worker homes, projects, signing material and any separate Durable database. The Windows defaults are `%LOCALAPPDATA%\PASCAL` and `%USERPROFILE%\.pascal-worker`. Check `PASCAL_DATA_DIR` and `PASCAL_WORKER_HOME` for overrides. Preserve Windows vault entries under the same account. [Exact backup and verification commands](AUTOMATION-STUDIO.md#protect-existing-data-before-first-launch) are in the operator guide.
* Launch **dist/Phase-14/PASCAL/PASCAL Workstation.exe** on Windows x64 with Edge WebView2. Alternatively extract **dist/Phase-14/PASCAL-Windows-x64.zip** into a new folder and keep the complete PASCAL directory together. For rollback, stop all processes, save a separate copy of newer data, and restore the pre-upgrade backup with the retained Phase 13 binaries. Removing the extracted folder removes the application binaries. No new service, Docker image or background engine needs removal.

### Changed files

| Area | Files |
| --- | --- |
| Backend | pascal/security.py, pascal/security_reports.py, pascal/engine.py, pascal/permissions.py, pascal/desktop.py |
| Desktop | pascal/ui/app.js, pascal/ui/interface.js, pascal/ui/security.js |
| Build | requirements.txt, PASCAL-Worker.spec, packaging/portable.py, packaging/workers.py |
| Tests | tests/test_security_review.py, tests/security_review_smoke.py, tests/security_review_distribution_smoke.py, tests/security_smoke.py |
| Documentation | README.md, docs/SECURITY-REVIEW.md, docs/PHASE-14-REPORT.md, docs/PHASE-14-TESTS.txt |

## Verification results

The [test record](PHASE-14-TESTS.txt) lists the individual regression cases and the separate desktop and package checks. All tests used isolated profiles or disposable fixtures. No test assessed the operator's production projects. The sample [three-page PDF](../output/pdf/example-declared-settings/review.pdf) and [matching JSON](../output/pdf/example-declared-settings/review.json) document four observations from deliberately chosen settings. They make no claim about a real application or account.

| Verification | Evidence and result |
| --- | --- |
| Complete automated regression | **347 of 347 passed** in 623.997 seconds, 16 modules, no errors, failures or skips. All 334 earlier test names were retained. The 13 new review cases are included in this count. |
| Existing integrations | The run included 26 Security Laboratory, 24 plugin, 25 Studio, 28 agent, 21 project, 29 permission, 23 lifecycle and 9 presentation cases. A separate SDK test exercised local examples, signing and execution. |
| Dedicated review tests | 13 of 13 passed again in 9.797 seconds after the final PDF summary changes. Coverage includes stale revisions, approval reuse, filter binding, denied delegation, false-positive handling, machine and project scope, disabled history, JSON filtering, PDF extraction, native dialog cancellation and existing-file protection. The native save dialog was simulated for the file-write test. |
| Chrome | Full Classic and Modern desktop suites passed. Both appearances separately passed the review workflow and produced actual PDF and JSON downloads. The checks verified severity filtering, persisted operator decisions, labels omitted from exported content and unavailable sandbox controls. |
| Native Windows | The full Classic and Modern suites passed using real WebView2 and packaged CLI processes. They covered the review interface, local tools, WinVault test entries, approval and replay protection, PowerShell PTY, a real local Durable workflow and independent CLI timeline retrieval. |
| Interface regression | Four appearance and experience combinations at five viewport sizes each in Chrome and native WebView2. Checked shortcuts, project ID, unsaved file content, drafts, pinning, terminal input, reduced motion and settings persistence. |
| Previous-version data | A Phase 13 CLI created a disposable saved report. The extracted final CLI read the record, recorded an approved decision and exported both formats. The original encrypted bytes were unchanged and SQLite integrity and foreign key checks passed. A separate fault-injection run preserved all 60 legacy tables during rollback, then completed a repeated successful upgrade. |
| Portable distribution | Final ZIP CRC, member list and byte comparison passed for 2,936 entries. Both executables matched 62 compiled modules each. All 31 UI assets, two debugger adapters, 12 SDK examples and four bundled operator guides matched. The Phase 13 and default ZIP hashes were unchanged. |
| Static checks | Ruff E9, F and I checks, formatting of 11 affected Python files, syntax checks for 17 first-party JavaScript files and pip dependency checks passed. |
| Sandbox or live external targets | **0**. No remote or third-party systems were used as security test targets. Existing provider tests used local services or fixtures. Windows worker checks used loopback. No Linux runtime or second physical computer was qualified. |

The first broad Classic browser run exposed a missing shortcut from history to the existing Cryptography Workbench. The module links were restored and both full browser suites passed on rerun. The full regression and native desktop suites preceded the last PDF wording and layout refinement. The 13 focused cases, Chrome exports, extracted package report test, native switching suite and distribution checks were repeated for the final revision.

PyInstaller warned about optional pycparser tables and two Windows OpenConsole UI Automation libraries. The packaged terminal returned the expected calculated value. Poppler reported a missing Symbol display font during rendering. All three pages rendered, and visual inspection found no missing text or clipping in the sample. The parser also recovered the assessment ID, finding IDs and decision. This is not a guarantee for every font or script.

The release deliberately stays under **dist/Phase-14**. It does not replace Phase 13 in the default application folder. The remaining unsupported requirements are listed under Integration boundary above.

### SHA-256 manifest

| Path under dist/Phase-14 | Bytes | SHA-256 |
| --- | ---: | --- |
| PASCAL/PASCAL Workstation.exe | 13,274,460 | `A8DD3D6E33E8A796614987F9C16CDAE0DD79A814DFCC94F574E122610546FC41` |
| PASCAL/pascal.exe | 13,279,580 | `8807985DECF7873385D88D321B362E40DC01700F074FBD682C20C22A3822F3E9` |
| PASCAL-Windows-x64.zip | 65,640,786 | `66BBFEE924A4F18A696A738D55A98B060BC1E877EE9F55165CF3E6FB5BBE21DF` |
| PASCAL-Worker/pascal-worker.exe | 8,644,193 | `3468AED1A81EFF1DB1BC1F4B2B9B25DF7604C28A0E2110F7D28DA78A4BE99E63` |
| PASCAL-Worker-Windows-x64.zip | 26,430,641 | `580E51CA355C56464443346E84E45466022795A92713C8ABF6690B9C5E4DF102` |
| PASCAL-Worker-Linux-source.tar.gz | 123,517 | `6DE2E9A1E24E08199AC31A081D45F38E2B9B2F6355969874F1E83B05862D923C` |
| PASCAL-Plugin-SDK.zip | 28,012 | `F105C79588D3EF054FEE3F710F88B986D26C5957FBA95F90312BC280A3330468` |
