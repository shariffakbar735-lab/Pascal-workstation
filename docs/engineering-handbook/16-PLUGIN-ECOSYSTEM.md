# 16 Plugin Ecosystem

[Handbook](README.md) · [Previous](15-AUTOMATION-AND-DURABLE.md) · [Next](17-REMOTE-WORKERS.md)

[SOURCE VERIFIED] Start with the clean-lines manifest below. A package identifies format, runtime, publisher, version, compatibility, dependency requirements, permissions and tools. The clean pipeline trims then deduplicates. The SDK creates data. The host supplies the interpreter. Python authoring code is not installed as arbitrary executable plugin code. [pascal_sdk/__init__.py](../../pascal_sdk/__init__.py) [pascal/market.py L133](../../pascal/market.py#L133) [pascal/extensions.py L335](../../pascal/extensions.py#L335).

### Distribution and trust

Inspect a local package or index before accepting downloads. A GitHub address identifies a source, not a trusted publisher. Verify Ed25519 over canonical content without the signature field. Distinguish a valid signature from an explicit publisher and fingerprint pin. Verify the fingerprint through a separate trusted channel. A valid publisher can still request excessive permissions. [docs/PLUGIN-SDK.md L133](../../docs/PLUGIN-SDK.md#L133) [pascal/market.py L113](../../pascal/market.py#L113) [pascal/extensions.py L709](../../pascal/extensions.py#L709).

### Lifetime and scope

Install and enable within the selected scope. Configuration migration and dependency checks matter during update and rollback. Disable before removal and examine dependants. Temporary grants, agent bindings and execution-time checks constrain use. A pipeline supports listed bounded transforms. Host tools use reviewed operations. Agent and workflow exposure is explicitly constrained. This is an application interpreter boundary with no OS-level plugin sandbox. Inspect legacy extension.run separately. [pascal/extensions.py L465](../../pascal/extensions.py#L465) [pascal/extensions.py L84](../../pascal/extensions.py#L84) [pascal/extensions.py L322](../../pascal/extensions.py#L322) [pascal/automation.py L181](../../pascal/automation.py#L181).

### Maintenance exercise

[INFERRED] Use the SDK commands in appendix B in an empty scratch directory with the SDK installed. Create Custom tool, check, test a label, build, inspect requested grants, then import privately through Plugin Workbench. Test disable and a missing dependency before sharing anything.

**Tests to read**  [tests/test_extensions.py](../../tests/test_extensions.py), [tests/extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [tests/extension_smoke.py](../../tests/extension_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


[pascal_sdk/examples/clean-lines.pascal.json L1-L46](../../pascal_sdk/examples/clean-lines.pascal.json#L1-L46)

```json
{
  "format": "pascal.plugin/1",
  "runtime": "pascal.declarative/1",
  "id": "clean-lines",
  "name": "Clean lines",
  "category": "General",
  "publisher": "PASCAL",
  "author": "PASCAL",
  "description": "Trim input and remove duplicate lines.",
  "license": "MIT",
  "version": "1.0.0",
  "pascal": {
    "min": "1.0.0"
  },
  "dependencies": {},
  "permissions": [
    "event.subscribe",
    "tool.register"
  ],
  "tools": [
    {
      "id": "clean",
      "name": "Remove duplicates",
      "handler": "pipeline",
      "steps": [
        {
          "op": "trim"
        },
        {
          "op": "unique"
        }
      ]
    }
  ],
  "agents": [],
  "triggers": [],
  "events": {
    "enable": "Ready to clean lines.",
    "execute": "Cleaned a document."
  },
  "panels": [],
  "config": {},
  "config_version": 1,
  "documentation": "Trim input and remove duplicate lines.",
  "changelog": "Initial SDK v1 release."
}
```


## Walkthrough 13 · Make a package available

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/plugin-architecture.mmd)

```mermaid
sequenceDiagram
    autonumber
    Author->>Workbench: Load a manifest
    Workbench->>Extensions: Request plugins.change
    Extensions->>Store: Update installation state
    Store->>Registry: Resolve a contribution
    Registry->>Page: Refresh tools and navigation
```

1. **Load a manifest**. Choose a local file or a reviewed catalogue entry. Validate the bytes and metadata before installation. [pascal/market.py L86](../../pascal/market.py#L86)
2. **Request plugins.change**. Inspect compatibility, permissions, dependencies and scope. Authorization can decline the change. [pascal/extensions.py L651](../../pascal/extensions.py#L651)
3. **Update installation state**. Record scoped state and events. Enable only if grants and dependencies are valid. [pascal/extensions.py L465](../../pascal/extensions.py#L465)
4. **Resolve a contribution**. Expose live scoped specs through Registry. A missing grant or disabled version prevents later execution. [pascal/extensions.py L155](../../pascal/extensions.py#L155)
5. **Refresh tools and navigation**. Render installed contributions. Select the tool to run through normal authorization again. [pascal/ui/extensions.js](../../pascal/ui/extensions.js)

---

[Handbook](README.md) · [Previous](15-AUTOMATION-AND-DURABLE.md) · [Next](17-REMOTE-WORKERS.md)
