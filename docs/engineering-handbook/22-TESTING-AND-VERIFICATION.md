# 22 Testing and Verification

[Handbook](README.md) · [Previous](21-COMMAND-AND-SCRIPT-REFERENCE.md) · [Next](23-BUILD-PACKAGING-AND-RELEASE.md)

[SOURCE VERIFIED] The inventory below covers 52 test-area Python files, with 361 statically named test methods. Source counts do not prove discovery or success. Keyword labels identify possible paths, not a guarantee a branch runs. See [33 Verification And Limitations](33-VERIFICATION-AND-LIMITATIONS.md) for the fresh transcript and [F Historical Test Results](appendices/F-HISTORICAL-TEST-RESULTS.md) for historical suites. Full discovery is `python -m unittest discover -s tests -v`. Smoke harnesses are separate. For direct scripts first set `$env:PYTHONPATH = (Get-Location).Path` and select a study profile. Use a disposable Windows account for vault, native and installer checks. See [A All Scripts](appendices/A-ALL-SCRIPTS.md) for parameter declarations and prerequisites.


### [tests/agent_smoke.py](../../tests/agent_smoke.py)

[SOURCE VERIFIED] Shared source-browser and native WebView2 agent checks, on disposable data. · browser, native packaging.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py)

[SOURCE VERIFIED] Drive the actual UI with a synthetic loopback model. No paid requests. · doubles or patched branches, disposable filesystem, SQLite/profile, browser, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/ai_engineering_smoke.py --browser "$browser"
```

—


### [tests/ai_project_smoke.py](../../tests/ai_project_smoke.py)

[SOURCE VERIFIED] End to end packaged CLI and Python sample, with the direct reviewer in isolated state. · disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/ai_project_smoke.py
```

—


### [tests/contrast_smoke.py](../../tests/contrast_smoke.py)

[SOURCE VERIFIED] Measure opaque foreground/background pairs in the actual Chrome desktop. · disposable filesystem, SQLite/profile, browser.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/contrast_smoke.py --browser "$browser"
```

—


### [tests/desktop_smoke.py](../../tests/desktop_smoke.py)

[SOURCE VERIFIED] Exercise the real desktop frontend using an installed Chromium browser. · doubles or patched branches, disposable filesystem, SQLite/profile, browser.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/development_distribution_smoke.py](../../tests/development_distribution_smoke.py)

[SOURCE VERIFIED] Verify schema 9 rollback, old evidence, and real extracted workstation tools. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/development_distribution_smoke.py --previous "$previous" --current "$current"
```

—


### [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py)

[SOURCE VERIFIED] Load the staged offline editor, exercise the language extensions and document operations. · browser.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/development_editor_smoke.py --browser "$browser" --assets "$assets"
```

—


### [tests/development_smoke.py](../../tests/development_smoke.py)

[SOURCE VERIFIED] Shared real Chromium and native WebView2 project editing checks. · doubles or patched branches, SQLite/profile, browser, native packaging, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py)

[SOURCE VERIFIED] Optional Windows toolchain qualification with a disposable offline wheelhouse. · doubles or patched branches.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/development_toolchain_smoke.py
```

—


### [tests/extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py)

[SOURCE VERIFIED] Exercise a Phase 11.1 database and approved plugin tools in the released ZIP. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/extension_distribution_smoke.py
```

—


### [tests/extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py)

[SOURCE VERIFIED] Qualify the public SDK, declarative examples and the packaged execution bridge. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, conditional live path.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/extension_sdk_smoke.py
```

—


### [tests/extension_smoke.py](../../tests/extension_smoke.py)

[SOURCE VERIFIED] Exercise the data-only plugin UI and signed approvals in a disposable profile. · disposable filesystem, SQLite/profile, browser.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/extension_smoke.py "$browser"
```

—


### [tests/infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py)

[SOURCE VERIFIED] Compare the complete schema 10 snapshot with a twice-launched portable schema 12 CLI. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/infrastructure_distribution_smoke.py --previous "$previous" --current "$current"
```

—


### [tests/infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py)

[SOURCE VERIFIED] Run the real SSH/SFTP protocol on loopback and exercise AWS serializers offline. · doubles or patched branches, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/infrastructure_protocol_smoke.py
```

—


### [tests/infrastructure_smoke.py](../../tests/infrastructure_smoke.py)

[SOURCE VERIFIED] Shared Chrome and native WebView2 checks against isolated project data. · doubles or patched branches, browser, native packaging.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/interface_smoke.py](../../tests/interface_smoke.py)

[SOURCE VERIFIED] Exercise interface changes in a disposable desktop through its visible controls. · doubles or patched branches, disposable filesystem, SQLite/profile, browser.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/interface_smoke.py --browser "$browser"
```

—


### [tests/knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py)

[SOURCE VERIFIED] Independent crash and restart qualification with a disposable Git project. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/knowledge_recovery_smoke.py
```

—


### [tests/knowledge_smoke.py](../../tests/knowledge_smoke.py)

[SOURCE VERIFIED] Shared checks for the source browser and packaged WebView2. · disposable filesystem, SQLite/profile, browser, native packaging, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py)

[SOURCE VERIFIED] Optional cross-release qualification using two real portable distributions. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/lab_upgrade_smoke.py --previous "$previous" --current "$current"
```

—


### [tests/laboratory_smoke.py](../../tests/laboratory_smoke.py)

[SOURCE VERIFIED] Exercise the real lab tab using either Chrome or packaged WebView2. · browser, native packaging, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/legacy_schema.py](../../tests/legacy_schema.py)

[SOURCE VERIFIED] Reconstruct pre-knowledge migration fixtures in disposable test databases. · doubles or patched branches.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_knowledge.py -v
```

—


### [tests/machine_smoke.py](../../tests/machine_smoke.py)

[SOURCE VERIFIED] Real outbound worker controlled from the workstation browser or WebView2. · doubles or patched branches, disposable filesystem, browser, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/operations_smoke.py](../../tests/operations_smoke.py)

[SOURCE VERIFIED] Browser and packaged WebView2 checks against an isolated live project. · disposable filesystem, SQLite/profile, browser, native packaging.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/operations_smoke.py --browser "$browser"
```

—


### [tests/operations_upgrade.py](../../tests/operations_upgrade.py)

[SOURCE VERIFIED] Upgrade a disposable profile created by the preserved Phase 14 packaged CLI. · disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/operations_upgrade.py
```

—


### [tests/presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py)

[SOURCE VERIFIED] Open a populated Phase 12 profile with the new CLI and desktop services. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/presentation_distribution_smoke.py
```

—


### [tests/security_distribution_smoke.py](../../tests/security_distribution_smoke.py)

[SOURCE VERIFIED] Cross-release preservation and extracted CLI checks with disposable profiles only. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, conditional live path.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/security_distribution_smoke.py --previous "$previous" --current "$current"
```

—


### [tests/security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py)

[SOURCE VERIFIED] Open a previous application record and verify approved reports in the actual portable CLI. · doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/security_review_distribution_smoke.py
```

—


### [tests/security_review_smoke.py](../../tests/security_review_smoke.py)

[SOURCE VERIFIED] Review a declared configuration, record a decision and export without probing a target. · doubles or patched branches, disposable filesystem, SQLite/profile, browser.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/security_review_smoke.py --browser "$browser"
```

—


### [tests/security_smoke.py](../../tests/security_smoke.py)

[SOURCE VERIFIED] Same Security Laboratory controls in Chrome and packaged Windows WebView2. · browser, native packaging.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/studio_durable_smoke.py](../../tests/studio_durable_smoke.py)

[SOURCE VERIFIED] Test harness for a disposable PostgreSQL cluster and the real Durable checkout. · doubles or patched branches, disposable filesystem, SQLite/profile, browser, native packaging, subprocess, loopback, external backend harness.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/studio_durable_smoke.py "$durablePython"
```

—


### [tests/studio_smoke.py](../../tests/studio_smoke.py)

[SOURCE VERIFIED] Browser and packaged WebView2 checks using a loopback model fixture. · doubles or patched branches, browser, native packaging, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```

—


### [tests/test_agents.py](../../tests/test_agents.py)

[SOURCE VERIFIED] Exercise the real scheduler, registry, signed reviews and SQLite in disposable workspaces. · doubles or patched branches, disposable filesystem, SQLite/profile, loopback, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_agents.py -v
```

