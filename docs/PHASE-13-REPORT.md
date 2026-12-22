# PASCAL Phase 13 release report

## Launch and rollback

1. In the old desktop, find the actual data directory under **Settings → Storage**. Close the desktop, all CLI sessions, listeners and workers after outstanding operations have settled. Reconcile external work independently.
2. Before opening either new executable, follow [the backup procedure with PowerShell verification](AUTOMATION-STUDIO.md#protect-existing-data-before-first-launch). Copy the entire controller folder, including hidden files and SQLite side files, and every worker home to a separate protected backup. Defaults are `%LOCALAPPDATA%\PASCAL` and `%USERPROFILE%\.pascal-worker`. Check `PASCAL_DATA_DIR` and `PASCAL_WORKER_HOME` for overrides. Also protect project files, signing keys and any Durable PostgreSQL database separately. Keep the same Windows account and its vault entries.
3. Open **dist/Phase-13/PASCAL/PASCAL Workstation.exe** on Windows x64 with Edge WebView2. Alternatively extract the complete **dist/Phase-13/PASCAL-Windows-x64.zip** into an empty folder. Keep the two executables and `_internal` together.
4. Open **Settings → Appearance → Interface Appearance**. Choose **Modern Workstation** or **Classic Workstation**, click **Apply settings**, then Escape. Under **Experience** choose **Simple** or **Advanced** and apply again. **Ctrl+K** opens search.
5. If reverting, stop all processes, retain a separate copy of the newer state, restore the verified closed pre-upgrade data at its original location and use the matching older desktop and worker distributions. The previous release is in **dist/Phase-12**. Changing executable folders alone still opens the same data.

## What changed

The [architecture assessment](PHASE-13-ARCHITECTURE.md) records the Phase 12 source and live desktop audit, the shared routing and storage design, and service boundaries. The most recent archived baseline was Phase 12. There was no separate 12.1 build. [The workstation guide](WORKSTATION-INTERFACES.md) describes all settings, controls and navigation paths.

* Classic retains the blue title strip, grey raised controls, white work surfaces, original workstation drawing and desktop interactions. The menus share the title area and Home has a single Command Center heading.
* Modern uses the same workspace instances with a dark navigation rail, compact toolbar, flat surfaces, line icons and updated spacing. Light and dark themes, density, text size, accents and motion work independently of the selected experience.
* The seven destinations are Home, AI, Development, Cybersecurity, Automation, Systems and Extensions. The sidebar and contextual routes reuse existing page IDs and plugin panel targets. Home shows system measurements, execution and review state, agent objectives, Studio activity, worker status, recent projects, recently used tools and up to 24 scoped pins. A pinned tool appears once.
* Simple is the default for new users. It adds help and offers short expandable groups. Advanced adds detailed navigation, technical metadata and shortcuts to existing controls. Both modes retain the same registry, workspace tools, authorization and action-specific approvals. The palette ranks pinned, recent and contextual items, lists disabled reasons and includes projects and commands. Opening an action still leaves authorization to its existing execution path.
* Settings can switch a live desktop while retaining its project, editor buffer, terminal and workflow draft. Global display defaults are separate from project preferences. The project switch still reloads the document to isolate sessions. No new workflow engine, provider, agent system, dependency, telemetry or paid service was introduced.

## Storage, security and compatibility

The release uses SQLite user_version **12** and extension schema **1** with no new schema migration. Preferences are merged into the existing settings document. Legacy Advanced users keep their experience. Pins are isolated by operator and project in the existing documents table. Older databases still use the transactional upgrade already in the product.

All acceptance checks used disposable data directories. The Windows tests created and removed test credentials under isolated project identities. No live user profile was migrated, inspected for secrets or backed up during this release. Tests used the shared reviewer for protected operations, exercised denial and one-use approval, and tested project boundaries. Availability hints cannot grant privileges.

## Verification

The [test record](PHASE-13-TESTS.txt) lists individual regression cases and outputs by suite. Repeated runs are not added to the unique test count.

| Test | Result |
| --- | --- |
| PASCAL regression | 334/334 passed in 409.417 seconds, 15 modules, 325 existing cases plus 9 new presentation cases. Zero failures, errors or skips. All 9 also passed separately. |
| Desktop regression | 2/2 full Chrome runs and 2/2 full native Windows WebView2 runs, Classic and Modern. Both exercised projects, editor and debugger, API and database tools, approval flows, agents, knowledge, system, infrastructure, security, networking, workers, Studio and plugins. |
| Switching | Four appearance and experience combinations at five viewport sizes per host. Tested 1440×900, 1024×768, 800×600, 600×730 and 1280×800. Checked sidebar labels, overlay, keyboard selection, disabled commands, alternate shortcut, context menu, pin deduplication, persistent settings, OS and explicit reduced motion, project identity and unsaved text. |
| Contrast and editor | 592 computed foreground/background samples across 16 theme, accent and interface combinations. Minimum 5.387 to 1 across 11 shell selectors and syntax samples for Python, JavaScript, JSON, CSS and SQL. Packaged editor highlighted 18/18 language modes and passed folding, navigation, indent, undo, read-only and JSON diagnostics. |
| Real local Durable | 34/34 upstream cases plus actual API, PostgreSQL and worker. Exercised dropped responses, outage, restart, leases, duplicate suppression, conflicting keys, retry, pause, resume, cancellation, blocked downstream tasks, history and reimport. The bundled template propagated pAsCaL → PASCAL → PASCAL! in Chrome and both native runs. A separate packaged CLI verified each native timeline. |
| Native and CLI | Real WebView2, WinVault test identity, hash parity, reviewed copy, replay denial, byte progress and embedded PowerShell. The PTY returned 2954 for 211 × 14. |
| Upgrade and rollback | Archived Phase 12 CLI, a populated fixture and two new desktop service sessions preserved project records, old settings, permissions, agent versions, knowledge collection, workflow and extension state. A previously enabled plugin ran and remained absent in a different project. Injecting a conflicting table on a Phase 11.1 database rolled back without partial extension tables. Repeated successful starts preserved 60 earlier tables and passed integrity and foreign-key checks. |
| Recovery and workers | A killed packaged indexer published zero partial files and resumed to 181 files. Two independent workers on Windows loopback passed concurrent digests and selective revocation. The controller and worker upgrade retained the same certificate, grants and remote tables across two reopens. |
| Plugins and SDK | 12 official examples matched. Checked discovery, review, activation, isolation, execution, disable, logs, workbench, developer CLI, signing, verification and packaged SDK execution. |
| Static checks | Ruff E9/F/I, formatting of 9 changed Python service and test files, syntax checks for 17 first-party JavaScript files and pip dependency checks passed. |

### Scope of evidence

Chrome and WebView2 tests used Playwright with real desktop services. Visual inspection covered the original desktop and rendered Classic, Modern, dark, settings, compact, extension and search views. A Windows accessibility-tree check also observed the packaged Development Workbench. Functional results come from interaction assertions and service outputs. The final menu and navigation changes received focused Chrome and packaged WebView2 checks after the wider regression runs. The final Python change after the full suite was formatting a condition. The focused tests and package comparisons were repeated.

Local PostgreSQL, Durable, TLS worker communication, shell, WinVault and desktop execution were real. Model traffic used deterministic fixtures and a local compatible endpoint. No paid inference, personal provider key, production infrastructure change or live cloud deployment was used. The SDK run omitted its optional public HTTP example. Remote tests used independent processes on this Windows host. Linux runtime, a second physical machine and Redis-backed operation were not qualified. The Linux deliverable is source. Contrast was sampled, and display checks used CSS viewport sizes. Full accessibility certification, screen reader testing and physical multi-monitor scaling remain unverified.

### Findings resolved during verification

The first browser pass exposed script load order. The new test fixture initially restored the entire Windows environment, dropping an empty Git variable and breaking two Git tests. It now restores only its own data directory. Initial expectations for an unconfigured project were corrected to respect the policy that disables modifications by default. The unsaved-buffer check explicitly enables changes on the temporary project. The migration comparison runs before opening a project because the CLI intentionally updates its recent-use timestamp. The Windows switching fixture now lives outside the protected controller directory.

Native smoke tests caught duplicate pinned and recent entries after CLI use. Recent now excludes pins and the original unique-button assertion remains intact. The contrast harness waits for first-run setup to finish remounting Home. Navigation tests now cover alternate shortcut hints and secondary-click routes. The packaged app passed after PyInstaller warned about optional pycparser tables and two OpenConsole UI Automation imports. A transient Windows icon-write failure succeeded on retry. The real PTY and WebView2 checks exercised the resulting build.

## Changed-file inventory

| Area | Files |
| --- | --- |
| Services | pascal/desktop.py, pascal/presentation.py |
| Shared interface | pascal/ui/index.html, app.js, interface.js, interface.css, overview.js, icons.js, workspaces.js |
| Existing views in pascal/ui | agents.js, development.js, extensions.js, guide.js, knowledge.js, machines.js, projects.js, providers.js, studio.js |
| Packaging | packaging/portable.py, packaging/workers.py |
| New tests in tests | test_presentation.py, interface_smoke.py, contrast_smoke.py, presentation_distribution_smoke.py |
| Existing test harnesses in tests | desktop_smoke.py, windows_package_smoke.py, extension_distribution_smoke.py |
| Documentation | README.md, docs/AUTOMATION-STUDIO.md, docs/WORKSTATION-INTERFACES.md, docs/PHASE-13-ARCHITECTURE.md, docs/PHASE-13-REPORT.md, docs/PHASE-13-TESTS.txt |

## Local distribution

The editable project root contains the Python services in **pascal**, desktop UI in **pascal/ui**, SDK in **pascal_sdk**, tests in **tests**, packaging scripts in **packaging** and operator guides in **docs**. The portable release includes the workstation guide. Generated test logs, screenshots and local release helpers are under **build**. No files were uploaded.

The versioned distribution lives in **dist/Phase-13**. The matching conventional **dist** paths were updated after verification. All 3,058 released files matched the staged build after 27 local replacements or additions. All 3,054 archived Phase 12 files were retained and verified unchanged. ZIP CRCs, membership and file bytes matched all 2,925 portable entries. Comparisons covered 31 UI assets, both debugger adapters, 12 official SDK examples and 61 compiled modules in each of the desktop and CLI executables. The SDK ZIP contains 20 files. The Windows worker ZIP has 129 members and 26 compared modules. The Linux source package has 32 files.

| Path under dist/Phase-13 | Bytes | SHA-256 |
| --- | ---: | --- |
| PASCAL/PASCAL Workstation.exe | 11,438,491 | `817D887523E720B004448AC9875199022C952CF822C519895E27AAE3CFF0F12B` |
| PASCAL/pascal.exe | 11,443,611 | `6964F48076D6E05730F97B0E64D4F287C63D39E8E89704177760A639FD25CC90` |
| PASCAL-Windows-x64.zip | 56,132,649 | `542411DF099A5EB545E0E865C8FA91C380FF3BD98F822269DB77E01749171FB4` |
| PASCAL-Worker/pascal-worker.exe | 8,093,343 | `4C2E90DDB701E6C2E65E53A78131363B328F10A9A38AAA7C39A2C25FBAC3374A` |
| PASCAL-Worker-Windows-x64.zip | 20,176,595 | `0C75390669ACEB11C52DBFD76C1A2DA7285821CDAFDA7BD1E23204345F115E48` |
| PASCAL-Worker-Linux-source.tar.gz | 123,377 | `C1B6E13A2F52EB8A393C133739EABF113E77C9990363C0ACCB3C9FB7212119E1` |
| PASCAL-Plugin-SDK.zip | 28,012 | `F105C79588D3EF054FEE3F710F88B986D26C5957FBA95F90312BC280A3330468` |
