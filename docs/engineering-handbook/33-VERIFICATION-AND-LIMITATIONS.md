# 33 Verification and Limitations

[Handbook](README.md) · [Previous](32-API-AND-COMPONENT-REFERENCE.md) · [Next](appendices/A-ALL-SCRIPTS.md)

## Evidence policy

Each label applies to the passage, table or example that follows it. A source link identifies implementation. A suggested exercise does not establish a passing test. Use the actual results below when making claims.

- [SOURCE VERIFIED] Current source or configuration was inspected. This does not establish runtime success.
- [GIT HISTORY] Local checkout, log, diff or blame evidence.
- [DOCUMENTED] Prior report, historical transcript or supplied status.
- [TEST VERIFIED] A specific check was run in this investigation.
- [LIVE VERIFIED] Actual live deployed or external behavior. No new external check receives this label.
- [INFERRED] Technical interpretation, proposed command, lesson or maintenance recommendation.
- [UNKNOWN] Evidence is insufficient to reconstruct the fact.
- [UNVERIFIED] Behavior remains unqualified here.

## Fresh focused checks

[TEST VERIFIED] 2026-12-22 · Windows 11 x64 · Python 3.11.9 in the existing development environment. Working directory was the editable root. Tests used temporary state. Equivalent PowerShell invocation below retains the actual interpreter selection and unittest arguments. The temporary suffix changes per invocation.


```powershell
$buildPython = Join-Path $env:LOCALAPPDATA 'Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\Local\PascalBuild\venv\Scripts\python.exe'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PASCAL_DATA_DIR = Join-Path $env:TEMP ('pascal-doc-' + [guid]::NewGuid().ToString('N'))
$env:PYTHONPATH = (Resolve-Path tests).Path
& $buildPython -m unittest -v test_execution_contract test_permissions.ApprovalTests.test_concurrent_consume_dispatches_once test_lifecycle.LifecycleTests.test_key_is_durable_and_concurrent_duplicate_is_refused test_projects.ProjectTests.test_documents_workflows_and_history_are_scoped test_agents.AgentTests.test_graph_validation_no_partial_plan test_studio.Studio.test_transform_script_and_branch test_studio.Studio.test_durable_example_import_and_publication test_studio.Studio.test_durable_rejects_unknown_self_and_forward_references test_studio.Studio.test_durable_preserves_input_selection_across_saved_versions test_presentation.PresentationTests.test_defaults_are_additive
```

```text
test_entry_point_parity_and_workflow_correlation (test_execution_contract.ExecutionContractTests.test_entry_point_parity_and_workflow_correlation) ... ok
test_future_schema_is_rejected (test_execution_contract.ExecutionContractTests.test_future_schema_is_rejected) ... ok
test_history_failure_preserves_result_and_primary_error (test_execution_contract.ExecutionContractTests.test_history_failure_preserves_result_and_primary_error) ... ok
test_legacy_migration_is_concurrent_and_preserves_records (test_execution_contract.ExecutionContractTests.test_legacy_migration_is_concurrent_and_preserves_records) ... ok
test_stable_errors_and_payload_redaction (test_execution_contract.ExecutionContractTests.test_stable_errors_and_payload_redaction) ... ok
test_concurrent_consume_dispatches_once (test_permissions.ApprovalTests.test_concurrent_consume_dispatches_once) ... ok
test_key_is_durable_and_concurrent_duplicate_is_refused (test_lifecycle.LifecycleTests.test_key_is_durable_and_concurrent_duplicate_is_refused) ... ok
test_documents_workflows_and_history_are_scoped (test_projects.ProjectTests.test_documents_workflows_and_history_are_scoped) ... ok
test_graph_validation_no_partial_plan (test_agents.AgentTests.test_graph_validation_no_partial_plan) ... ok
test_transform_script_and_branch (test_studio.Studio.test_transform_script_and_branch) ... ok
test_durable_example_import_and_publication (test_studio.Studio.test_durable_example_import_and_publication) ... ok
test_durable_rejects_unknown_self_and_forward_references (test_studio.Studio.test_durable_rejects_unknown_self_and_forward_references) ... ok
test_durable_preserves_input_selection_across_saved_versions (test_studio.Studio.test_durable_preserves_input_selection_across_saved_versions) ... ok
test_defaults_are_additive (test_presentation.PresentationTests.test_defaults_are_additive) ... ok

----------------------------------------------------------------------
Ran 14 tests in 5.801s

OK
```


[TEST VERIFIED] Test implementation — [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_permissions.py](../../tests/test_permissions.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_projects.py](../../tests/test_projects.py), [tests/test_agents.py](../../tests/test_agents.py), [tests/test_studio.py](../../tests/test_studio.py), [tests/test_presentation.py](../../tests/test_presentation.py). The saved Durable example test validates translation and a local version round trip. It does not publish to a live service. The local Studio experiment with code and output in [15 Automation And Durable](15-AUTOMATION-AND-DURABLE.md) invoked the real Desktop dispatcher without starting an HTTP listener. Integrity ok and one Studio receipt apply only to that fresh database.


## Registry and schema probe

[TEST VERIFIED] The CLI imports and fresh database initialization produced 147 registered handlers, 139 visible catalogue entries and 72 table names including FTS5 auxiliary tables and sqlite_sequence. The main schema was 12. extension_schema and op_schema each held 1. The following reduced probe reproduces the queries.