[tests/test_agents.py L135](../../tests/test_agents.py#L135) `test_registry_version_restart_and_disabled`, [tests/test_agents.py L171](../../tests/test_agents.py#L171) `test_invalid_configuration_and_import_authority`, [tests/test_agents.py L208](../../tests/test_agents.py#L208) `test_parallel_assignment_and_dependent_review`, [tests/test_agents.py L239](../../tests/test_agents.py#L239) `test_planner_real_tools_and_cli_scope`, [tests/test_agents.py L250](../../tests/test_agents.py#L250) `test_graph_validation_no_partial_plan`, [tests/test_agents.py L260](../../tests/test_agents.py#L260) `test_manual_pause_resume_and_cancel_waiting_task`, [tests/test_agents.py L275](../../tests/test_agents.py#L275) `test_failure_blocks_then_reassign_retries`, [tests/test_agents.py L291](../../tests/test_agents.py#L291) `test_context_cannot_switch_profiles_or_approve`, [tests/test_agents.py L313](../../tests/test_agents.py#L313) `test_global_and_project_access_intersect_and_do_not_leak`, [tests/test_agents.py L342](../../tests/test_agents.py#L342) `test_signed_review_rejection_exact_caller_and_redaction`, [tests/test_agents.py L373](../../tests/test_agents.py#L373) `test_expiry_and_revocation`, [tests/test_agents.py L388](../../tests/test_agents.py#L388) `test_reviewed_edit_with_loopback_provider_and_safe_handoff`, [tests/test_agents.py L453](../../tests/test_agents.py#L453) `test_model_fallback_preserves_context_and_reports_selection`, [tests/test_agents.py L480](../../tests/test_agents.py#L480) `test_provider_timeout_malformed_unavailable_and_rejected`, [tests/test_agents.py L498](../../tests/test_agents.py#L498) `test_context_handoff_conflict_resolution_and_no_model_tool_injection`, [tests/test_agents.py L531](../../tests/test_agents.py#L531) `test_clarification_and_review_requests`, [tests/test_agents.py L551](../../tests/test_agents.py#L551) `test_global_policy_and_project_credential_namespace`, [tests/test_agents.py L584](../../tests/test_agents.py#L584) `test_test_suite_requires_every_nested_grant_and_records_negative_results`, [tests/test_agents.py L605](../../tests/test_agents.py#L605) `test_live_cancellation_and_timeout`, [tests/test_agents.py L628](../../tests/test_agents.py#L628) `test_pending_shutdown_and_restart`, [tests/test_agents.py L640](../../tests/test_agents.py#L640) `test_interrupted_restart_preserves_identity_blocks_uncertain_retry`, [tests/test_agents.py L667](../../tests/test_agents.py#L667) `test_paused_review_rejects_transfers_and_wrong_resources`, [tests/test_agents.py L714](../../tests/test_agents.py#L714) `test_active_project_objective_and_scope_switch`, [tests/test_agents.py L729](../../tests/test_agents.py#L729) `test_registry_grants_and_version_change_before_start`, [tests/test_agents.py L738](../../tests/test_agents.py#L738) `test_minimal_tool_test_never_sends_context_or_modifies_files`, [tests/test_agents.py L760](../../tests/test_agents.py#L760) `test_reviewed_edit_rejects_stale_content_and_prevents_duplicate_operation`, [tests/test_agents.py L789](../../tests/test_agents.py#L789) `test_interrupted_unclaimed_work_requires_user_resume`, [tests/test_agents.py L801](../../tests/test_agents.py#L801) `test_migration4_rollback_and_preservation`


### [tests/test_development.py](../../tests/test_development.py)

[SOURCE VERIFIED] Development Workbench integration through genuine project sessions and reviewed actions. · doubles or patched branches, SQLite/profile, subprocess, loopback, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_development.py -v
```

[tests/test_development.py L77](../../tests/test_development.py#L77) `test_schema_nine_rollback_and_upgrade`, [tests/test_development.py L98](../../tests/test_development.py#L98) `test_languages_diagnostics_tree_search`, [tests/test_development.py L123](../../tests/test_development.py#L123) `test_create_rename_delete_confirmed_only`, [tests/test_development.py L135](../../tests/test_development.py#L135) `test_atomic_encoding_diff_and_stale_review`, [tests/test_development.py L153](../../tests/test_development.py#L153) `test_protected_nested_project_and_machine_boundary`, [tests/test_development.py L182](../../tests/test_development.py#L182) `test_toolchain_selection_version_and_stale_profile`, [tests/test_development.py L195](../../tests/test_development.py#L195) `test_python_venv_real_offline_inspection_and_removal`, [tests/test_development.py L214](../../tests/test_development.py#L214) `test_python_tests_success_failure_and_comparison`, [tests/test_development.py L241](../../tests/test_development.py#L241) `test_changed_build_input_invalidates_approval`, [tests/test_development.py L250](../../tests/test_development.py#L250) `test_actual_node_tap_and_pnpm_build`, [tests/test_development.py L271](../../tests/test_development.py#L271) `test_real_project_typescript_compilation`, [tests/test_development.py L289](../../tests/test_development.py#L289) `test_cancel_running_build_and_deadline`, [tests/test_development.py L361](../../tests/test_development.py#L361) `test_debug_real_python`, [tests/test_development.py L365](../../tests/test_development.py#L365) `test_debug_real_node`, [tests/test_development.py L368](../../tests/test_development.py#L368) `test_pause_watches_and_termination`, [tests/test_development.py L386](../../tests/test_development.py#L386) `test_http_verbs_variables_history_and_headers`, [tests/test_development.py L423](../../tests/test_development.py#L423) `test_openapi_yaml_and_token_echo_scrub`, [tests/test_development.py L450](../../tests/test_development.py#L450) `test_sqlite_schema_write_read_only_and_redaction`, [tests/test_development.py L489](../../tests/test_development.py#L489) `test_server_drivers_tls_transactions_and_vault_contracts`, [tests/test_development.py L540](../../tests/test_development.py#L540) `test_actual_git_changes_branch_stash_and_history`, [tests/test_development.py L570](../../tests/test_development.py#L570) `test_github_account_and_reviews_fixture`, [tests/test_development.py L597](../../tests/test_development.py#L597) `test_agent_selection_explicit_grant_and_bounds`, [tests/test_development.py L618](../../tests/test_development.py#L618) `test_dev_results_redact_known_credentials_and_no_raw_history`, [tests/test_development.py L627](../../tests/test_development.py#L627) `test_runner_fixtures_and_compiler_diagnostics`, [tests/test_development.py L640](../../tests/test_development.py#L640) `test_task_profile_reload_and_removal`, [tests/test_development.py L659](../../tests/test_development.py#L659) `test_long_line_filter_preserves_credential_detection`, [tests/test_development.py L672](../../tests/test_development.py#L672) `test_build_output_limits_and_project_environment`, [tests/test_development.py L681](../../tests/test_development.py#L681) `test_local_only_and_inactive_worker_boundary`, [tests/test_development.py L695](../../tests/test_development.py#L695) `test_reviewed_github_transfer_fixture_no_token_in_argv`


### [tests/test_execution_contract.py](../../tests/test_execution_contract.py)

[SOURCE VERIFIED] Verify test execution contract behavior · doubles or patched branches, disposable filesystem, SQLite/profile.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_execution_contract.py -v
```

[tests/test_execution_contract.py L26](../../tests/test_execution_contract.py#L26) `test_legacy_migration_is_concurrent_and_preserves_records`, [tests/test_execution_contract.py L63](../../tests/test_execution_contract.py#L63) `test_future_schema_is_rejected`, [tests/test_execution_contract.py L71](../../tests/test_execution_contract.py#L71) `test_entry_point_parity_and_workflow_correlation`, [tests/test_execution_contract.py L92](../../tests/test_execution_contract.py#L92) `test_stable_errors_and_payload_redaction`, [tests/test_execution_contract.py L127](../../tests/test_execution_contract.py#L127) `test_history_failure_preserves_result_and_primary_error`


### [tests/test_extensions.py](../../tests/test_extensions.py)

[SOURCE VERIFIED] SDK, host and approval regressions. All data and private keys are disposable. · doubles or patched branches, SQLite/profile, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_extensions.py -v
```

[tests/test_extensions.py L89](../../tests/test_extensions.py#L89) `test_upgrade_and_rollback_preserve_data`, [tests/test_extensions.py L119](../../tests/test_extensions.py#L119) `test_bad_manifest_and_unauthorized_registration`, [tests/test_extensions.py L136](../../tests/test_extensions.py#L136) `test_package_limits_and_references`, [tests/test_extensions.py L155](../../tests/test_extensions.py#L155) `test_review_is_one_use_and_inventory_bound`, [tests/test_extensions.py L169](../../tests/test_extensions.py#L169) `test_install_grants_log_revoke_and_retained_data`, [tests/test_extensions.py L196](../../tests/test_extensions.py#L196) `test_config_update_rollback_and_repair`, [tests/test_extensions.py L221](../../tests/test_extensions.py#L221) `test_dependency_bounds_missing_cycles_and_removal`, [tests/test_extensions.py L247](../../tests/test_extensions.py#L247) `test_signature_pin_and_content_tampering`, [tests/test_extensions.py L262](../../tests/test_extensions.py#L262) `test_compatibility_and_expired_grants`, [tests/test_extensions.py L274](../../tests/test_extensions.py#L274) `test_local_repository_and_direct_import`, [tests/test_extensions.py L289](../../tests/test_extensions.py#L289) `test_github_repository_route_and_network_denial`, [tests/test_extensions.py L309](../../tests/test_extensions.py#L309) `test_project_file_and_scope_enforcement`, [tests/test_extensions.py L328](../../tests/test_extensions.py#L328) `test_machine_permission_and_denied_remote_target`, [tests/test_extensions.py L344](../../tests/test_extensions.py#L344) `test_vault_origin_and_no_secret_in_exports`, [tests/test_extensions.py L379](../../tests/test_extensions.py#L379) `test_adapter_discovery_chat_and_revoke`, [tests/test_extensions.py L408](../../tests/test_extensions.py#L408) `test_agent_grants_and_supervised_execution`, [tests/test_extensions.py L424](../../tests/test_extensions.py#L424) `test_studio_node_and_timer_withdrawal`, [tests/test_extensions.py L450](../../tests/test_extensions.py#L450) `test_sdk_examples_and_workspace_panels`, [tests/test_extensions.py L472](../../tests/test_extensions.py#L472) `test_isolated_workbench_and_errors`, [tests/test_extensions.py L481](../../tests/test_extensions.py#L481) `test_broker_requires_engine_and_current_approval`, [tests/test_extensions.py L498](../../tests/test_extensions.py#L498) `test_release_data_export_backup_restore`, [tests/test_extensions.py L512](../../tests/test_extensions.py#L512) `test_knowledge_search_and_system_boundary`, [tests/test_extensions.py L521](../../tests/test_extensions.py#L521) `test_development_and_infrastructure_grants`, [tests/test_extensions.py L540](../../tests/test_extensions.py#L540) `test_workbench_trace_and_state_tamper`


### [tests/test_infrastructure.py](../../tests/test_infrastructure.py)

[SOURCE VERIFIED] Infrastructure operations through the desktop dispatcher and real signed reviews. · doubles or patched branches, SQLite/profile, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_infrastructure.py -v
```

[tests/test_infrastructure.py L81](../../tests/test_infrastructure.py#L81) `test_docker_network_and_volume_inventory`, [tests/test_infrastructure.py L101](../../tests/test_infrastructure.py#L101) `test_sftp_project_file_fixture`, [tests/test_infrastructure.py L136](../../tests/test_infrastructure.py#L136) `test_stale_editor_and_expired_plan`, [tests/test_infrastructure.py L151](../../tests/test_infrastructure.py#L151) `test_recreated_profile_rejects_old_generation`, [tests/test_infrastructure.py L158](../../tests/test_infrastructure.py#L158) `test_aws_metadata_owner_and_logs`, [tests/test_infrastructure.py L191](../../tests/test_infrastructure.py#L191) `test_real_kubeconfig_fixture_and_services`, [tests/test_infrastructure.py L203](../../tests/test_infrastructure.py#L203) `test_kube_scale_subresource_and_generation`, [tests/test_infrastructure.py L215](../../tests/test_infrastructure.py#L215) `test_schema_ten_fault_rollback`, [tests/test_infrastructure.py L243](../../tests/test_infrastructure.py#L243) `test_workstation_dashboard_real_samples`, [tests/test_infrastructure.py L259](../../tests/test_infrastructure.py#L259) `test_configuration_diff_history_and_replay`, [tests/test_infrastructure.py L280](../../tests/test_infrastructure.py#L280) `test_stale_plan_and_modified_file`, [tests/test_infrastructure.py L289](../../tests/test_infrastructure.py#L289) `test_secret_input_and_invalid_config`, [tests/test_infrastructure.py L307](../../tests/test_infrastructure.py#L307) `test_logs_redaction_history_and_machine_isolation`, [tests/test_infrastructure.py L323](../../tests/test_infrastructure.py#L323) `test_publish_summary_only`, [tests/test_infrastructure.py L342](../../tests/test_infrastructure.py#L342) `test_supervised_evidence_only`, [tests/test_infrastructure.py L358](../../tests/test_infrastructure.py#L358) `test_worker_boundary`, [tests/test_infrastructure.py L371](../../tests/test_infrastructure.py#L371) `test_sqlite_health_schema_and_backup`, [tests/test_infrastructure.py L388](../../tests/test_infrastructure.py#L388) `test_remote_database_read_only_fixtures`, [tests/test_infrastructure.py L455](../../tests/test_infrastructure.py#L455) `test_container_change_and_reviewed_rollback`, [tests/test_infrastructure.py L466](../../tests/test_infrastructure.py#L466) `test_docker_preflight_drift`, [tests/test_infrastructure.py L476](../../tests/test_infrastructure.py#L476) `test_volume_in_use_protected`, [tests/test_infrastructure.py L482](../../tests/test_infrastructure.py#L482) `test_image_layers_and_authorized_build`, [tests/test_infrastructure.py L493](../../tests/test_infrastructure.py#L493) `test_compose_isolated_project`, [tests/test_infrastructure.py L567](../../tests/test_infrastructure.py#L567) `test_kube_context_workload_and_secret_projection`, [tests/test_infrastructure.py L576](../../tests/test_infrastructure.py#L576) `test_manifest_diff_namespace_drift_and_rollout`, [tests/test_infrastructure.py L608](../../tests/test_infrastructure.py#L608) `test_cloud_sts_account_boundary_and_credentials`, [tests/test_infrastructure.py L640](../../tests/test_infrastructure.py#L640) `test_sdk_models_no_network`, [tests/test_infrastructure.py L651](../../tests/test_infrastructure.py#L651) `test_aws_tag_requires_review_and_dry_run`, [tests/test_infrastructure.py L673](../../tests/test_infrastructure.py#L673) `test_ssh_loopback_pin_authentication_and_revocation`, [tests/test_infrastructure.py L722](../../tests/test_infrastructure.py#L722) `test_network_policy_and_profile_bound_approval`, [tests/test_infrastructure.py L740](../../tests/test_infrastructure.py#L740) `test_timeout_and_cancellation_distinguished`, [tests/test_infrastructure.py L755](../../tests/test_infrastructure.py#L755) `test_uncertain_apply_is_consumed`


### [tests/test_knowledge.py](../../tests/test_knowledge.py)

[SOURCE VERIFIED] Phase 5 integration contracts with disposable databases and deterministic providers. · doubles or patched branches, SQLite/profile, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_knowledge.py -v
```

[tests/test_knowledge.py L129](../../tests/test_knowledge.py#L129) `test_persist_rename_and_delete`, [tests/test_knowledge.py L147](../../tests/test_knowledge.py#L147) `test_discovery_formats_and_anchors`, [tests/test_knowledge.py L180](../../tests/test_knowledge.py#L180) `test_bounded_chunks_exact_phrase_filters_and_audit`, [tests/test_knowledge.py L201](../../tests/test_knowledge.py#L201) `test_duplicate_detection_and_incremental_changes`, [tests/test_knowledge.py L216](../../tests/test_knowledge.py#L216) `test_failure_outdated_and_retry`, [tests/test_knowledge.py L230](../../tests/test_knowledge.py#L230) `test_git_boundary_hidden_and_exclusions`, [tests/test_knowledge.py L262](../../tests/test_knowledge.py#L262) `test_credentials_never_reach_index_or_history`, [tests/test_knowledge.py L298](../../tests/test_knowledge.py#L298) `test_web_robots_no_redirect_no_private_host`, [tests/test_knowledge.py L326](../../tests/test_knowledge.py#L326) `test_web_review_approved_single_page`, [tests/test_knowledge.py L339](../../tests/test_knowledge.py#L339) `test_scheduled_pause_resume_and_manual_only`, [tests/test_knowledge.py L354](../../tests/test_knowledge.py#L354) `test_cancellation_does_not_publish`, [tests/test_knowledge.py L379](../../tests/test_knowledge.py#L379) `test_interrupted_publish_recovery`, [tests/test_knowledge.py L392](../../tests/test_knowledge.py#L392) `test_project_boundaries_global_sharing_and_revocation`, [tests/test_knowledge.py L429](../../tests/test_knowledge.py#L429) `test_memory_history_edit_conflict_disable_forget`, [tests/test_knowledge.py L454](../../tests/test_knowledge.py#L454) `test_expiry_and_persistent_memory`, [tests/test_knowledge.py L469](../../tests/test_knowledge.py#L469) `test_agent_grants_project_agent_memory_and_private_collection`, [tests/test_knowledge.py L493](../../tests/test_knowledge.py#L493) `test_model_context_revocation_during_review`, [tests/test_knowledge.py L508](../../tests/test_knowledge.py#L508) `test_context_lesson_approval_and_dependency_boundary`, [tests/test_knowledge.py L549](../../tests/test_knowledge.py#L549) `test_primary_no_results_no_provider_request`, [tests/test_knowledge.py L559](../../tests/test_knowledge.py#L559) `test_delegation_and_unconfigured_semantic`, [tests/test_knowledge.py L608](../../tests/test_knowledge.py#L608) `test_embedding_transport_hybrid_ranking_and_cascade`, [tests/test_knowledge.py L632](../../tests/test_knowledge.py#L632) `test_embedding_failure_keeps_old_space_usable`, [tests/test_knowledge.py L652](../../tests/test_knowledge.py#L652) `test_revocation_before_collecting_desktop_results`, [tests/test_knowledge.py L662](../../tests/test_knowledge.py#L662) `test_vacuum_preserves_full_text_mapping`, [tests/test_knowledge.py L671](../../tests/test_knowledge.py#L671) `test_schema_5_atomic_rollback_and_replay`


### [tests/test_laboratory.py](../../tests/test_laboratory.py)

[SOURCE VERIFIED] Laboratory contracts. Real local dispatch, isolated storage and fixed protocol fixtures. · doubles or patched branches, SQLite/profile, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_laboratory.py -v
```

[tests/test_laboratory.py L105](../../tests/test_laboratory.py#L105) `test_ip_ranges_and_live_interfaces`, [tests/test_laboratory.py L126](../../tests/test_laboratory.py#L126) `test_interface_change_samples`, [tests/test_laboratory.py L139](../../tests/test_laboratory.py#L139) `test_dns_comparison_ptr_and_failure`, [tests/test_laboratory.py L165](../../tests/test_laboratory.py#L165) `test_socket_monitor_local_listener_and_filter`, [tests/test_laboratory.py L179](../../tests/test_laboratory.py#L179) `test_passive_neighbors_and_topology`, [tests/test_laboratory.py L234](../../tests/test_laboratory.py#L234) `test_windows_route_and_wifi_parsers`, [tests/test_laboratory.py L259](../../tests/test_laboratory.py#L259) `test_headers_only_capture_and_pcap`, [tests/test_laboratory.py L279](../../tests/test_laboratory.py#L279) `test_capture_control_session_pause_stop_and_os_denial`, [tests/test_laboratory.py L302](../../tests/test_laboratory.py#L302) `test_http_review_binding_replay_and_redaction`, [tests/test_laboratory.py L341](../../tests/test_laboratory.py#L341) `test_http_methods_download_limit_and_timeout`, [tests/test_laboratory.py L357](../../tests/test_laboratory.py#L357) `test_live_tls_loopback_and_untrusted_issuer`, [tests/test_laboratory.py L374](../../tests/test_laboratory.py#L374) `test_live_interface_sample_visibility`, [tests/test_laboratory.py L384](../../tests/test_laboratory.py#L384) `test_tls_negotiated_and_mismatch`, [tests/test_laboratory.py L406](../../tests/test_laboratory.py#L406) `test_latency_bounds_and_loss`, [tests/test_laboratory.py L419](../../tests/test_laboratory.py#L419) `test_bad_input_and_resource_limits`, [tests/test_laboratory.py L440](../../tests/test_laboratory.py#L440) `test_current_policy_and_automation_denials`, [tests/test_laboratory.py L459](../../tests/test_laboratory.py#L459) `test_async_cancellation_and_deadline`, [tests/test_laboratory.py L471](../../tests/test_laboratory.py#L471) `test_scope_and_history_opt_out`, [tests/test_laboratory.py L489](../../tests/test_laboratory.py#L489) `test_knowledge_snapshot_search_is_explicit`, [tests/test_laboratory.py L501](../../tests/test_laboratory.py#L501) `test_supervised_network_agent`, [tests/test_laboratory.py L517](../../tests/test_laboratory.py#L517) `test_migration_preserves_worker_and_rollback`


### [tests/test_lifecycle.py](../../tests/test_lifecycle.py)

[SOURCE VERIFIED] Integration checks for local execution, crash recovery and controls. · doubles or patched branches, disposable filesystem, SQLite/profile, subprocess.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_lifecycle.py -v
```

[tests/test_lifecycle.py L83](../../tests/test_lifecycle.py#L83) `test_durable_state_machine_redaction_and_cursor`, [tests/test_lifecycle.py L105](../../tests/test_lifecycle.py#L105) `test_bounded_background_queue_cancel_and_failure_isolation`, [tests/test_lifecycle.py L138](../../tests/test_lifecycle.py#L138) `test_no_more_than_two_concurrent_handlers`, [tests/test_lifecycle.py L162](../../tests/test_lifecycle.py#L162) `test_file_progress_and_partial_copy_cleanup`, [tests/test_lifecycle.py L193](../../tests/test_lifecycle.py#L193) `test_one_slot_workflow_order_and_controls_parity`, [tests/test_lifecycle.py L224](../../tests/test_lifecycle.py#L224) `test_cancellation_propagates_despite_continue`, [tests/test_lifecycle.py L250](../../tests/test_lifecycle.py#L250) `test_timeout_terminates_owned_process_and_records_reason`, [tests/test_lifecycle.py L271](../../tests/test_lifecycle.py#L271) `test_shutdown_stops_jobs_and_cancels_only_owned_review`, [tests/test_lifecycle.py L300](../../tests/test_lifecycle.py#L300) `test_approval_transitions_and_cancellation`, [tests/test_lifecycle.py L323](../../tests/test_lifecycle.py#L323) `test_post_consumption_cancellation_does_not_restore_grant`, [tests/test_lifecycle.py L344](../../tests/test_lifecycle.py#L344) `test_key_is_durable_and_concurrent_duplicate_is_refused`, [tests/test_lifecycle.py L363](../../tests/test_lifecycle.py#L363) `test_retry_limit_backoff_and_manual_binding`, [tests/test_lifecycle.py L394](../../tests/test_lifecycle.py#L394) `test_real_crash_after_effect_requires_reconciliation`, [tests/test_lifecycle.py L442](../../tests/test_lifecycle.py#L442) `test_interrupted_read_is_not_automatically_retried`, [tests/test_lifecycle.py L463](../../tests/test_lifecycle.py#L463) `test_policy_revoked_while_queued_and_live_owner_not_stolen`, [tests/test_lifecycle.py L487](../../tests/test_lifecycle.py#L487) `test_indeterminate_external_failure_never_auto_retries`, [tests/test_lifecycle.py L505](../../tests/test_lifecycle.py#L505) `test_retention_does_not_erase_pending_or_keys`, [tests/test_lifecycle.py L517](../../tests/test_lifecycle.py#L517) `test_untrusted_controls_and_invalid_limits`, [tests/test_lifecycle.py L534](../../tests/test_lifecycle.py#L534) `test_v2_migration_rolls_back_and_preserves_signed_receipts`, [tests/test_lifecycle.py L587](../../tests/test_lifecycle.py#L587) `test_idempotent_approval_handoff_and_replay`, [tests/test_lifecycle.py L605](../../tests/test_lifecycle.py#L605) `test_async_retry_and_result_delivery_are_session_bound`, [tests/test_lifecycle.py L625](../../tests/test_lifecycle.py#L625) `test_cancellation_during_backoff_prevents_retry`, [tests/test_lifecycle.py L638](../../tests/test_lifecycle.py#L638) `test_cli_control_of_running_desktop_job_from_separate_process`


### [tests/test_operations.py](../../tests/test_operations.py)

[SOURCE VERIFIED] Integration scenarios in fresh PASCAL profiles. Only model responses are simulated. · doubles or patched branches, SQLite/profile, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_operations.py -v
```

[tests/test_operations.py L119](../../tests/test_operations.py#L119) `test_A_development_repair`, [tests/test_operations.py L155](../../tests/test_operations.py#L155) `test_B_prompt_version_and_dataset_fixture`, [tests/test_operations.py L189](../../tests/test_operations.py#L189) `test_C_retrieval_ground_truth`, [tests/test_operations.py L227](../../tests/test_operations.py#L227) `test_D_incident_and_approved_recovery`, [tests/test_operations.py L265](../../tests/test_operations.py#L265) `test_E_agent_tool_workflow_and_history`, [tests/test_operations.py L311](../../tests/test_operations.py#L311) `test_stream_and_tool_contract_fixture`, [tests/test_operations.py L329](../../tests/test_operations.py#L329) `test_snapshot_integrity_restore`, [tests/test_operations.py L367](../../tests/test_operations.py#L367) `test_upgrade_backup_rollback`, [tests/test_operations.py L400](../../tests/test_operations.py#L400) `test_database_and_provider_outage`, [tests/test_operations.py L414](../../tests/test_operations.py#L414) `test_revocation_and_bound`, [tests/test_operations.py L431](../../tests/test_operations.py#L431) `test_policy_idempotency_cache_refresh_rollback`, [tests/test_operations.py L450](../../tests/test_operations.py#L450) `test_disconnected_worker_and_plugin_fixture`, [tests/test_operations.py L477](../../tests/test_operations.py#L477) `test_scheduled_backup_and_protected_paths`, [tests/test_operations.py L493](../../tests/test_operations.py#L493) `test_model_comparison_fixture`


### [tests/test_permissions.py](../../tests/test_permissions.py)

[SOURCE VERIFIED] Approval lifecycle tests use temporary data directories and local fixtures only. · doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_permissions.py -v
```

[tests/test_permissions.py L58](../../tests/test_permissions.py#L58) `test_review_is_persistent_and_audited`, [tests/test_permissions.py L96](../../tests/test_permissions.py#L96) `test_invalid_ids_legacy_flags_and_unauthorized_review`, [tests/test_permissions.py L127](../../tests/test_permissions.py#L127) `test_rejected_cancelled_and_stale_review`, [tests/test_permissions.py L141](../../tests/test_permissions.py#L141) `test_arguments_target_version_and_caller_are_bound`, [tests/test_permissions.py L183](../../tests/test_permissions.py#L183) `test_expired_before_review_and_before_dispatch`, [tests/test_permissions.py L200](../../tests/test_permissions.py#L200) `test_permission_revocation_and_policy_revisions`, [tests/test_permissions.py L226](../../tests/test_permissions.py#L226) `test_concurrent_consume_dispatches_once`, [tests/test_permissions.py L244](../../tests/test_permissions.py#L244) `test_replaced_resource_and_post_commit_revocation`, [tests/test_permissions.py L273](../../tests/test_permissions.py#L273) `test_receipt_blocks_restored_signed_approval`, [tests/test_permissions.py L290](../../tests/test_permissions.py#L290) `test_review_cannot_be_performed_from_inside_a_tool`, [tests/test_permissions.py L306](../../tests/test_permissions.py#L306) `test_overwrite_import_binds_old_and_new_document`, [tests/test_permissions.py L321](../../tests/test_permissions.py#L321) `test_ai_approval_is_bound_to_reviewed_workflow_definition`, [tests/test_permissions.py L332](../../tests/test_permissions.py#L332) `test_native_shell_requires_authenticated_decision_and_respects_revocation`, [tests/test_permissions.py L346](../../tests/test_permissions.py#L346) `test_persistence_failure_blocks_handler`, [tests/test_permissions.py L364](../../tests/test_permissions.py#L364) `test_corrupt_and_incomplete_ledger_entries_fail_closed`, [tests/test_permissions.py L383](../../tests/test_permissions.py#L383) `test_handler_failure_and_interruption_do_not_restore_grant`, [tests/test_permissions.py L402](../../tests/test_permissions.py#L402) `test_outcome_write_failure_leaves_single_use_unknown`, [tests/test_permissions.py L416](../../tests/test_permissions.py#L416) `test_http_redaction_and_exact_body_matching`, [tests/test_permissions.py L446](../../tests/test_permissions.py#L446) `test_desktop_terminal_and_automation_boundaries`, [tests/test_permissions.py L481](../../tests/test_permissions.py#L481) `test_protected_files_and_audit_when_history_disabled`, [tests/test_permissions.py L494](../../tests/test_permissions.py#L494) `test_clear_history_leaves_only_the_approval_audit`, [tests/test_permissions.py L502](../../tests/test_permissions.py#L502) `test_native_export_binds_dialog_selection_and_content`, [tests/test_permissions.py L523](../../tests/test_permissions.py#L523) `test_installation_guide_obeys_network_policy`, [tests/test_permissions.py L533](../../tests/test_permissions.py#L533) `test_schedule_correlates_steps_and_cannot_elevate`, [tests/test_permissions.py L554](../../tests/test_permissions.py#L554) `test_restricted_child_cannot_switch_profile`, [tests/test_permissions.py L564](../../tests/test_permissions.py#L564) `test_cloud_request_obeys_network_policy_before_credential_access`, [tests/test_permissions.py L574](../../tests/test_permissions.py#L574) `test_interactive_cli_review_requires_explicit_decision`, [tests/test_permissions.py L592](../../tests/test_permissions.py#L592) `test_cli_noninteractive_pending_and_cross_process_retry`, [tests/test_permissions.py L622](../../tests/test_permissions.py#L622) `test_upgrade_from_phase_one_and_rollback`


### [tests/test_presentation.py](../../tests/test_presentation.py)

[SOURCE VERIFIED] Phase 13 profile and dashboard tests use disposable local databases. · doubles or patched branches, disposable filesystem, SQLite/profile.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_presentation.py -v
```

[tests/test_presentation.py L34](../../tests/test_presentation.py#L34) `test_defaults_are_additive`, [tests/test_presentation.py L61](../../tests/test_presentation.py#L61) `test_invalid_change_is_atomic`, [tests/test_presentation.py L69](../../tests/test_presentation.py#L69) `test_appearance_preserves_policy_and_session`, [tests/test_presentation.py L86](../../tests/test_presentation.py#L86) `test_pins_per_project_and_restart`, [tests/test_presentation.py L99](../../tests/test_presentation.py#L99) `test_pins_cannot_execute_or_inject_actions`, [tests/test_presentation.py L109](../../tests/test_presentation.py#L109) `test_scope_and_availability`, [tests/test_presentation.py L124](../../tests/test_presentation.py#L124) `test_overview_obeys_scope_does_not_leak_inputs`, [tests/test_presentation.py L139](../../tests/test_presentation.py#L139) `test_pending_review_indicator`, [tests/test_presentation.py L155](../../tests/test_presentation.py#L155) `test_sdk_document`


### [tests/test_projects.py](../../tests/test_projects.py)

[SOURCE VERIFIED] Project-scope integration tests with disposable folders and an in-memory vault. · doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_projects.py -v
```

[tests/test_projects.py L60](../../tests/test_projects.py#L60) `test_discovery_is_bounded_and_read_only`, [tests/test_projects.py L85](../../tests/test_projects.py#L85) `test_recent_identity_and_independent_desktops`, [tests/test_projects.py L98](../../tests/test_projects.py#L98) `test_projects_block_traversal_overlap_aliases_and_private_data`, [tests/test_projects.py L128](../../tests/test_projects.py#L128) `test_link_or_junction_escape`, [tests/test_projects.py L155](../../tests/test_projects.py#L155) `test_root_replacement_rejected`, [tests/test_projects.py L162](../../tests/test_projects.py#L162) `test_documents_workflows_and_history_are_scoped`, [tests/test_projects.py L195](../../tests/test_projects.py#L195) `test_grants_do_not_cross_projects_or_override_global`, [tests/test_projects.py L219](../../tests/test_projects.py#L219) `test_policy_revision_invalidates_approval_and_stale_settings`, [tests/test_projects.py L237](../../tests/test_projects.py#L237) `test_read_review_and_delegation_require_explicit_grants`, [tests/test_projects.py L260](../../tests/test_projects.py#L260) `test_private_run_controls_retry_keys_and_terminal`, [tests/test_projects.py L284](../../tests/test_projects.py#L284) `test_background_context_survives_switch_and_stale_ui_cannot_write`, [tests/test_projects.py L319](../../tests/test_projects.py#L319) `test_vault_aliases_are_bound_to_project_and_https_origin`, [tests/test_projects.py L365](../../tests/test_projects.py#L365) `test_cloud_credentials_and_context_do_not_fall_back`, [tests/test_projects.py L394](../../tests/test_projects.py#L394) `test_archive_export_import_and_removal_retain_source`, [tests/test_projects.py L452](../../tests/test_projects.py#L452) `test_engineering_tools_use_registry_and_report_diagnostics`, [tests/test_projects.py L488](../../tests/test_projects.py#L488) `test_git_is_bound_to_associated_repository`, [tests/test_projects.py L507](../../tests/test_projects.py#L507) `test_real_cli_and_gui_share_scoped_files`, [tests/test_projects.py L534](../../tests/test_projects.py#L534) `test_schema_three_rollback_and_global_legacy_approval`, [tests/test_projects.py L600](../../tests/test_projects.py#L600) `test_signed_scope_tampering_is_rejected`, [tests/test_projects.py L618](../../tests/test_projects.py#L618) `test_revoke_before_queued_dispatch`, [tests/test_projects.py L663](../../tests/test_projects.py#L663) `test_project_activity_clear_and_saved_items_do_not_cross_scopes`


### [tests/test_remote.py](../../tests/test_remote.py)

[SOURCE VERIFIED] Schema, real TLS transport, scope and worker lifecycle qualification. · doubles or patched branches, SQLite/profile, subprocess, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_remote.py -v
```

[tests/test_remote.py L107](../../tests/test_remote.py#L107) `test_one_time_invitation_and_duplicate_identity`, [tests/test_remote.py L128](../../tests/test_remote.py#L128) `test_expired_and_withdrawn_invitations`, [tests/test_remote.py L140](../../tests/test_remote.py#L140) `test_mtls_required_wrong_authority_and_hostname`, [tests/test_remote.py L156](../../tests/test_remote.py#L156) `test_impersonation_replay_revocation_and_rotation`, [tests/test_remote.py L177](../../tests/test_remote.py#L177) `test_expired_certificate_and_missing_capability`, [tests/test_remote.py L196](../../tests/test_remote.py#L196) `test_group_ceiling_is_not_a_grant_and_stale_heartbeat`, [tests/test_remote.py L219](../../tests/test_remote.py#L219) `test_valid_cert_cannot_grant_or_request_controller_metadata`, [tests/test_remote.py L226](../../tests/test_remote.py#L226) `test_denied_worker_and_arbitrary_execution`, [tests/test_remote.py L258](../../tests/test_remote.py#L258) `test_signed_envelope_expiry_tamper_replay_and_local_denial`, [tests/test_remote.py L329](../../tests/test_remote.py#L329) `test_no_plaintext_secrets_in_controller_tables`, [tests/test_remote.py L352](../../tests/test_remote.py#L352) `test_approval_binds_machine_resource_and_revision`, [tests/test_remote.py L371](../../tests/test_remote.py#L371) `test_socket_timeouts_and_bounded_frames`, [tests/test_remote.py L381](../../tests/test_remote.py#L381) `test_schema6_rollback_and_data_preservation`, [tests/test_remote.py L497](../../tests/test_remote.py#L497) `test_live_worker_cli_replay_and_workflow`, [tests/test_remote.py L518](../../tests/test_remote.py#L518) `test_live_project_mapping_failure_and_replaced_root`, [tests/test_remote.py L541](../../tests/test_remote.py#L541) `test_live_progress_and_confirmed_cancel`, [tests/test_remote.py L551](../../tests/test_remote.py#L551) `test_controller_process_loss_and_persistent_evidence`, [tests/test_remote.py L590](../../tests/test_remote.py#L590) `test_live_worker_interruption_unknown_and_restart`, [tests/test_remote.py L605](../../tests/test_remote.py#L605) `test_live_listener_restart_and_reconciliation`, [tests/test_remote.py L630](../../tests/test_remote.py#L630) `test_agent_selection_and_supervised_dispatch`, [tests/test_remote.py L652](../../tests/test_remote.py#L652) `test_agent_disconnect_and_no_rerouting`


### [tests/test_security.py](../../tests/test_security.py)

[SOURCE VERIFIED] Phase 8 contracts, disposable profiles, reviewed loopback and deterministic evidence. · doubles or patched branches, SQLite/profile, subprocess, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_security.py -v
```

[tests/test_security.py L77](../../tests/test_security.py#L77) `test_offline_cve_provenance_and_severity`, [tests/test_security.py L96](../../tests/test_security.py#L96) `test_osv_minimum_disclosure_fixture`, [tests/test_security.py L122](../../tests/test_security.py#L122) `test_scoped_web_head_and_approval_replay`, [tests/test_security.py L144](../../tests/test_security.py#L144) `test_web_tls_redirect_cors_fixture`, [tests/test_security.py L167](../../tests/test_security.py#L167) `test_network_evidence_only_and_machine_boundary`, [tests/test_security.py L189](../../tests/test_security.py#L189) `test_static_batch_hashes_signatures_no_execution`, [tests/test_security.py L208](../../tests/test_security.py#L208) `test_pe_import_directory_bounds`, [tests/test_security.py L223](../../tests/test_security.py#L223) `test_approved_selection_replacement_and_limits`, [tests/test_security.py L237](../../tests/test_security.py#L237) `test_forensics_timeline_integrity_and_compare`, [tests/test_security.py L256](../../tests/test_security.py#L256) `test_jwt_local_signature_claims_and_redaction`, [tests/test_security.py L294](../../tests/test_security.py#L294) `test_auth_posture`, [tests/test_security.py L307](../../tests/test_security.py#L307) `test_crypto_mac_checksum_random_encoding`, [tests/test_security.py L343](../../tests/test_security.py#L343) `test_public_key_certificate_and_signature`, [tests/test_security.py L378](../../tests/test_security.py#L378) `test_audit_fixture_hardening_verification`, [tests/test_security.py L402](../../tests/test_security.py#L402) `test_dependency_lock_inventory_and_relationships`, [tests/test_security.py L445](../../tests/test_security.py#L445) `test_manifest_formats_and_malformed_input`, [tests/test_security.py L467](../../tests/test_security.py#L467) `test_decision_compare_and_swap_and_replay`, [tests/test_security.py L486](../../tests/test_security.py#L486) `test_machine_project_isolation_knowledge_and_history`, [tests/test_security.py L519](../../tests/test_security.py#L519) `test_agent_grant_and_action_scope`, [tests/test_security.py L545](../../tests/test_security.py#L545) `test_cancel_deadline_and_concurrent_history`, [tests/test_security.py L571](../../tests/test_security.py#L571) `test_web_per_process_limit_and_network_policy`, [tests/test_security.py L581](../../tests/test_security.py#L581) `test_filters_and_missing_evidence_cannot_establish_resolution`, [tests/test_security.py L594](../../tests/test_security.py#L594) `test_history_clear_scoped_with_preserved_publication_and_removal`, [tests/test_security.py L612](../../tests/test_security.py#L612) `test_manifest_indeterminate_and_baseline_validation`, [tests/test_security.py L629](../../tests/test_security.py#L629) `test_report_integrity_and_ordering`, [tests/test_security.py L642](../../tests/test_security.py#L642) `test_migration_8_rollback_preserves_network_and_worker`


### [tests/test_security_review.py](../../tests/test_security_review.py)

[SOURCE VERIFIED] Existing local reports only. No remote services or project source inspection. · doubles or patched branches, SQLite/profile.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_security_review.py -v
```

[tests/test_security_review.py L46](../../tests/test_security_review.py#L46) `test_review_and_remediation_are_independent`, [tests/test_security_review.py L60](../../tests/test_security_review.py#L60) `test_false_positive_not_marked_fixed`, [tests/test_security_review.py L68](../../tests/test_security_review.py#L68) `test_history_total_and_machine`, [tests/test_security_review.py L75](../../tests/test_security_review.py#L75) `test_approval_replay_and_filter_binding`, [tests/test_security_review.py L86](../../tests/test_security_review.py#L86) `test_stale_snapshot_denied`, [tests/test_security_review.py L93](../../tests/test_security_review.py#L93) `test_redacted_json_with_filtered_decisions`, [tests/test_security_review.py L108](../../tests/test_security_review.py#L108) `test_pdf_real_parser`, [tests/test_security_review.py L123](../../tests/test_security_review.py#L123) `test_empty_filter_and_deduplicated_references`, [tests/test_security_review.py L136](../../tests/test_security_review.py#L136) `test_project_and_operator_boundary`, [tests/test_security_review.py L152](../../tests/test_security_review.py#L152) `test_denies_delegation_and_invalid_request`, [tests/test_security_review.py L165](../../tests/test_security_review.py#L165) `test_native_save_approval_and_create_only`, [tests/test_security_review.py L191](../../tests/test_security_review.py#L191) `test_cancelled_dialog_and_invalid_native_input`, [tests/test_security_review.py L200](../../tests/test_security_review.py#L200) `test_history_off_is_transient`


### [tests/test_studio.py](../../tests/test_studio.py)

[SOURCE VERIFIED] Phase 11 acceptance. All state and provider responses are disposable. · doubles or patched branches, SQLite/profile, loopback, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_studio.py -v
```

[tests/test_studio.py L52](../../tests/test_studio.py#L52) `test_upgrade_11_atomic`, [tests/test_studio.py L75](../../tests/test_studio.py#L75) `test_versions_sealing_and_stale_edit`, [tests/test_studio.py L94](../../tests/test_studio.py#L94) `test_import_and_tool_boundaries`, [tests/test_studio.py L118](../../tests/test_studio.py#L118) `test_transform_script_and_branch`, [tests/test_studio.py L143](../../tests/test_studio.py#L143) `test_parallel_and_parent_runs`, [tests/test_studio.py L156](../../tests/test_studio.py#L156) `test_agent_grant_and_revocation`, [tests/test_studio.py L174](../../tests/test_studio.py#L174) `test_gate_reject_and_retry`, [tests/test_studio.py L184](../../tests/test_studio.py#L184) `test_manual_pause_cancel`, [tests/test_studio.py L195](../../tests/test_studio.py#L195) `test_interrupted_receipt_recovery`, [tests/test_studio.py L208](../../tests/test_studio.py#L208) `test_schedule_and_event`, [tests/test_studio.py L232](../../tests/test_studio.py#L232) `test_protected_project_files`, [tests/test_studio.py L241](../../tests/test_studio.py#L241) `test_reviewed_infrastructure_health`, [tests/test_studio.py L248](../../tests/test_studio.py#L248) `test_development_test_recipe`, [tests/test_studio.py L258](../../tests/test_studio.py#L258) `test_preflight_network_denial`, [tests/test_studio.py L264](../../tests/test_studio.py#L264) `test_durable_example_import_and_publication`, [tests/test_studio.py L278](../../tests/test_studio.py#L278) `test_durable_rejects_unknown_self_and_forward_references`, [tests/test_studio.py L292](../../tests/test_studio.py#L292) `test_durable_preserves_input_selection_across_saved_versions`, [tests/test_studio.py L311](../../tests/test_studio.py#L311) `test_native_validation_and_outage`, [tests/test_studio.py L362](../../tests/test_studio.py#L362) `test_discovery_auth_usage_and_price`, [tests/test_studio.py L403](../../tests/test_studio.py#L403) `test_model_selection_and_paid_fallback_opt_in`, [tests/test_studio.py L431](../../tests/test_studio.py#L431) `test_vault_replacement_revocation_and_project_isolation`, [tests/test_studio.py L457](../../tests/test_studio.py#L457) `test_reject_private_endpoint_and_mixed_dns`, [tests/test_studio.py L487](../../tests/test_studio.py#L487) `test_http_errors_never_save_key_or_echo_body`, [tests/test_studio.py L501](../../tests/test_studio.py#L501) `test_gemini_catalog_and_unsupported_chat`, [tests/test_studio.py L524](../../tests/test_studio.py#L524) `test_generated_invalid_operation_does_not_execute`


### [tests/test_workstation.py](../../tests/test_workstation.py)

[SOURCE VERIFIED] Verify test workstation behavior · doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, loopback, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python -m unittest discover -s tests -p test_workstation.py -v
```

[tests/test_workstation.py L49](../../tests/test_workstation.py#L49) `test_initial_tools_and_encodings`, [tests/test_workstation.py L105](../../tests/test_workstation.py#L105) `test_files_and_sql_permissions`, [tests/test_workstation.py L140](../../tests/test_workstation.py#L140) `test_git_on_disposable_repository`, [tests/test_workstation.py L163](../../tests/test_workstation.py#L163) `test_history_excludes_payloads`, [tests/test_workstation.py L176](../../tests/test_workstation.py#L176) `test_registry_cli_pipeline_and_workflow`, [tests/test_workstation.py L214](../../tests/test_workstation.py#L214) `test_scheduler_claim_and_delete`, [tests/test_workstation.py L227](../../tests/test_workstation.py#L227) `test_plugin_capability_contract`, [tests/test_workstation.py L256](../../tests/test_workstation.py#L256) `test_docker_kubernetes_dependency_adapters`, [tests/test_workstation.py L273](../../tests/test_workstation.py#L273) `test_host_readers`, [tests/test_workstation.py L284](../../tests/test_workstation.py#L284) `test_dependency_install_requires_consent`, [tests/test_workstation.py L308](../../tests/test_workstation.py#L308) `test_dns_tls_using_fixtures`, [tests/test_workstation.py L333](../../tests/test_workstation.py#L333) `test_http_and_model_against_local_service`, [tests/test_workstation.py L390](../../tests/test_workstation.py#L390) `test_ai_saved_workflow_and_recursion_boundary`, [tests/test_workstation.py L402](../../tests/test_workstation.py#L402) `test_cloud_provider_payloads_with_fixtures`, [tests/test_workstation.py L428](../../tests/test_workstation.py#L428) `test_session_isolation`, [tests/test_workstation.py L450](../../tests/test_workstation.py#L450) `test_shell_exit_codes`


### [tests/vault_smoke.py](../../tests/vault_smoke.py)

[SOURCE VERIFIED] Explicit live WinVault qualification. Uses only disposable project identities. · doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/vault_smoke.py
```

—


### [tests/verify_distribution.py](../../tests/verify_distribution.py)

[SOURCE VERIFIED] Check the portable Windows distribution against its ZIP, UI and Python sources. · native packaging.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/verify_distribution.py
```

—


### [tests/windows_package_smoke.py](../../tests/windows_package_smoke.py)

[SOURCE VERIFIED] Verify the packaged Windows CLI, native WebView2 window and interactive PTY. · doubles or patched branches, disposable filesystem, SQLite/profile, browser, native packaging, subprocess, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/windows_package_smoke.py
```

—


### [tests/worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py)

[SOURCE VERIFIED] Run a packaged controller and two independent worker profiles on Windows loopback. · disposable filesystem, SQLite/profile, native packaging, subprocess, loopback.

[INFERRED] Run in the isolated environment described in [A All Scripts](appendices/A-ALL-SCRIPTS.md). The assertions bound the claim. A patched branch cannot establish a live integration. Browser checks alone do not verify installation. Matching names do not establish a new run.

```powershell
python tests/worker_distribution_smoke.py
```

—


## Test design rules

[INFERRED] For a proposed change, pick one passing case, one rejection at the trust boundary, one persistence or restart check and one user-visible assertion. For races use independent consumers and count committed effects. Test a timeout after a side effect separately from validation failure. For migrations begin from an earlier schema, deliberately interrupt a DDL path in a disposable test only, assert rollback and reopen twice. Never point old executables at a live newer database.


## Runtime and assertion matrix

[SOURCE VERIFIED] Unit modules use unittest. Other scripts include shared helpers and directly executed checks. Dependencies and double markers below are static signals. A local server can still be a fixture. Read the assertions before relying on coverage.

| Suite | Harness | Third party imports | Assertion sites | Test double or fixture signals |
|---|---|---|---|---|
| [agent_smoke.py](../../tests/agent_smoke.py) | Playwright | playwright | 16 | browser, native packaging |
| [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py) | Playwright | interface_smoke, playwright, test_operations | 15 | doubles or patched branches, disposable filesystem, SQLite/profile, browser, loopback |
| [ai_project_smoke.py](../../tests/ai_project_smoke.py) | Python script or imported helper | — | 15 | disposable filesystem, SQLite/profile, native packaging, subprocess |
| [contrast_smoke.py](../../tests/contrast_smoke.py) | Playwright | playwright | 0 | disposable filesystem, SQLite/profile, browser |
| [desktop_smoke.py](../../tests/desktop_smoke.py) | unittest | agent_smoke, development_smoke, extension_smoke, infrastructure_smoke, interface_smoke, knowledge_smoke, laboratory_smoke, machine_smoke, playwright, security_smoke, studio_smoke | 35 | doubles or patched branches, disposable filesystem, SQLite/profile, browser |
| [development_distribution_smoke.py](../../tests/development_distribution_smoke.py) | Python script or imported helper | — | 20 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess |
| [development_editor_smoke.py](../../tests/development_editor_smoke.py) | Playwright | playwright | 7 | browser |
| [development_smoke.py](../../tests/development_smoke.py) | Playwright | playwright | 23 | doubles or patched branches, SQLite/profile, browser, native packaging, loopback |
| [development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py) | Python script or imported helper | test_development | 6 | doubles or patched branches |
| [extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py) | Python script or imported helper | — | 21 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess |
| [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py) | unittest | test_extensions | 9 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, conditional live path |
| [extension_smoke.py](../../tests/extension_smoke.py) | Playwright | playwright | 12 | disposable filesystem, SQLite/profile, browser |
| [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py) | Python script or imported helper | — | 20 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess |
| [infrastructure_protocol_smoke.py](../../tests/infrastructure_protocol_smoke.py) | unittest | botocore, paramiko, test_infrastructure | 4 | doubles or patched branches, loopback |
| [infrastructure_smoke.py](../../tests/infrastructure_smoke.py) | Playwright | playwright | 11 | doubles or patched branches, browser, native packaging |
| [interface_smoke.py](../../tests/interface_smoke.py) | Playwright | playwright | 52 | doubles or patched branches, disposable filesystem, SQLite/profile, browser |
| [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py) | Python script or imported helper | test_knowledge | 8 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess |
| [knowledge_smoke.py](../../tests/knowledge_smoke.py) | Playwright | keyring, playwright | 20 | disposable filesystem, SQLite/profile, browser, native packaging, vault access |
| [laboratory_smoke.py](../../tests/laboratory_smoke.py) | Playwright | playwright | 9 | browser, native packaging, loopback |
| [lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py) | Python script or imported helper | — | 10 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, loopback |
| [legacy_schema.py](../../tests/legacy_schema.py) | Python script or imported helper | — | 0 | doubles or patched branches |
| [machine_smoke.py](../../tests/machine_smoke.py) | Playwright | playwright | 8 | doubles or patched branches, disposable filesystem, browser, native packaging, subprocess |
| [operations_smoke.py](../../tests/operations_smoke.py) | Playwright | interface_smoke, playwright | 14 | disposable filesystem, SQLite/profile, browser, native packaging |
| [operations_upgrade.py](../../tests/operations_upgrade.py) | Python script or imported helper | — | 11 | disposable filesystem, SQLite/profile, native packaging, subprocess |
| [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py) | Python script or imported helper | — | 18 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess |
| [security_distribution_smoke.py](../../tests/security_distribution_smoke.py) | Python script or imported helper | — | 19 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, conditional live path |
| [security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py) | Python script or imported helper | pypdf | 14 | doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess |
| [security_review_smoke.py](../../tests/security_review_smoke.py) | Playwright | interface_smoke, playwright, pypdf | 14 | doubles or patched branches, disposable filesystem, SQLite/profile, browser |
| [security_smoke.py](../../tests/security_smoke.py) | Playwright | playwright, security_review_smoke | 11 | browser, native packaging |
| [studio_durable_smoke.py](../../tests/studio_durable_smoke.py) | unittest | playwright | 34 | doubles or patched branches, disposable filesystem, SQLite/profile, browser, native packaging, subprocess, loopback, external backend harness |
| [studio_smoke.py](../../tests/studio_smoke.py) | Playwright | playwright | 18 | doubles or patched branches, browser, native packaging, loopback |
| [test_agents.py](../../tests/test_agents.py) | unittest | legacy_schema | 145 | doubles or patched branches, disposable filesystem, SQLite/profile, loopback, vault access |
| [test_development.py](../../tests/test_development.py) | unittest | legacy_schema, test_laboratory | 128 | doubles or patched branches, SQLite/profile, subprocess, loopback, vault access |
| [test_execution_contract.py](../../tests/test_execution_contract.py) | unittest | — | 26 | doubles or patched branches, disposable filesystem, SQLite/profile |
| [test_extensions.py](../../tests/test_extensions.py) | unittest | cryptography, test_agents | 100 | doubles or patched branches, SQLite/profile, vault access |
| [test_infrastructure.py](../../tests/test_infrastructure.py) | unittest | botocore, legacy_schema, paramiko, test_development, test_laboratory, yaml | 125 | doubles or patched branches, SQLite/profile, loopback |
| [test_knowledge.py](../../tests/test_knowledge.py) | unittest | legacy_schema, pypdf, test_agents | 130 | doubles or patched branches, SQLite/profile, loopback |
| [test_laboratory.py](../../tests/test_laboratory.py) | unittest | cryptography, dns, legacy_schema, test_agents | 91 | doubles or patched branches, SQLite/profile, loopback |
| [test_lifecycle.py](../../tests/test_lifecycle.py) | unittest | legacy_schema, psutil | 131 | doubles or patched branches, disposable filesystem, SQLite/profile, subprocess |
| [test_operations.py](../../tests/test_operations.py) | unittest | test_development, test_studio | 81 | doubles or patched branches, SQLite/profile, loopback |
| [test_permissions.py](../../tests/test_permissions.py) | unittest | — | 138 | doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access |
| [test_presentation.py](../../tests/test_presentation.py) | unittest | — | 38 | doubles or patched branches, disposable filesystem, SQLite/profile |
| [test_projects.py](../../tests/test_projects.py) | unittest | legacy_schema | 126 | doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access |
| [test_remote.py](../../tests/test_remote.py) | unittest | cryptography, legacy_schema, test_agents | 93 | doubles or patched branches, SQLite/profile, subprocess, loopback |
| [test_security.py](../../tests/test_security.py) | unittest | cryptography, legacy_schema, test_laboratory | 136 | doubles or patched branches, SQLite/profile, subprocess, loopback |
| [test_security_review.py](../../tests/test_security_review.py) | unittest | pypdf, test_security | 50 | doubles or patched branches, SQLite/profile |
| [test_studio.py](../../tests/test_studio.py) | unittest | legacy_schema, test_agents | 95 | doubles or patched branches, SQLite/profile, loopback, vault access |
| [test_workstation.py](../../tests/test_workstation.py) | unittest | — | 78 | doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, loopback, vault access |
| [vault_smoke.py](../../tests/vault_smoke.py) | Python script or imported helper | keyring | 13 | doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access |
| [verify_distribution.py](../../tests/verify_distribution.py) | Python script or imported helper | PyInstaller | 12 | native packaging |
| [windows_package_smoke.py](../../tests/windows_package_smoke.py) | Playwright | agent_smoke, development_smoke, extension_smoke, infrastructure_smoke, interface_smoke, knowledge_smoke, laboratory_smoke, machine_smoke, operations_smoke, playwright, security_smoke, studio_durable_smoke, studio_smoke | 30 | doubles or patched branches, disposable filesystem, SQLite/profile, browser, native packaging, subprocess, loopback |
| [worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py) | Python script or imported helper | — | 15 | disposable filesystem, SQLite/profile, native packaging, subprocess, loopback |

---

[Handbook](README.md) · [Previous](21-COMMAND-AND-SCRIPT-REFERENCE.md) · [Next](23-BUILD-PACKAGING-AND-RELEASE.md)
