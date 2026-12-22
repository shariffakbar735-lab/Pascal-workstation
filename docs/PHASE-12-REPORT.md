# PASCAL Phase 12 release report

## Scope

Phase 12 extends the existing Phase 11.1 workstation. The packaged release passed 325 PASCAL regression tests, 34 Durable upstream tests, Chrome and native WebView2 acceptance. [Open the release artifacts](../dist/Phase-12/) or [download just the developer kit](../dist/Phase-12/PASCAL-Plugin-SDK.zip). Back up the existing profile before launching either executable.

The implementation covers the shared plugin lifecycle, scoped permissions, Python authoring SDK, local developer tools, repository discovery and integration with existing PASCAL services. It keeps the Command Center, blue, grey and white styling, WebView2 desktop, CLI and prior Community Plugins recipes. The legacy recipes remain a separate compatible document format. No Phase 13 work or external marketplace publication is included.

The [audit and architecture decisions](PHASE-12-ARCHITECTURE.md) identify the original integration points. The [SDK guide](PLUGIN-SDK.md) covers authoring, manifests, examples, permissions, packaging, signatures, repositories and compatibility. [Test evidence](PHASE-12-TESTS.txt) lists the regression cases and release checks.

## Where to start

* Open **Extensions / Plugin Marketplace** to search the bundled catalog, filter by category or trust and review versions, permissions, dependencies, instructions, changelog and publisher details. Featured is a curated subset of bundled packages. There are no invented ratings, downloads or certifications.
* Use **Plugin Manager** for installed, available, update and disabled views, permission decisions, logs, source management, import, export and developer mode. Choose the project first. A global installation is independent of project installations. Inspect and install a package, then explicitly enable selected grants. Revocation withdraws access. A grant can last up to 1,440 minutes or remain until withdrawal.
* Open **Plugin Tools** for enabled tools. Approved text panels also appear in their specified workspaces. Example packages include line cleanup, release labels, a list agent, a text provider, a Studio branch-name node and timer, GitHub service status, JSON normalization, subnet inspection, text digest, document statistics, knowledge search and host information.
* In **Plugin Workbench**, create a draft, inspect the project and contribution definitions, edit the JSON and configuration, validate, verify a signature, trace a transform, build a package or export an index. The local runner operates on the draft without an installation. It cannot exercise host side effects. Use a disposable profile for those tests.
* The [Python SDK](../pascal_sdk), [independent author example](../pascal_sdk/author_example.py), [starter source](../pascal_sdk/starters.py) and [offline index](../pascal_sdk/examples/index.json) ship alongside the desktop. A separate trusted Python interpreter is needed for SDK development. No separate Python installation is needed to use bundled packages.

## Execution and security decisions

**Package boundary.** The open data contract accepts pascal.plugin/1 with pascal.declarative/1. It validates every declared contribution, permission, compatibility range and dependency graph, rejects unknown handlers, limits package size and bounds pipeline expansion. Only the host supplies executable handlers. The current SDK does not install downloaded Python, native modules, commands, HTML, arbitrary scripts, executable archives or containers. Host handlers run in the workstation process. There is no OS sandbox, subprocess confinement or container guarantee. Running author-provided Python outside the workstation carries the normal rights of that interpreter. Do not run unreviewed build scripts.

**Execution.** An extension resolver on the existing engine registry exposes active scoped tools as ext.package.tool.vMajor. Requests and approval bindings include package identity, version and a changing installation revision. The central permissions service checks the caller, scope, project policy, action and normalized arguments. Host bindings reuse the existing action descriptions and handlers under the shared dispatcher. Direct review is required for host actions, changes and repository reads. The handler verifies the execution context and resolves grants again before invoking an operation. Interactive stateful tools keep only an execution count. Lifecycle events and errors are recorded in scoped history with the run reference. Declarative callbacks supply static event messages.

**Least privilege.** Install grants nothing. Users acknowledge a publisher and select declared grants on activation. Admin requests are reserved and cannot be enabled. Project and machine references use the existing boundaries. Providers use Setup Center and the existing credential service. API and private repository tokens are project aliases checked against the exact allowed origin. Exports exclude stored credentials and approval receipts. A user can still put sensitive text into a free-form setting. Treat all configuration and export files as private. Credential pattern checks are a safeguard with incomplete coverage.

**Withdrawal.** Live registrations depend on grants, expiry, dependency availability, supported versions and integrity. Revoke, disable, repair, upgrade, rollback and uninstall retire agent contributions and withdraw related timer registrations. Workflows are retained. Missing nodes fail validation or execution. In-flight external work can outlive revocation and requires reconciliation. No rollback of external operations is implied. Disabled adapters may leave saved host connections and vault entries for the owner to manage.

