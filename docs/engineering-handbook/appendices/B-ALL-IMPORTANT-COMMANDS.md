# B All Important Commands

[Handbook](../README.md) · [Previous](../appendices/A-ALL-SCRIPTS.md) · [Next](../appendices/C-DATABASE-SCHEMA.md)

[INFERRED] Unless marked documented, commands reconstruct a supported invocation from the indicated source. They are reference material, not a batch to run. Start at the project root in a PowerShell shell with the study environment active. For direct Python scripts set `$env:PYTHONPATH = (Get-Location).Path` so project imports resolve. Use chapter 21 to set PASCAL_DATA_DIR first. Define $durablePython, $privateKeyPath, $freshBackup, $restoredCopy and $freshExtract as reviewed absolute paths before use. Do not reuse old destinations. A normal settings directory still uses the current user's OS privileges.

### Safety key

R means inspect only at the application level. N means normal development. S starts or controls a service or process. W writes files, configuration or Git state. D can initialize or change databases. O can replace or delete existing data. A would require administrator rights. P publishes externally. Multiple letters are cumulative. No elevation is prescribed. For any failing command capture its exit code, inspect stderr locally, stop before the next write and return to the last verified copy. Avoid sharing raw log output. `-m` resolves a module in this interpreter. `-B` prevents Python bytecode writes. PowerShell `&` executes the selected path. `git -C` changes Git's working directory for that command only.


## Environment and launch


### C01 · R · Check the Python executable on PATH

[INFERRED] [pyproject.toml](../../../pyproject.toml)

```powershell
python --version
```

Check the Python executable on PATH. Require at least 3.11 before creating an environment.


### C02 · N · Run venv with a new local folder target

