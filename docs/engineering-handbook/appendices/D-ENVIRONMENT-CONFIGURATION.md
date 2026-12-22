# D Environment Configuration

[Handbook](../README.md) · [Previous](../appendices/C-DATABASE-SCHEMA.md) · [Next](../appendices/E-DEPENDENCY-INVENTORY.md)

[SOURCE VERIFIED] Direct variable and configuration key references. This is a static map of names. It does not read stored values. PASCAL_DATA_DIR selects the writable profile. If absent see the exact platform logic below. Worker storage must remain separate. An environment override alone does not isolate the OS keyring, network or child tool permissions.


[pascal/store.py L13-L22](../../../pascal/store.py#L13-L22)

```python
def data_dir():
    if os.environ.get("PASCAL_DATA_DIR"):
        return Path(os.environ["PASCAL_DATA_DIR"]).expanduser()
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / "PASCAL"
    if sys.platform == "darwin":
        return Path.home() / "Library/Application Support/PASCAL"
    return (
        Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "pascal"
    )
```

| Name | First references | Handling |
|---|---|---|
| `AXE` | [website/tools/verify.py L19](../../../website/tools/verify.py#L19) | Review consuming branch for fallback. |
| `DOCKER_CONFIG` | [pascal/permissions.py L156](../../../pascal/permissions.py#L156) | Review consuming branch for fallback. |
| `DOCKER_CONTEXT` | [pascal/permissions.py L158](../../../pascal/permissions.py#L158) | Review consuming branch for fallback. |
| `DOCKER_HOST` | [pascal/permissions.py L159](../../../pascal/permissions.py#L159) | Review consuming branch for fallback. |
| `EXAMPLE` | [website/tools/verify.py L212](../../../website/tools/verify.py#L212) | Review consuming branch for fallback. |
| `GUI` | [pascal/engine.py L207](../../../pascal/engine.py#L207) | Review consuming branch for fallback. |
| `ISCC` | [packaging/windows/build.py L18](../../../packaging/windows/build.py#L18) | Review consuming branch for fallback. |
| `LOCALAPPDATA` | [packaging/windows/verify.py L26](../../../packaging/windows/verify.py#L26), [pascal/store.py L17](../../../pascal/store.py#L17) | Review consuming branch for fallback. |
| `PASCAL_DATA_DIR` | [packaging/windows/verify.py L203](../../../packaging/windows/verify.py#L203), [pascal/store.py L14](../../../pascal/store.py#L14), [pascal/store.py L15](../../../pascal/store.py#L15), [pascal/worker.py L606](../../../pascal/worker.py#L606), [tests/ai_engineering_smoke.py L31](../../../tests/ai_engineering_smoke.py#L31), [tests/ai_project_smoke.py L22](../../../tests/ai_project_smoke.py#L22), [tests/ai_project_smoke.py L100](../../../tests/ai_project_smoke.py#L100) | Resolve before launch. Check test overrides. |
| `PASCAL_DIST_DIR` | [packaging/plugin_sdk.py L16](../../../packaging/plugin_sdk.py#L16), [packaging/portable.py L14](../../../packaging/portable.py#L14), [tests/ai_project_smoke.py L19](../../../tests/ai_project_smoke.py#L19), [tests/extension_distribution_smoke.py L12](../../../tests/extension_distribution_smoke.py#L12), [tests/extension_sdk_smoke.py L24](../../../tests/extension_sdk_smoke.py#L24), [tests/knowledge_recovery_smoke.py L19](../../../tests/knowledge_recovery_smoke.py#L19), [tests/machine_smoke.py L15](../../../tests/machine_smoke.py#L15) | Resolve before launch. Check test overrides. |
| `PASCAL_TEST_DEST` | [tests/test_projects.py L143](../../../tests/test_projects.py#L143) | Review consuming branch for fallback. |
| `PASCAL_TEST_INTERFACE` | [tests/desktop_smoke.py L50](../../../tests/desktop_smoke.py#L50), [tests/windows_package_smoke.py L141](../../../tests/windows_package_smoke.py#L141) | Review consuming branch for fallback. |
| `PASCAL_TEST_LINK` | [tests/test_projects.py L142](../../../tests/test_projects.py#L142) | Review consuming branch for fallback. |
| `PASCAL_WORKER_HOME` | [pascal/worker.py L598](../../../pascal/worker.py#L598), [tests/lab_upgrade_smoke.py L18](../../../tests/lab_upgrade_smoke.py#L18), [tests/machine_smoke.py L22](../../../tests/machine_smoke.py#L22), [tests/test_remote.py L431](../../../tests/test_remote.py#L431), [tests/worker_distribution_smoke.py L73](../../../tests/worker_distribution_smoke.py#L73) | Resolve before launch. Check test overrides. |
| `PSMODULEPATH` | [website/tools/github_check.py L68](../../../website/tools/github_check.py#L68) | Review consuming branch for fallback. |
| `PYTHONPATH` | [tests/worker_distribution_smoke.py L25](../../../tests/worker_distribution_smoke.py#L25) | Review consuming branch for fallback. |
| `SHELL` | [pascal/native.py L23](../../../pascal/native.py#L23) | Review consuming branch for fallback. |
| `TERM` | [pascal/native.py L25](../../../pascal/native.py#L25) | Review consuming branch for fallback. |
| `USERNAME` | [website/tools/capture.py L33](../../../website/tools/capture.py#L33) | Review consuming branch for fallback. |
| `WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS` | [packaging/windows/verify.py L131](../../../packaging/windows/verify.py#L131), [tests/windows_package_smoke.py L98](../../../tests/windows_package_smoke.py#L98), [website/tools/portable.py L49](../../../website/tools/portable.py#L49) | Review consuming branch for fallback. |
| `XDG_DATA_HOME` | [pascal/store.py L21](../../../pascal/store.py#L21) | Resolve before launch. Check test overrides. |


[SOURCE VERIFIED] Preference schema and defaults — [pascal/presentation.py L55](../../../pascal/presentation.py#L55). Run limits — [pascal/lifecycle.py L23](../../../pascal/lifecycle.py#L23). Controller identity — [pascal/trust.py L87](../../../pascal/trust.py#L87). Worker command initialization — [pascal/worker.py L578](../../../pascal/worker.py#L578). Installer compiler override — [packaging/windows/build.py L18](../../../packaging/windows/build.py#L18). Website release settings — [website/release.json](../../../website/release.json). External Durable environment — [build/durable11/backend/app/config.py](../../../build/durable11/backend/app/config.py).

[INFERRED] Keep profiles outside the checkout. Protect the whole directory as sensitive. For recovery preserve snapshots, matching key files, any WAL companions and worker homes independently. Never commit a credential export or share a browser launch URL.


[SOURCE VERIFIED] PASCAL_WORKER_HOME defaults to .pascal-worker under the account home. Even status enters worker startup and can initialize storage. Use only the dedicated worker test identity. The worker refuses to share the desktop data directory and rebinds PASCAL_DATA_DIR before initialization. [pascal/worker.py L578](../../../pascal/worker.py#L578).

---

[Handbook](../README.md) · [Previous](../appendices/C-DATABASE-SCHEMA.md) · [Next](../appendices/E-DEPENDENCY-INVENTORY.md)