**Agent, workflow and service contracts.** Agent profiles use the existing orchestration runtime, carry no initial action grants and can request opted-in pure transform tools. Studio exposes typed local text nodes with explicit manual retry and idempotence and existing interval scheduling. Native Durable tasks remain unchanged. Adapters use a fixed HTTPS base, models and chat routes, supported header types, text discovery and existing provider errors. Development, infrastructure, machine, knowledge, project, file, network and defensive analysis contributions use the reviewed host operations listed in the SDK. No remote plugin code is deployed.

**Distribution.** Sources can be a direct JSON package, a local directory, an index, a public GitHub raw reference or a public HTTPS endpoint including an organization registry with a project bearer alias. Registries serve complete packages inline. Discovery is operator-initiated. Publication exports files for the developer to host. There is no public PASCAL marketplace server, central identity authority, automatic publishing, OAuth onboarding, background installation or automatic dependency download.

**Trust.** Official requires a release-pinned content digest. Verified publisher requires a valid Ed25519 signature plus a locally pinned public key fingerprint and publisher pair. Community indicates a valid unpinned signature. Unverified indicates unsigned nonofficial content. A bad signature is rejected. The cryptography library performs signing and verification. Verify the fingerprint independently before pinning. These checks do not certify code safety or a person's legal identity. Names on unsigned releases are self-asserted.

## Migration and data ownership

The existing startup transaction retains SQLite user_version 12. An independent extension_schema record at version 1 permits additive migration from Phase 11.1 and preserves the historical base migration chain. The migration creates extension_state, extension_events, extension_agents and the scope index. The same store initialization is used on worker profiles. Workers have no extension handler runtime. Startup rejects unsupported extension schema versions. A conflicting table rolls back the migration. Reopening a successfully upgraded database does not reprovision installations.

State is scoped by local identity, project and controller hostname. A change in hostname may require reconfiguration. The scoped record uses the existing authenticated state mechanism and a revision counter. It holds package metadata, settings, selected grants, expiration, sources, local publisher pins, rollback snapshots and retained data. This mechanism is separate from OS credential storage. Changes serialize under a SQLite write transaction and stale inventory approvals fail. The inventory limit is 100 installed packages and the state size limit is 8,000,000 canonical bytes per scope.

Dependencies use inclusive numeric ranges. Install compatible dependencies first. Cycles, incompatible upgrades and removal of required dependencies are rejected. Updates require publisher continuity and higher versions. An official upgrade must also be pinned by the release. A configuration upgrade can advance one version at a time with key renames. Rollback preserves the execution counter and restores a previous package and settings, with up to five snapshots. Repair requires the matching digest. Uninstall keeps a per-ID settings and usage backup. Export it before installing another version with the same ID. Restore only to the exact disabled package. Recheck permissions after all changes.

## Changed files

| Area | Files |
| --- | --- |
| Scoped runtime, marketplace, storage | pascal/extensions.py, pascal/market.py, pascal/store.py |
| Shared dispatch, policy, scope and desktop | pascal/engine.py, pascal/permissions.py, pascal/projects.py, pascal/cli.py, pascal/desktop.py |
| Service integrations | pascal/agents.py, pascal/orchestration.py, pascal/providers.py, pascal/assistant.py, pascal/studio.py |
| Desktop | pascal/ui/app.js, index.html, workspaces.js, providers.js, studio.js, extensions.js, extensions.css |
| Authoring SDK | pascal_sdk/pyproject.toml, __init__.py, __main__.py, starters.py, author_example.py |
| Bundled data | pascal_sdk/examples/index.json and the 12 individual *.pascal.json files enumerated in the SDK guide |
| Packaging | PASCAL-Worker.spec, packaging/portable.py, packaging/workers.py, packaging/plugin_sdk.py |
| Tests | tests/test_extensions.py, extension_smoke.py, extension_distribution_smoke.py, extension_sdk_smoke.py, desktop_smoke.py, windows_package_smoke.py, machine_smoke.py, verify_distribution.py |
| Documentation | README.md, docs/AUTOMATION-STUDIO.md, PLUGIN-SDK.md, PHASE-12-ARCHITECTURE.md, PHASE-12-REPORT.md, PHASE-12-TESTS.txt |

## Backup, launch and recovery

