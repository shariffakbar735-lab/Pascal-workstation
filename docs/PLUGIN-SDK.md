# PASCAL plugin SDK 1.0 and repository guide

The SDK is a Python authoring library and command line. It produces a single UTF-8 JSON package. The workstation validates data and executes supported operations in the existing host. No Python installation is required to use packages. Do not run someone else's build script to install a package. An authoring script runs with all the rights of its Python process.

## Try a plugin offline

Open **Extensions / Plugin Marketplace**. In the bundled catalog, inspect Clean lines. Check its publisher, requested permissions, version and source. Review Install, then open **Plugin Manager / Installed**. Installation grants nothing. Select `tool.register` and optionally `event.subscribe`, acknowledge the publisher, then review Enable. Open **Plugin Tools** and run Remove duplicates with two identical lines. Look for a single line in the output, an execution in Monitor and a record in **Plugin Manager / Logs**. Disable it and verify the tool disappears. The older Community Plugins recipes still use their original format.

An installation belongs to the current owner, controller and project. Global and project installations are independent. To grant access temporarily, choose 1 to 1,440 minutes. Zero keeps the grant until withdrawal. Missing grants hide the corresponding capabilities. Revoke or disable to withdraw the registration, and enable with a smaller set if needed. An operation already in flight may have external effects. Review it in execution history.

## Install the authoring SDK

Use Python 3.11 or later. In PowerShell, start in the source root or extracted PASCAL folder containing `pascal_sdk`. For development, copy that folder into a writable workspace. Use a clean directory for these examples. The commands create new files and refuse to overwrite existing output.

```powershell
py -3.11 -m venv .plugin-env
$py = '.\.plugin-env\Scripts\python.exe'
& $py -m pip install .\pascal_sdk
& $py -m pascal_sdk templates
& $py -m pascal_sdk new "Custom tool" my-label
& $py -m pascal_sdk check my-label/plugin.json
& $py -m pascal_sdk test my-label/plugin.json label "Patch One"
& $py -m pascal_sdk build my-label/plugin.json label.pascal.json
& $py -m pascal_sdk.author_example
```

The label test returns `release-patch-one`. The author example tests a Studio node and writes `release-helper.pascal.json`. Dependency installation may require internet access or a local Python wheel repository. The standalone library depends on cryptography and uses setuptools for packaging. No import of the workstation's private modules is needed.

A plugin project needs just `plugin.json`. Keep any authoring Python, tests, changelog and supporting documentation alongside it. Distribute the validated JSON only. In **Plugin Workbench**, create a draft from a template or load a package. Inspect contributions in the source explorer. Edit the manifest and settings overrides, validate, then run a transform or trace individual operations and output lengths. This editor holds a temporary draft. Build or export before leaving. Host actions are inspected here and tested only in an installed, authorized session. To test the complete lifecycle, first close the desktop and run the following in a fresh PowerShell window from the extracted folder.

```powershell
$env:PASCAL_DATA_DIR = Join-Path $env:TEMP ('PASCAL-dev-' + [guid]::NewGuid())
& '.\PASCAL Workstation.exe'
```

Close that shell after testing. The separate profile protects normal registrations. It provides no OS or vault isolation. Only use test projects and disposable credentials. Review the target of any external action.

## Authoring API

```python
from pathlib import Path
from pascal_sdk import Plugin, canonical, test

plugin = (Plugin("build-label", "Build label", "Automation", "Your team",
                 config={"prefix": "build-"}, license="MIT")
          .node("make", "Make label",
                [{"op": "slug"}, {"op": "prefix", "setting": "prefix"}])
          .on("execute", "Generated a label.")
          .panel("Build labels", "Enter the build title.", "make", "Development"))
package = plugin.build()
trace = []
assert test(package, "make", "Patch 4", trace=trace) == "build-patch-4"
Path("build-label.pascal.json").write_bytes(canonical(package))
```

| API | Use |
| --- | --- |
| `Plugin(id, name, category, publisher, **metadata)` | Create a builder with defaults for version, author, license, minimum version and empty contributions. Review all defaults. |
| `.tool(id, name, handler="pipeline", **options)` | Register a transform with steps, or a supported host operation. The host supplies native argument forms. |
| `.agent(name, instructions, tools, **options)` | List local tool IDs declared with `agent=True`. Supply both provider and model or neither. Provisioned agents start without action grants. Select them in Agent Manager and use the existing supervised orchestrator. |
| `.provider(endpoint, models="/models", chat="/chat/completions", auth="bearer")` | Declare a fixed public HTTPS endpoint, catalog path, chat path and bearer or x-api-key authentication. Select the adapter in AI Provider Setup Center. Credentials belong there. Only OpenAI-compatible text catalog and chat responses are supported. No streaming or custom codecs. |
| `.node(id, name, steps)`, `.trigger(name, seconds)` | Create a pure Studio tool node or an interval preset from 60 to 31,536,000 seconds. Select the timer in Studio. Installation starts no schedule. |
| `.panel(name, text, tool, workspace="Extensions")` | Render text and a tool action in Extensions, Development, Containers, Knowledge, Networking or Cybersecurity. Navigation is controlled by the host. No HTML or script injection. |
| `.on(event, message)` | Add a fixed log message for a lifecycle event. Messages require event.subscribe and a live grant. Host audit records remain independent. |
| `.request(*names)`, `.build()` | Declare additional supported permissions. Build computes the required set and validates the manifest. A declaration confers no access. |
| `.run(tool, text, config=None)`, `test(manifest, tool, text, config=None, trace=None)` | Simulate pure transformations offline. Supply a list to collect previews. Use synthetic input in diagnostics. |
| `loads(bytes)`, `validate(manifest)`, `canonical(value)`, `digest(manifest)` | Parse, validate, serialize and fingerprint a package. Handle ValueError for validation failures. Host checks include additional sensitive-data and scope checks. |
| `sign(manifest, private_key)`, `verify(manifest)`, `registry(*packages)` | Produce a signed copy, verify and get a public key fingerprint (empty for unsigned), or assemble a repository. |