[DOCUMENTED] [README.md L118](../../../README.md#L118)

```powershell
python -m venv .venv
```

Run venv with a new local folder target. Creates interpreter and scripts. Do not reuse a production environment.


### C03 · N · Adjust PATH for this shell

[INFERRED] [README.md L118](../../../README.md#L118)

```powershell
.\.venv\Scripts\Activate.ps1
```

Adjust PATH for this shell. If script policy blocks activation, use the explicit interpreter in chapter 21. Close shell to undo.


### C04 · N · Build and install this project plus declared dependencies into the active interpreter

[DOCUMENTED] [README.md L124](../../../README.md#L124)

```powershell
python -m pip install .
```

Build and install this project plus declared dependencies into the active interpreter. Check pip output for incompatible wheels.


### C05 · N · Editable installation resolves imports to source

[DOCUMENTED] [README.md L129](../../../README.md#L129)

```powershell
python -m pip install -e .
```

Editable installation resolves imports to source. Reinstall after dependency or metadata changes.


### C06 · N · Add packaging and browser harness packages

[DOCUMENTED] [README.md L277](../../../README.md#L277)

```powershell
python -m pip install pyinstaller playwright
```

Add packaging and browser harness packages. An installed browser binary is still required.


### C07 · N · Choose a new disposable profile for this terminal and child processes

[INFERRED] [pascal/store.py L13](../../../pascal/store.py#L13)

```powershell
$env:PASCAL_DATA_DIR = Join-Path $env:TEMP ('pascal-study-' + [guid]::NewGuid())
```

Choose a new disposable profile for this terminal and child processes. Closing this shell drops the override but leaves any files.


### C08 · R · Inspect dependency consistency in the selected interpreter

[INFERRED] [pyproject.toml](../../../pyproject.toml)

```powershell
python -m pip check
```

Inspect dependency consistency in the selected interpreter. Resolve conflicts in another venv.


### C09 · D · Print CLI grammar

[INFERRED] [pascal/cli.py L427](../../../pascal/cli.py#L427)

```powershell
python -m pascal --help
```

Print CLI grammar. Even help initializes storage. Do this only after selecting a study profile.


### C10 · D · List available metadata in the installed console entry point

[DOCUMENTED] [README.md L126](../../../README.md#L126)

```powershell
pascal tools list
```

List available metadata in the installed console entry point. A missing command usually indicates PATH or installation.


### C11 · D · Read the hash tool fields

[INFERRED] [pascal/cli.py L70](../../../pascal/cli.py#L70)

```powershell
python -m pascal tools describe hash.text
```

Read the hash tool fields. Check metadata before supplying options.


### C12 · D · Run the shared handler on public text

[INFERRED] [pascal/cli.py L76](../../../pascal/cli.py#L76)

```powershell
python -m pascal run hash.text --text PASCAL
```

Run the shared handler on public text. Response is standard output. Check scoped activity on errors.


### C13 · DS · Start server and pywebview

[DOCUMENTED] [README.md L129](../../../README.md#L129)

```powershell
python -m pascal gui
```

Start server and pywebview. Close the window for shutdown. No separate backend command is necessary.


### C14 · DS · Run the same local server with a browser client

[INFERRED] [pascal/cli.py L433](../../../pascal/cli.py#L433)

```powershell
python -m pascal gui --browser
```

Run the same local server with a browser client. Stop from the parent console with Ctrl+C. Never share its URL.


### C15 · DS · Run the source launcher directly

[INFERRED] [workstation.py](../../../workstation.py)

```powershell
python workstation.py
```

Run the source launcher directly. Inspect the parent console for import errors before investigating native rendering.


### C16 · D · Exercise the source CLI shim

[INFERRED] [command.py](../../../command.py)

```powershell
python command.py projects list
```

Exercise the source CLI shim. Read profile-scoped registration data from stdout.


### C17 · D · Read scoped identities and available grants

[INFERRED] [pascal/cli.py L66](../../../pascal/cli.py#L66)

```powershell
python -m pascal agents list
```

Read scoped identities and available grants. Empty assignments depend on selected project.


### C18 · D · Show collection status

[INFERRED] [pascal/cli.py L62](../../../pascal/cli.py#L62)

```powershell
python -m pascal knowledge home
```

Show collection status. No sync is requested.


## Source checks and browser tooling


### C19 · R · Parse Python source without importing the application

[INFERRED] [pyproject.toml](../../../pyproject.toml)

```powershell
python -B -c "import ast,pathlib; [ast.parse(p.read_text(encoding='utf-8-sig')) for p in pathlib.Path('pascal').rglob('*.py')]"
```

Parse Python source without importing the application. A syntax exception identifies the failing input.


### C20 · N · Run the selected error, undefined-name and import checks

[INFERRED] [docs/PHASE-5-REPORT.md L100](../../../docs/PHASE-5-REPORT.md#L100)

```powershell
python -m ruff check pascal tests --select E9,F,I
```

Run the selected error, undefined-name and import checks. No fix option. May write a local cache.


### C21 · N · Report formatting changes without applying them

[INFERRED] [docs/PHASE-5-REPORT.md L100](../../../docs/PHASE-5-REPORT.md#L100)

```powershell
python -m ruff format --check pascal tests
```

Report formatting changes without applying them. Check formatter version before interpreting divergence.


### C22 · N · From packaging/editor in a development copy

[INFERRED] [packaging/editor/pnpm-lock.yaml](../../../packaging/editor/pnpm-lock.yaml)

```powershell
pnpm install --frozen-lockfile
```

From packaging/editor in a development copy. Resolve locked Node packages without rewriting the lock. Review dependency scripts first.


### C23 · W · From packaging/editor with an empty staging directory

[INFERRED] [packaging/editor/build.mjs L4](../../../packaging/editor/build.mjs#L4)

```powershell
node build.mjs "$env:TEMP\pascal-editor-stage"
```

From packaging/editor with an empty staging directory. esbuild bundles editor.js and writes license notices. Inspect notices before copying into vendor.


### C24 · DS · Load test modules from tests and print each outcome

[DOCUMENTED] [README.md L276](../../../README.md#L276)

```powershell
python -m unittest discover -s tests -v
```

Load test modules from tests and print each outcome. Allow child processes and isolated databases. Smokes have separate runners.


### C25 · DS · Filter discovery to Studio tests

[INFERRED] [tests/test_studio.py](../../../tests/test_studio.py)

```powershell
python -m unittest discover -s tests -p test_studio.py -v
```

Filter discovery to Studio tests. Check published JSON and legacy compatibility separately.


### C26 · DS · Windows Chromium executable argument

[INFERRED] [tests/desktop_smoke.py](../../../tests/desktop_smoke.py)

```powershell
python tests/desktop_smoke.py --browser "$env:ProgramFiles\Google\Chrome\Application\chrome.exe"
```

Windows Chromium executable argument. Set PYTHONPATH as explained above. Opens a test desktop and drives browser assertions.


### C27 · DS · Supply a prepared external interpreter with pgserver and the adjacent backend

[INFERRED] [tests/studio_durable_smoke.py L446](../../../tests/studio_durable_smoke.py#L446)

```powershell
python tests/studio_durable_smoke.py "$durablePython" --upstream
```

Supply a prepared external interpreter with pgserver and the adjacent backend. Starts temporary service processes. Inspect failures before retrying.


### C28 · DS · Launch the frozen desktop with WebView2

[DOCUMENTED] [README.md L282](../../../README.md#L282)

```powershell
python tests/windows_package_smoke.py
```

Launch the frozen desktop with WebView2. Requires Windows and prepared package. Review native test logs.


### C29 · DS · Exercise interruption against disposable state

[DOCUMENTED] [README.md L283](../../../README.md#L283)

```powershell
python tests/knowledge_recovery_smoke.py
```

Exercise interruption against disposable state. Do not substitute a running production process.


### C30 · DS · Exercise the packaged worker using the harness prerequisites

[DOCUMENTED] [README.md L287](../../../README.md#L287)

```powershell
python tests/worker_distribution_smoke.py
```

Exercise the packaged worker using the harness prerequisites. Loopback success cannot qualify a separate host.


## Data and recovery


### C31 · R · Resolve a known study database

[INFERRED] [pascal/store.py L29](../../../pascal/store.py#L29)

```powershell
$db = Join-Path $env:PASCAL_DATA_DIR 'workstation.sqlite3'
```

Resolve a known study database. Stop if profile variable is empty or unexpected.


### C32 · R · Optional SQLite CLI against an existing offline copy

[INFERRED] [pascal/store.py L55](../../../pascal/store.py#L55)

```powershell
sqlite3 -readonly "$db" "PRAGMA user_version; PRAGMA foreign_key_check; PRAGMA integrity_check;"
```

Optional SQLite CLI against an existing offline copy. Expect version 12, no FK violations and ok. Preserve failures for recovery.


### C33 · R · Print the run DDL and indexes

[INFERRED] [pascal/store.py L55](../../../pascal/store.py#L55)

```powershell
sqlite3 -readonly "$db" ".schema runs"
```

Print the run DDL and indexes. Compare with appendix C before changing migrations.


### C34 · N · Only after all instances stop and Test-Path confirms the destination is absent and privat

[INFERRED] [pascal/store.py L29](../../../pascal/store.py#L29)

```powershell
Copy-Item -LiteralPath $env:PASCAL_DATA_DIR -Destination $freshBackup -Recurse -Force
```

Only after all instances stop and Test-Path confirms the destination is absent and private, outside the source. Include hidden keys. Never merge backups.


### C35 · D · Apply supported migrations only to a disposable profile

[INFERRED] [pascal/store.py L39](../../../pascal/store.py#L39)

```powershell
python -B -c "from pascal import store; store.initialize()"
```

Apply supported migrations only to a disposable profile. Also runs recovery. On failure preserve the copy and compare versions.


### C36 · N · Select a verified separate restore directory

[INFERRED] [pascal/snapshots.py L183](../../../pascal/snapshots.py#L183)

```powershell
$env:PASCAL_DATA_DIR = $restoredCopy
```

Select a verified separate restore directory. Use the compatible executable, inspect schedules, and retain originals. Point to another copy for rollback. No downgrade command exists.


### C37 · R · Confirm resolved profile before tests

[INFERRED] [pascal/store.py L13](../../../pascal/store.py#L13)

```powershell
Get-Item -LiteralPath $env:PASCAL_DATA_DIR
```

Confirm resolved profile before tests. An unexpected directory means stop.


### C38 · R · Windows listener inventory for local port conflicts

[INFERRED] [pascal/desktop.py L640](../../../pascal/desktop.py#L640)

```powershell
Get-NetTCPConnection -State Listen
```

Windows listener inventory for local port conflicts. Identify the owner locally and avoid sharing endpoint data.


## Workers, services and extensions


### C39 · R · From extracted PASCAL-Worker directory

[DOCUMENTED] [docs/WORKER-SETUP.md L22](../../../docs/WORKER-SETUP.md#L22)

```powershell
.\pascal-worker.exe --version
```

From extracted PASCAL-Worker directory. Match version with controller before pairing.


### C40 · D · Inspect the dedicated worker home

[DOCUMENTED] [docs/WORKER-SETUP.md L23](../../../docs/WORKER-SETUP.md#L23)

```powershell
.\pascal-worker.exe status
```

Inspect the dedicated worker home. Never point a worker at a workstation profile.


### C41 · DS · Use a trusted invitation interactively

[DOCUMENTED] [docs/WORKER-SETUP.md L50](../../../docs/WORKER-SETUP.md#L50)

```powershell
.\pascal-worker.exe enroll --name BuildLaptop
```

Use a trusted invitation interactively. Verify the controller before accepting. Writes identity. Do not paste enrollment data into logs.


### C42 · DS · Complete an approved enrollment

[DOCUMENTED] [docs/WORKER-SETUP.md L57](../../../docs/WORKER-SETUP.md#L57)

```powershell
.\pascal-worker.exe finish
```

Complete an approved enrollment. A pending invitation is not an active grant.


### C43 · D · Replace the corresponding allowed operations in a dedicated worker home

[INFERRED] [pascal/worker.py L591](../../../pascal/worker.py#L591)

```powershell
.\pascal-worker.exe allow system.info
```

Replace the corresponding allowed operations in a dedicated worker home. Confirm principal and scope first.


### C44 · DS · Start outbound polling with a reconnect delay

[DOCUMENTED] [docs/WORKER-SETUP.md L67](../../../docs/WORKER-SETUP.md#L67)

```powershell
.\pascal-worker.exe run --backoff 30
```

Start outbound polling with a reconnect delay. Stop with Ctrl+C and verify outstanding receipts.


### C45 · DS · Example loopback-only controller listener, subject to configuration

[INFERRED] [pascal/cli.py L46](../../../pascal/cli.py#L46)

```powershell
python -m pascal machines serve 127.0.0.1 9443
```

Example loopback-only controller listener, subject to configuration. Verify advertised identity, port availability and machine policy. Stop using Ctrl+C.


### C46 · R · List external compose services when that checkout and Docker are available

[INFERRED] [build/durable11/docker-compose.yml](../../../build/durable11/docker-compose.yml)

```powershell
docker compose -f build/durable11/docker-compose.yml config --services
```

List external compose services when that checkout and Docker are available. Avoid printing expanded secret configuration.


### C47 · DS · Only in an isolated service environment after reviewing bindings, credentials and volumes

[INFERRED] [build/durable11/docker-compose.yml](../../../build/durable11/docker-compose.yml)

```powershell
docker compose -f build/durable11/docker-compose.yml -p pascalstudy up -d
```

Only in an isolated service environment after reviewing bindings, credentials and volumes. Starts the declared stack under a distinct project. Check mapped API port.


### C48 · R · Inspect container state for the same isolated project

[INFERRED] [build/durable11/docker-compose.yml](../../../build/durable11/docker-compose.yml)

```powershell
docker compose -f build/durable11/docker-compose.yml -p pascalstudy ps
```

Inspect container state for the same isolated project. Startup does not prove worker readiness.


### C49 · S · Stop only your study stack after work settles

[INFERRED] [build/durable11/docker-compose.yml](../../../build/durable11/docker-compose.yml)

```powershell
docker compose -f build/durable11/docker-compose.yml -p pascalstudy stop
```

Stop only your study stack after work settles. Preserve volumes. Reconcile open runs before resubmission.


### C50 · R · List offline starters

[INFERRED] [docs/PLUGIN-SDK.md L19](../../../docs/PLUGIN-SDK.md#L19)

```powershell
python -m pascal_sdk templates
```

List offline starters. Use installed SDK or source root.


### C51 · W · Generate a new plugin

[INFERRED] [docs/PLUGIN-SDK.md L20](../../../docs/PLUGIN-SDK.md#L20)

```powershell
python -m pascal_sdk new "Custom tool" my-label
```

Generate a new plugin.json in an unused folder. Choose a fresh name if it exists.


### C52 · R · Validate identity, schema and signature when present

[INFERRED] [docs/PLUGIN-SDK.md L21](../../../docs/PLUGIN-SDK.md#L21)

```powershell
python -m pascal_sdk check my-label/plugin.json
```

Validate identity, schema and signature when present. Verify publisher trust independently.


### C53 · N · Interpret the label transform locally with sample data

[INFERRED] [docs/PLUGIN-SDK.md L22](../../../docs/PLUGIN-SDK.md#L22)

```powershell
python -m pascal_sdk test my-label/plugin.json label "Patch One"
```

Interpret the label transform locally with sample data. Host grants are outside this test.


### C54 · W · Emit a validated portable JSON file

[INFERRED] [docs/PLUGIN-SDK.md L23](../../../docs/PLUGIN-SDK.md#L23)

```powershell
python -m pascal_sdk build my-label/plugin.json label.pascal.json
```

Emit a validated portable JSON file. Inspect the bytes and permissions.


### C55 · W · Create a private signing file in an approved protected directory outside source

[INFERRED] [docs/PLUGIN-SDK.md L127](../../../docs/PLUGIN-SDK.md#L127)

```powershell
python -m pascal_sdk keygen "$privateKeyPath"
```

Create a private signing file in an approved protected directory outside source. Use interactive prompts. Never distribute this file.


### C56 · W · Sign a reviewed manifest

[INFERRED] [docs/PLUGIN-SDK.md L128](../../../docs/PLUGIN-SDK.md#L128)

```powershell
python -m pascal_sdk sign label.pascal.json "$privateKeyPath" label-signed.pascal.json
```

Sign a reviewed manifest. Verify the signed output and the separate public fingerprint.


### C57 · W · Generate a local package index

[INFERRED] [docs/PLUGIN-SDK.md L130](../../../docs/PLUGIN-SDK.md#L130)

```powershell
python -m pascal_sdk index index.json label-signed.pascal.json
```

Generate a local package index. No upload is involved.


## Package and install


### C58 · O · Build the console-only worker

[DOCUMENTED] [README.md L280](../../../README.md#L280)

```powershell
python -m PyInstaller --noconfirm PASCAL-Worker.spec
```

Build the console-only worker. Allow replacement only in a clean build copy. Inspect dist/PASCAL-Worker.


### C59 · O · Build the two-program desktop collection

[DOCUMENTED] [README.md L281](../../../README.md#L281)

```powershell
python -m PyInstaller --noconfirm PASCAL.spec
```

Build the two-program desktop collection. The switch suppresses replacement prompts. Inspect bundled UI and winpty data.


### C60 · O · Collect licenses and archive the PASCAL folder

[DOCUMENTED] [README.md L284](../../../README.md#L284)

```powershell
python packaging/portable.py
```

Collect licenses and archive the PASCAL folder. Verify the output before staging any release.


### C61 · DS · Run portable verification on a prepared build

[DOCUMENTED] [README.md L285](../../../README.md#L285)

```powershell
python tests/verify_distribution.py
```

Run portable verification on a prepared build. Inspect member and runtime assertions separately.


### C62 · O · Create standalone worker archives including Linux source

[DOCUMENTED] [README.md L286](../../../README.md#L286)

```powershell
python packaging/workers.py
```

Create standalone worker archives including Linux source. Inspect printed sizes and hashes.


### C63 · O · Produce the SDK artifact from first-party files

[INFERRED] [packaging/plugin_sdk.py](../../../packaging/plugin_sdk.py)

```powershell
python packaging/plugin_sdk.py
```

Produce the SDK artifact from first-party files. Inspect printed digest.


### C64 · O · Read the pinned archive in Phase-15-16, run ISCC and write setup

[INFERRED] [packaging/windows/README.md L31](../../../packaging/windows/README.md#L31)

```powershell
python packaging/windows/build.py
```

Read the pinned archive in Phase-15-16, run ISCC and write setup. Rebuilding can change hashes.


### C65 · OSD · Disposable Windows account only

[INFERRED] [packaging/windows/README.md L32](../../../packaging/windows/README.md#L32)

```powershell
python packaging/windows/verify.py
```

Disposable Windows account only. Installs, changes, tests and removes the product including shortcuts and registration. Revert the VM if interrupted.


### C66 · R · Compute hashes for release ZIPs

[INFERRED] [website/release.json](../../../website/release.json)

```powershell
Get-FileHash -Algorithm SHA256 .\dist\Phase-15-16\*.zip
```

Compute hashes for release ZIPs. Compare with an independently trusted record.


### C67 · R · Inspect publisher signature status

[INFERRED] [website/release.json](../../../website/release.json)

```powershell
Get-AuthenticodeSignature .\dist\Phase-15-16\PASCAL-Setup-Windows-x64.exe
```

Inspect publisher signature status. Stop when unsigned software is disallowed.


### C68 · R · Compare exact setup bytes with the approved manifest

[INFERRED] [packaging/windows/build.py](../../../packaging/windows/build.py)

```powershell
Get-FileHash -Algorithm SHA256 .\dist\Phase-15-16\PASCAL-Setup-Windows-x64.exe
```

Compare exact setup bytes with the approved manifest. A mismatch blocks distribution.


### C69 · N · Extract the complete verified archive to a new private folder

[INFERRED] [website/VERIFICATION.md](../../../website/VERIFICATION.md)

```powershell
Expand-Archive -LiteralPath .\dist\Phase-15-16\PASCAL-Windows-x64.zip -DestinationPath $freshExtract
```

Extract the complete verified archive to a new private folder. Keep _internal alongside both launchers.


## Website and version control


### C70 · O · Validate pins then replace website/dist

[INFERRED] [website/README.md L17](../../../website/README.md#L17)

```powershell
python website/build.py
```

Validate pins then replace website/dist. Back up unpublished generated edits first. Fix source and rebuild on any mismatch.


### C71 · S · Preview only static output on loopback

[INFERRED] [website/README.md](../../../website/README.md)

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory website/dist
```

Preview only static output on loopback. Open /download.html. Stop with Ctrl+C.


### C72 · S · Run browser, page and local asset checks

[INFERRED] [website/README.md L44](../../../website/README.md#L44)

```powershell
python website/tools/verify.py
```

Run browser, page and local asset checks. Inspect browser path and generated output on error.


### C73 · N · Exercise download instructions with local assets

[INFERRED] [website/README.md L45](../../../website/README.md#L45)

```powershell
python website/tools/github_check.py
```

Exercise download instructions with local assets. This does not contact GitHub.


### C74 · S · External browser check of public deployment

[INFERRED] [website/tools/check_public.py](../../../website/tools/check_public.py)

```powershell
python website/tools/check_public.py
```

External browser check of public deployment. Requires connectivity and downloads. Review locally before running.


### C75 · R · Show branch and uncommitted output changes in the nested publication checkout

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
git -C website/publish status --short --branch
```

Show branch and uncommitted output changes in the nested publication checkout.


### C76 · R · Inspect local commit subjects and refs

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
git -C website/publish log --oneline --all --decorate
```

Inspect local commit subjects and refs. Does not synchronize remotes.


### C77 · R · Compare the last two website commits

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
git -C website/publish diff --stat HEAD`1 HEAD
```

Compare the last two website commits. Inspect image changes without inferring desktop history.


### C78 · R · Map the selected stylesheet lines to local commits without author names

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
git -C website/publish blame -s -L 19,25 site.css
```

Map the selected stylesheet lines to local commits without author names.


### C79 · W · Only after approval in a clean publication checkout

[INFERRED] [website/DEPLOYMENT.md L19](../../../website/DEPLOYMENT.md#L19)

```powershell
Copy-Item -Path .\website\dist\* -Destination .\website\publish -Recurse -Force
```

Only after approval in a clean publication checkout. Overwrites same paths. Inspect .nojekyll and stale paths separately. Never copy .git or profile data.


### C80 · W · Stage only a reviewed generated tree

[INFERRED] [website/DEPLOYMENT.md L19](../../../website/DEPLOYMENT.md#L19)

```powershell
git -C website/publish add -- .
```

Stage only a reviewed generated tree. Check for unexpected assets before committing.


### C81 · R · Review the staged file set, including binary sizes

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
git -C website/publish diff --cached --stat
```

Review the staged file set, including binary sizes. Reject secrets and stale downloads.


### C82 · W · Create a local commit only after comparing generated hashes

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
git -C website/publish commit -m "Update verified workstation downloads"
```

Create a local commit only after comparing generated hashes. This does not publish.


### C83 · P · Explicit public approval required

[INFERRED] [website/DEPLOYMENT.md L13](../../../website/DEPLOYMENT.md#L13)

```powershell
git -C website/publish push origin main
```

Explicit public approval required. Updates main and can trigger Pages deployment. Verify the published revision. Never force push.


### C84 · R · Check GitHub CLI account and authorization privately

[INFERRED] [website/DEPLOYMENT.md](../../../website/DEPLOYMENT.md)

```powershell
gh auth status
```

Check GitHub CLI account and authorization privately. Do not use token-display options.


### C85 · R · Read current Pages source and status with a permitted GitHub CLI session

[INFERRED] [website/DEPLOYMENT.md L13](../../../website/DEPLOYMENT.md#L13)

```powershell
gh api repos/shariffakbar735-lab/pascal-website/pages
```

Read current Pages source and status with a permitted GitHub CLI session. Missing permission can resemble missing site.


## Linux worker only

[DOCUMENTED] From the extracted worker source with its own venv. Installation modifies that environment. Status reads worker state. Runtime remains unqualified. [docs/WORKER-SETUP.md L37](../../../docs/WORKER-SETUP.md#L37)

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pascal.worker --version
.venv/bin/python -m pascal.worker status
```

---

[Handbook](../README.md) · [Previous](../appendices/A-ALL-SCRIPTS.md) · [Next](../appendices/C-DATABASE-SCHEMA.md)