1. In the **current** desktop, read Settings / Storage and check any PASCAL_DATA_DIR override. Let active operations settle. Record work needing reconciliation. Close all PASCAL desktops, CLIs, schedulers, listeners and workers before the first launch of either new executable.
2. Use the [copy and SHA-256 verification procedure](AUTOMATION-STUDIO.md#protect-existing-data-before-first-launch) for the actual controller and each worker. The defaults are `%LOCALAPPDATA%\PASCAL` and `%USERPROFILE%\.pascal-worker`. Respect custom PASCAL_WORKER_HOME values. Keep complete private backup copies outside the program tree, including hidden files, SQLite side files, keys and certificates. Separately protect projects, independent Durable PostgreSQL databases, SDK signing keys and published packages. Keep the original Windows account and vault entries. File copies do not contain Windows Credential Manager entries.
3. Open [PASCAL Workstation.exe](<../dist/Phase-12/PASCAL/PASCAL Workstation.exe>) or extract the [portable ZIP](../dist/Phase-12/PASCAL-Windows-x64.zip) into an empty directory. Keep the whole PASCAL folder including _internal intact. Windows x64 requires WebView2. From the source root use the following PowerShell command.

```powershell
& '.\dist\Phase-12\PASCAL\PASCAL Workstation.exe'
```

4. Check projects, agents, provider connections, workflows and machines before running operations. In Extensions, try Clean lines with disposable input. For package-only recovery first use Plugin Manager's backup, repair and rollback actions.
5. For a workstation rollback, close every process again. Keep a separate copy of the upgraded data. Restore the verified complete pre-upgrade controller and worker backups to their original locations and use the matching [Phase 11.1 binaries](../dist/Phase-11.1/). Reconcile any intervening projects, vault changes and external operations independently. Never overlay an older release on the new profile.

## Verification results

The final complete PASCAL run passed **325 of 325** tests in 1,269.627 seconds. There were no failures, errors or skips. The 24 new tests also passed independently in 76.791 seconds. The focused run is included in the total. Durable's separate upstream suite passed **34 of 34** in 40.24 seconds. See [the named tests, timings, release manifest and integration evidence](PHASE-12-TESTS.txt).

| Regression module | Passed | Regression module | Passed |
| --- | ---: | --- | ---: |
| Agents | 28 | Development | 29 |
| Execution contract | 5 | Plugin extensions | 24 |
| Infrastructure | 32 | Knowledge | 25 |
| Laboratory | 21 | Lifecycle | 23 |
| Permissions | 29 | Projects | 21 |
| Remote workers | 21 | Security | 26 |
| Studio | 25 | Workstation | 16 |

| Additional qualification | Result and evidence |
| --- | --- |
| Chrome desktop | Passed focused and complete runs. Reviewed install with zero grants, explicit activation, execution, disable, uninstall, developer validation and test, legacy page, workspace navigation, compact layout, approvals, projects, terminal and existing tools. |
| Native Windows desktop | Passed packaged WebView2 and CLI checks. Included plugin screens, scope refusals, approval replay refusal, byte progress, terminal, live worker enrollment, WinVault, agent and project workflows. |
| Durable | Passed local API, worker and PostgreSQL runs from Chrome and native Windows. Observed pAsCaL to PASCAL to PASCAL! and a matching fresh CLI timeline. Forced response loss, service restart, lease recovery, duplicate and conflicting submission, retry, pause, resume, cancellation, three-step references, legacy input and failed predecessor behavior passed. |
| Developer kit | Passed isolated pip install, author API, CLI create, check, test, build and index, draft traces, packaged SDK execution through the compiled CLI and extracted SDK smoke. Generated an encrypted temporary Ed25519 private key and verified its signed package. Invalid signatures and altered content were refused. |
| Marketplace | Verified 12 official packages against generated definitions and the delivered index. Checked local package and directory discovery, source metadata, signatures, pins, unsigned content, incompatible bounds and duplicates. The GitHub status example completed a credential-free public HTTPS request and validated the response structure. |
| Boundaries | Passed undeclared registration and escalation rejection, stale and replayed approval checks, expiry, revocation, broker context, project scope, file, network, machine, credential-origin checks and tampered inventory rejection. New agent, text adapter, workflow node, timer, panels, development, infrastructure and knowledge checks passed within the supported contracts. |
| SQLite | The Phase 11.1 executable populated a temporary profile. An injected migration conflict in the extracted new CLI rolled back. Two launches preserved the original rows across all 60 application tables. Integrity and foreign-key checks passed. Earlier schema 11, 10, 9 and 8 fixtures preserved 58, 56, 54 and 51 tables respectively, including rollback and repeat startup. |
| Worker identity | Upgraded Phase 11.1 controller and worker profiles retained all remote tables, reauthenticated using the same certificate, honored a scoped grant and revoked it. Separate Windows loopback tests ran concurrent independent native and source workers. |
| Recovery and tooling | Interrupted packaged knowledge sync published no partial documents, then resumed with 181 files. Staged editor tests covered 18 language modes. Node TypeScript debugging, offline Python environment and dependency management, SSH/SFTP loopback and credential cleanup passed. The disposable pytest project intentionally contains one passing and one skipped case. |
| Release hygiene | Ruff E9/F/I, targeted format checks, syntax checks for 15 desktop scripts and pip check passed. The PowerShell backup example copied and hash-verified temporary worker and controller directories. No production profile backup was taken. |

### Live, simulated and unqualified behavior

* Real local execution used SQLite, native Windows processes, Windows Credential Manager with disposable identities, Ed25519 key operations, Chrome, WebView2, ephemeral loopback TLS workers, PostgreSQL and the existing Durable checkout. The only deliberate live external example call was the public GitHub status GET. No customer provider key, cloud account or private repository was needed.
* Provider catalog and chat traffic used fixtures or loopback. The plugin adapter unit check substituted target resolution, HTTP and vault access. Independent live WinVault tests used generated credentials. The GitHub registry route and bearer origin transport were tested using fixture responses. No project or package was uploaded. There was no paid model inference, external marketplace publication or private registry qualification.
* Durable used a deliberately dropped response to test reconciliation. Redis was unavailable in the harness. The PostgreSQL worker, recovery and receipt paths passed without it. Infrastructure protocol checks included 24 offline Botocore stub operations and an in-memory SSH server with a substituted client key.
* No second physical machine, Linux execution, macOS desktop or external worker enrollment was qualified. The Linux worker source was checked for contents and exercised on Windows. The data-only runtime does not provide executable third-party language support, arbitrary UI controls, a process sandbox, provider streaming, new native Durable task types or arbitrary plugin code deployment. Plugins can use the listed connectors and existing knowledge services. Custom drivers and parsers require future host support.

### Earlier test issues and build warnings

An initial 301-case legacy run spanned a long interruption and reported two timing failures involving supervised worker selection and controller process loss. Both passed on an unchanged focused rerun and in the complete 325-case run. The first full Chrome test failed while cleaning up the worker fixture after its successful operations. On Windows the virtual environment launcher could exit while its child held worker.lock. The smoke harness now controls the actual interpreter with the same virtual environment. All existing assertions were retained. The complete browser rerun passed.

PyInstaller reported optional pycparser table imports and two OpenConsole UI Automation API-set DLL resolution warnings. The packaged Windows terminal, CLI and desktop checks passed on this computer. The loopback SSH test logged a connection reset during disconnect and passed its assertions. Other OS releases remain unqualified.

## Build and package results

PyInstaller 6.22.3 and Python 3.11.9 built separate desktop and worker distributions with PASCAL.spec and PASCAL-Worker.spec. The portable, worker and SDK packaging scripts produced the following artifacts. SHA-256 hashes refer to these release files.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| [Windows workstation ZIP](../dist/Phase-12/PASCAL-Windows-x64.zip) | 56,099,658 | `BF00B0C7BE98351A2BBB9EE6140EBCF6A9A7C9EC524E059C5E050BAB71A97C28` |
| [Workstation executable](<../dist/Phase-12/PASCAL/PASCAL Workstation.exe>) | 11,431,944 | `3B5E4561B9C0065C1709781D2BAD111DCD2DAD42BE7DA22495B5406F978D7351` |
| [CLI](../dist/Phase-12/PASCAL/pascal.exe) | 11,437,064 | `D314E62E07847DBDA260E9885EE30C39302297B96384A366ECFC2079D5BD7545` |
| [Standalone SDK](../dist/Phase-12/PASCAL-Plugin-SDK.zip) | 28,012 | `F105C79588D3EF054FEE3F710F88B986D26C5957FBA95F90312BC280A3330468` |
| [Windows worker ZIP](../dist/Phase-12/PASCAL-Worker-Windows-x64.zip) | 20,178,604 | `0D53879EFCE7634232136FFE76107F95E9419FBD050182042B347E74F4C87408` |
| [Linux worker source](../dist/Phase-12/PASCAL-Worker-Linux-source.tar.gz) | 123,403 | `ED5348EEFA4DC1075E3D39C16495BDB6C174651667EDA9AFDF9E69E619CDBA14` |

All 2,921 workstation ZIP members passed CRC, inventory and byte comparison. Both executables matched 60 compiled modules each, the 28 UI assets matched source and both debugger adapters matched. The Command Center render function, workstation stylesheet, icons and both SVGs matched the old release. The SDK ZIP contained 20 verified files. The Windows worker matched 26 modules and 129 members and omitted the SDK, marketplace and plugin runtime. The Linux source archive contained 32 verified files.

The local release operation changed 37 files in the conventional dist locations and compared all 3,054 release files to the staged Phase 12 distribution. All 3,032 files of Phase 11.1 were preserved. The final conventional desktop ZIP and executable verification passed a second time. No external release was published.