Use the shared CLI to execute a reviewed, installed transform. From the extracted directory, after installing and enabling the same major version of the example, run the following. The local file selects a tool ID. The host resolves the installed version and current policy. Check the installed digest when an exact match matters.

```powershell
.\pascal.exe plugins.list
& $py -m pascal_sdk run release-helper.pascal.json .\pascal.exe branch "Patch One"
```

## Manifest and behavior

Inspect `pascal_sdk/examples/branch-name.pascal.json` for a complete document. Identifiers and schemas are strict. Unknown fields and duplicate JSON keys are rejected. A package is limited to 64,000 canonical bytes.

| Field | Contract |
| --- | --- |
| format, runtime | `pascal.plugin/1` and `pascal.declarative/1`. Unknown versions are rejected. |
| id, name, description, author, publisher, license | ID matches `[a-z][a-z0-9-]{1,26}`. Supply human-readable identity, purpose and distribution terms. |
| category | AI, Development, Infrastructure, Network, Security, Automation, Interface or General. |
| version, pascal, dependencies | Numeric major.minor.patch. Use inclusive ranges such as `{"min":"1.0.0","max":"1.9.9"}`. The compatibility check uses the workstation VERSION (1.0.0 in Phase 12). Dependencies map at most 16 plugin IDs to ranges. |
| permissions | Unique declared names covering all contributions. Include the grants below when authoring by hand. |
| tools, agents, triggers, panels | Arrays of typed entry points. Tool IDs match `[a-z][a-z0-9_]{0,22}`. Registry keys use `ext.<plugin>.<tool>.v<major>`. Keep entry point names stable within a major. |
| events | A message map for install, configure, enable, disable, update, rollback, uninstall, repair, execute and error. Installation has no callback grant. |
| config, config_version | Nonsecret string defaults and a positive integer. Optional migrate maps old setting names to declared new names. |
| Optional metadata | HTTPS homepage and repository, documentation and changelog text, provider descriptor, signature. |

Use 1 to 16 operations per pipeline. Each consumes the previous output. Input and intermediate results are limited to 64,000 characters. Operations include trim, upper, lower, title, slug, reverse, lines (count lines), count (characters), sort, unique, json, sha256, prefix, suffix and replace. The last three take exactly one of value or setting. Replace also takes a nonempty find string. A tool with `remember=True` keeps an execution counter and requires direct review. It cannot be an agent tool or a Studio node.

Studio nodes declare `{"input":{"text":"string"},"output":"string","execution":"local","retry":"manual","idempotent":true,"compatibility":1,"permissions":["tool.register","workflow.register"]}`. Use these in local Studio workflows. They do not extend Durable's native task catalog. Missing capabilities block validation or execution. Restore the compatible version and review grants before retrying.

## Permission and host binding reference

Every tool requests `tool.register`. Add `agent.register`, `event.subscribe`, `workflow.register`, `ui.contribute` and `storage.write` only for the corresponding contributions. An adapter requests provider.register, network.access, api.access and credential.use. The reserved admin.request cannot be granted. The following are the additional requirements for tool handlers. Use `.tool("status", "Git status", "git.status")` as a starting point. Authorization of each host action still applies.

| Entry point | Additional grants |
| --- | --- |
| pipeline, lab.subnet | None for a plain tool |
| system.info, dev.tools, lab.interfaces | system.read |
| project.context | project.access, returns ID, name and revision |
| machine.context | machine.access, returns the local controller and project |
| files.hash, git.status, dev.tree, dev.diagnostics, security.dependencies | project.access and file.read |
| files.copy | project.access, file.read and file.write |
| dev.query | project.access, database.access, credential.use and network.access |
| infra.inspect | system.read, project.access, file.read, credential.use, network.access and machine.access |
| lab.dns | network.access |
| remote.run | machine.access and network.access, subject to existing machine policy and permitted remote operations |
| knowledge.search | knowledge.read within the current scope |
| knowledge.sync | knowledge.sync, file.read and network.access for existing authorized sources |
| api.get | network.access and api.access. Specify a fixed public HTTPS url. A credential alias also requires credential.use and a matching project token origin. |