```powershell
@'
import os, tempfile
with tempfile.TemporaryDirectory() as root:
    os.environ["PASCAL_DATA_DIR"] = root
    from pascal import cli, engine, store
    store.initialize()
    print(len(engine.REGISTRY), len(engine.catalog()))
    with store.db() as c:
        for sql in ("PRAGMA user_version", "select * from extension_schema", "select * from op_schema",
                    "select count(*) from sqlite_master where type='table'"):
            print(c.execute(sql).fetchone()[0])
'@ | & $buildPython -
```


## Release inspection

[TEST VERIFIED] SHA-256 computed over local release, generated and publication files using Python hashlib.file_digest and compared to the manifest. All nine comparisons matched. [23 Build Packaging And Release](23-BUILD-PACKAGING-AND-RELEASE.md) shows the exact results. PowerShell reproduction below. This does not compare a newly rebuilt application with source.

```powershell
Get-AuthenticodeSignature .\dist\Phase-15-16\PASCAL-Setup-Windows-x64.exe
$manifest = Get-Content .\website\release.json -Raw | ConvertFrom-Json
foreach ($item in ($manifest.platforms[0].packages + $manifest.extras)) {
  foreach ($dir in @($manifest.distribution,'website/dist/downloads','website/publish/downloads')) {
    $hash = Get-FileHash -LiteralPath (Join-Path $dir $item.file) -Algorithm SHA256
    [pscustomobject]@{ File=$item.file; Location=$dir; Match=($hash.Hash -eq $item.sha256) }
  }
}
```


## Limits and high-risk maintenance points

[UNVERIFIED] This pass did not run full discovery, desktop browser or native smokes, installation, upgrade, uninstallation, a clean second computer, an external model, actual PostgreSQL/Durable services, physical remote machines, a Linux worker, cloud providers or live website verification. Historical results appear in appendix F. Package hashes cannot establish desktop source parity. Windows 10, varied security policies and new environments need qualification. No new release is implied.

[UNKNOWN] Desktop commit ancestry, private development conversations outside the supplied status, exact individual authorship, undocumented alternatives and unused paths reachable only through dynamic commands cannot be recovered here.

[INFERRED] Treat permission dispatch, migration ordering, credential scoping and the direct desktop management branches as high-impact changes. The global decorator registry and lazy imports complicate cold starts. SQL and scope names differ among table families. Profile keys, vault secrets and external data require separate recovery. Legacy sequences and Studio coexist. Separate packaging targets and version pins can drift. Address these through targeted tests before considering refactoring.

## Counting boundaries


| Measure | Count |
|---|---|
| First-party source and test paths | 175 |
| All first-party text inputs including those sources | 262 |
| Adjacent service files inspected separately | 22 |
| Runnable entries, helpers, browser modules and recipes | 100 |
| Test-area files | 52 |
| Command entries in appendix B | 85 |
| Major systems A–Q | 17 |
| Decision entries | 26 |
| Bridge operation literals | 54 |
| Built-in registered IDs | 147 |
| Python class, function and method declarations outside tests | 1054 |
| Named JS declarations detected | 437 |
| Listener or timer lines | 130 |
| Separate Durable route decorators | 32 |
| Mermaid files | 21 |
| Interview questions with follow-ups | 53 |
| Runbook scenarios | 29 |
| Markdown documents including index | 46 |


[SOURCE VERIFIED] Files counted once by path within each measure. Script and source totals overlap. Source extensions — .cjs, .css, .html, .iss, .js, .mjs, .py, .service, .spec, .svg. Generated copies, binary assets, frozen dependencies, build caches, external service files and historical text records are outside the first-party source count. The static indexes record declarations and references, not runtime coverage. API categories overlap and must not be added together. Script count includes host-loaded scripts and imported test helpers separately from standalone commands. No vendor code was treated as first-party work.


## First CLI exercise reproduced

[TEST VERIFIED] In a separate temporary study profile, the source CLI returned the SHA-256 below. The metadata query also reported hash.text as Hash generator. This verifies a real local CLI handler under the prepared interpreter. [pascal/toolkit.py L185](../../pascal/toolkit.py#L185) [pascal/cli.py L427](../../pascal/cli.py#L427).

```powershell
& $buildPython -B -m pascal run hash.text --text PASCAL
& $buildPython -B -m pascal tools describe hash.text
```

```text
541c11e447ad7beaf176d3223ca61f4f9d547b78bd0cec8b6edb590f6721d646
```


[INFERRED] The static references identify text and line ranges, not a proof that every dynamic branch or command executes. Diagram source was checked structurally. Graphical rendering and external URLs were not tested. When moving the handbook separately, preserve the project tree for relative source references. The adjacent Durable checkout is an optional source of links.


## Documentation verification

[TEST VERIFIED] A local document check located every filename requested in the handover tree. It checked the generated Markdown link targets, line ranges, paired fences, sequence-diagram structure and embedded diagram copies. The original 262 first-party text inputs and 22 adjacent service files still matched their captured text. This is a text comparison within the inventory. It is not a Git diff or a binary release rebuild.

[INFERRED] To check the basic counts offline from the source root, use the following read-only PowerShell commands.


```powershell
$handbook = 'docs\engineering-handbook'
(Get-ChildItem -LiteralPath $handbook -Recurse -File -Filter '*.md').Count
(Get-ChildItem -LiteralPath $handbook -Recurse -File -Filter '*.mmd').Count
Select-String -Path "$handbook\*.md" -Pattern '^## Walkthrough ' | Measure-Object
```

---

[Handbook](README.md) · [Previous](32-API-AND-COMPONENT-REFERENCE.md) · [Next](appendices/A-ALL-SCRIPTS.md)
