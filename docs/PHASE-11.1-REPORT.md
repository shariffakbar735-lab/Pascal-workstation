# PASCAL Phase 11.1 corrective release

**Verified on Windows x64.** The rebuilt workstation now consumes the uppercase result before appending punctuation. The [executable](../dist/PASCAL/PASCAL%20Workstation.exe) and [portable ZIP](../dist/PASCAL-Windows-x64.zip) match the versioned [Phase 11.1 directory](../dist/Phase-11.1/). The [Phase 11 snapshot](../dist/Phase-11/) remains intact. Phase 12 work has not begun.

## Back up and launch

1. In the current workstation, record **Settings → Storage**. The default controller directory is `%LOCALAPPDATA%\PASCAL`. A configured `PASCAL_DATA_DIR` takes precedence. Record any custom worker homes and outstanding external jobs.
2. Let active work settle. Close the workstation, CLI sessions, listeners and workers. Run the [PowerShell backup procedure](AUTOMATION-STUDIO.md#protect-existing-data-before-first-launch) on the same Windows account. It copies the entire closed controller and optional worker directories to a new private folder and checks counts and SHA-256 hashes. Include any other worker homes and back up project files and Durable PostgreSQL separately. Preserve Windows Credential Manager access. Folder backups exclude those credentials.
3. From the project folder, launch `dist\PASCAL\PASCAL Workstation.exe`. For portable use, verify the ZIP with `Get-FileHash -Algorithm SHA256 -LiteralPath .\dist\PASCAL-Windows-x64.zip`, compare the value below, then extract the **whole ZIP** into a new empty directory. Open `PASCAL\PASCAL Workstation.exe` there. Keep `_internal` alongside both executables. The desktop requires Microsoft Edge WebView2.
4. To verify the correction, connect a trusted local Durable service under **Automation → Automation Studio → Durable Engine**. Select **Templates → Durable text processing → Use template**, save, enter `{"text":"pAsCaL"}`, choose **Submit to Durable**, review the input and approve. Check **History → Monitor** for `PASCAL!`. The [operator guide](AUTOMATION-STUDIO.md#durable-connection-and-recovery) covers the separate service.
5. For rollback, close all processes, keep a separate copy of current data and restore the verified backup with the matching original build. Reconcile external operations independently.

## Cause and correction

The old run completed successfully with `pAsCaL!`. The old smoke test always supplied `PASCAL`, so the incorrect and correct paths produced identical strings. With mixed-case input, the new test failed against the original template before the change.

Studio clones an example or validates an import, then saves a version. The adapter checks that `depends` orders the chain and maps `args` to the native `config`. Durable's worker selects the original workflow input unless `source` names an earlier output. The original report step had only a suffix. It waited for the transform but read the original text.

Only the **report** node's configuration changed in application code. The node keeps `depends: ["format"]` and now has `args: {"source":"format","suffix":"!"}`. The validated definition matches the [corrected JSON example](PHASE-11-DURABLE-EXAMPLE.json). The first step still reads the submitter's input. There is no automatic change to the engine, importer or saved workflows.

**Existing copies** retain their exact behavior. For an affected saved copy, select **report**, set **Native configuration** to `{"source":"format","suffix":"!"}`, then **Save new version**. A new copy of the corrected template is another option. Keep any intentional original-input selection unchanged.

## Verification

[Full test transcript](PHASE-11.1-TESTS.txt) · [Architecture](PHASE-11-ARCHITECTURE.md#durable-contract) · [Original acceptance finding](PHASE-11-ACCEPTANCE.md)

| Check | Observed result |
| --- | --- |
| PASCAL discovery | 301/301 passed in 573.201 s, including 298 prior tests and three new cases. No skips. |
| Phase 11 separate rerun | 25/25 passed in 23.281 s. This overlaps the discovery suite. |
| Upstream Durable | 34/34 passed in 45.39 s at commit `7b8d9f454310d444782f248b041ab909f465364d`. |
| Real Chrome → Studio → Durable | Signed submission and reimport passed. Run `a3bb48dc-0a37-4647-a274-f0d4283d1d21` recorded `pAsCaL` → `PASCAL` → `PASCAL!`. |
| Real Windows WebView2 → Durable | Run `4fc6ec5e-f3ad-4451-8144-380c6f689082` produced the same sequence. A fresh packaged CLI reopened the desktop receipt and verified the same native ID and output. |
| Data selection and errors | Validated the saved template against the example, reimported the saved JSON and checked a new flow. A three-step trim, uppercase and wrap chain produced `[STUDY]`. A legacy chain preserved whitespace and case. A non-string producer input failed with no output or downstream attempts. Invalid, missing-target, self and forward references were rejected on validation and save. |
| Recovery and review | Real worker and API restart, expired lease, dropped-response reconciliation, duplicate suppression, conflicting key, reviewed retry, pause, resume and cancel passed. Response loss was injected after an actual start. |
| Storage | Schema 12 unchanged. Extracted CLI rollback and double-launch checks preserved 51, 54, 56 and 58 prior tables from schemas 8, 9, 10 and 11. SQLite integrity and foreign keys passed. |
| Broader checks | Browser and packaged desktop suites passed, including CLI approvals, native terminal, project boundaries, local model fixture, offline help, workspace navigation, 18 editor modes, knowledge interruption recovery and independent loopback workers. |
| Static checks | Ruff E9, F and I passed, as did formatting for the three edited test files, syntax checks for 14 desktop scripts and dependency checks. Broader default Ruff rules still flag existing style issues. |
| Release integrity | CRC, exact ZIP names and all 2,900 file contents passed in staging and after publication. Both executables matched 56 source modules each. Both debugger adapters and all 26 UI assets matched source. All 3,032 distribution files matched staging. |

The revised smoke test checks the actual saved definition, step inputs, output map, final result and History row. Timing and environment issues during qualification are recorded in the transcript. The upstream legacy endpoint was enabled only for its own compatibility suite. The test server serving PASCAL stayed on v1. The final Windows package checks used the platform encoding for CLI output.

## Build and scope

Built with Python 3.11.9 and PyInstaller 6.22.3 using `PASCAL.spec` and `packaging/portable.py`. The product version remains `1.0.0` as in Phase 11. Identify this corrective build by its directory and hashes.

| Artifact | SHA-256 |
| --- | --- |
| PASCAL-Windows-x64.zip, 55,966,528 bytes | `839BF105F65AC4D54B201E502C86D0897D73B047E1FAC8DB9D6144683EEB5488` |
| PASCAL Workstation.exe | `8F20CB3FC58936F12C29BA04C6B1B0E1B1BB10406684519A182B3B2B3C86673D` |
| pascal.exe | `C9E08D5F41C43D69A70E2C03651B9F4F6DBA83EC72FA981AB8E9DE21C7930C99` |

The six changed distribution files are the desktop, CLI, bootstrap ZIP, Studio JavaScript, operator guide and workstation ZIP. The bootstrap ZIP's 155 members were byte-identical across builds. Worker artifacts stayed byte-identical. PyInstaller warned about two optional pycparser tables and two OpenConsole Windows API-set libraries. The packaged shell returned the expected calculation. The loopback SSH fixture logged socket closures during teardown and verified both endpoints' file bytes.

### Changed source and documentation

- [Studio template](../pascal/ui/studio.js) is the only application source change.
- [Contract tests](../tests/test_studio.py), [Durable integration and browser tests](../tests/studio_durable_smoke.py), and [Windows release tests](../tests/windows_package_smoke.py) cover the correction. Supply `--durable-python` with the dedicated test environment's Python executable for the native integration check.
- [README](../README.md), [operator guide](AUTOMATION-STUDIO.md), [architecture](PHASE-11-ARCHITECTURE.md), [original report](PHASE-11-REPORT.md), [acceptance record](PHASE-11-ACCEPTANCE.md), this report and the test transcript document the release.

### Boundaries

Verification used temporary PASCAL profiles, disposable projects and a temporary PostgreSQL database with real Durable services on loopback. Redis was unavailable and PostgreSQL polling was exercised. The separate upstream service requires a trusted environment. No production database, normal provider configuration or user API key was used for the release tests. AI responses came from mocks or loopback fixtures. Vault checks used disposable project identities. The AWS checks used SDK stubs. The independent toolchain fixture intentionally included one skipped pytest case. No live cloud inference, physical two-machine test or Linux runtime qualification was performed for this correction.