Use Automation Studio's project secret controls to store any required token against the specific origin. Put only its alias in a credential field. Never include keys, authorization headers, personal data or secret URLs in descriptions, documents, examples, inputs or settings. Automated pattern checks cannot recognize every possible secret. Backups contain plaintext nonsecret settings. Protect them.

Host tools require direct operator review. Agent and node tools are limited to opted-in pure transforms. The host enforces the native project and machine rules, execution identity, approval and lifecycle. Installed packages contain no executable code. All trusted host handlers run in PASCAL's process. There is no interpreter sandbox, subprocess jail or container for third-party programs. A signature cannot authorize arbitrary Python, remote deployment or administration.

## Signing, publication and repository discovery

Use a private signing directory outside the source tree. Keep the encrypted private key and passphrase separate. Back up the key privately. From a developer shell with the example files, choose a new key path and use the prompts to set its passphrase.

```powershell
$key = Join-Path $env:USERPROFILE 'pascal-publisher-private.pem'
& $py -m pascal_sdk keygen $key
& $py -m pascal_sdk sign label.pascal.json $key label-signed.pascal.json
& $py -m pascal_sdk check label-signed.pascal.json
& $py -m pascal_sdk index index.json label-signed.pascal.json release-helper.pascal.json
```

The signature covers canonical JSON excluding the signature field. It uses Ed25519 with Base64 public and value fields. Check prints the digest and, when signed, the SHA-256 fingerprint of the public key. Verify the full key fingerprint and publisher name through an independent channel before pinning in Sources. Pin changes withdraw active grants for that key. Anyone can write a publisher name or create a key.

| Label | Evidence |
| --- | --- |
| Official | Exact digest of one of the examples built into this release |
| Verified publisher | Valid signature and exact locally pinned fingerprint and publisher pair for this scope |
| Community | Valid signature without that matching pin |
| Unverified | Unsigned content outside the official digest set |

Invalid signatures fail validation. No label guarantees safety. No public marketplace account or popularity service is required.

Publish only the reviewed JSON files to your own repository. A registry is `{"format":"pascal.registry/1","packages":[... ]}` with complete packages inline, up to 100 unique ID and version pairs and a 1,000,000-byte discovery limit. Multiple versions supply version history. Keep older signed versions immutable. A GitHub repository uses a root index.json and a source of the form `github:owner/repository@ref` (use a commit ID for stable content). HTTPS registries and direct packages use a public HTTPS URL without credentials, query or fragment. A private or organization endpoint can use a project-scoped bearer alias when it supports this protocol. No Git clone, private GitHub OAuth flow, automatic upload or hosted service is included.

In **Plugin Manager / Sources**, register a source or inspect a location. Use an absolute local JSON path or directory for offline discovery. A directory prefers index.json, then plugin.json, then its *.pascal.json files. Inside a project, keep files in an authorized location. Review the read and inspect package details. Direct import is also available in **Import and export**.

Install dependencies first. Missing versions, incompatible changes, cycles and removal of dependencies in use are blocked. Updating needs a newer version and publisher continuity. For unsigned packages that check covers only the stated name. Review the contents. Official updates require a bundled digest. Upgrade one configuration version at a time, preserving declared keys or using migrate for renames. A rollback restores a previous manifest and settings while keeping the usage counter. Up to five snapshots are kept. Repair requires the same digest. These operations require fresh enablement. Back up prior to changes.

Uninstall retains a scoped settings and usage backup. Export retained data and reinstall the exact package before restoring while disabled. Permissions require a fresh review. Workflows, external effects, agent history, provider secrets and project files have their own lifecycles. Remove obsolete vault entries separately through the relevant host service.

## Working examples

`pascal_sdk/starters.py` contains all builders. The corresponding distributable files and offline index are under `pascal_sdk/examples`. The independent authoring script is `pascal_sdk/author_example.py`.

| Template | Package | Try it |
| --- | --- | --- |
| Basic | clean-lines | Remove duplicate lines and inspect event messages |
| Custom tool | release-label | Configure a prefix, review a label operation, inspect usage |
| Custom agent | list-editor | Grant the declared sort tool to the supervised agent |
| Provider | openrouter-adapter | Use a separate credential in Provider Setup Center for text chat |
| Workflow node | branch-name | Create a local Studio node and optionally select an hourly timer |
| API integration | github-status | Review a GET to the public GitHub service status endpoint |
| Development tool | json-normalizer | Format a JSON object from a Development panel |
| Network diagnostic | subnet-info | Check an IPv6 prefix locally |
| Security tool | digest-note | Calculate the SHA-256 of a test string |
| Workspace panel | document-stats | Count lines from a panel |
| Knowledge connector | library-search | Query a visible knowledge collection |
| Infrastructure | host-summary | Review a system information request |
