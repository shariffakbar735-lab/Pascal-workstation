# PASCAL Phase 13 · Setup and operator guide

Switch between Classic and Modern in **Settings > Appearance > Interface Appearance** and select **Apply settings**. Use **Experience** for Simple or Advanced mode. See the [workstation guide](WORKSTATION-INTERFACES.md).

## Protect existing data before first launch

1. In the old desktop check **Settings → Storage**. On Windows the default is `%LOCALAPPDATA%\PASCAL`. An explicit `PASCAL_DATA_DIR` overrides it. Check each worker's `PASCAL_WORKER_HOME` or its default `%USERPROFILE%\.pascal-worker`. Locate any custom homes before proceeding.
2. Wait for active operations to settle. Stop the desktop, command lines, listeners and workers. Record pending external operations for reconciliation. Do not launch the new CLI even for a version check until the backup is complete.
3. Copy each **entire** closed data directory, including hidden files, SQLite side files, private keys and certificates, to a separate private backup outside the application and project directories. Protect it as carefully as the original. Back up project files and any independent Durable PostgreSQL database separately. Keep the same Windows account and vault entries. A folder copy does not contain Windows Credential Manager entries.

This PowerShell example copies the current controller and optional default worker. Adjust the paths for the actual installation. It refuses to reuse a backup and checks file counts and hashes before reporting success.

```powershell
$ErrorActionPreference = 'Stop'
$controller = if ($env:PASCAL_DATA_DIR) { $env:PASCAL_DATA_DIR } else { Join-Path $env:LOCALAPPDATA 'PASCAL' }
$worker = if ($env:PASCAL_WORKER_HOME) { $env:PASCAL_WORKER_HOME } else { Join-Path $env:USERPROFILE '.pascal-worker' }
$backup = Join-Path $env:USERPROFILE ('PascalBackup-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
if (-not (Test-Path -LiteralPath $controller -PathType Container)) { throw 'Check the controller path in Storage' }
$folders = @{ controller = $controller }
if (Test-Path -LiteralPath $worker -PathType Container) { $folders.worker = $worker }
foreach ($path in $folders.Values) {
    $root = (Resolve-Path -LiteralPath $path).Path.TrimEnd('\')
    if ($backup.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Choose a backup outside the source' }
}
New-Item -ItemType Directory -Path $backup | Out-Null
foreach ($name in $folders.Keys) {
    $root = (Resolve-Path -LiteralPath $folders[$name]).Path.TrimEnd('\')
    $dest = Join-Path $backup $name
    Copy-Item -LiteralPath $root -Destination $dest -Force -Recurse
    $files = @(Get-ChildItem -LiteralPath $root -Recurse -Force -File)
    if ($files.Count -ne @(Get-ChildItem -LiteralPath $dest -Recurse -Force -File).Count) { throw 'Incomplete copy' }
    foreach ($file in $files) {
        $copy = Join-Path $dest $file.FullName.Substring($root.Length + 1)
        if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath $copy).Hash) { throw 'Backup mismatch' }
    }
}
Write-Output "Verified backup in $backup"
```

4. Use `dist\Phase-13\PASCAL` or extract **all** of `PASCAL-Windows-x64.zip` to an empty folder. Keep `_internal` beside both executables. Windows x64 needs Microsoft Edge WebView2 Runtime. Open `PASCAL Workstation.exe`. Phase 13 retains schema 12 and extension schema 1. Starting the desktop or CLI upgrades an older database automatically. Check Projects, Agent Manager and Machines before starting work.
5. To revert, stop all processes and retain a separate copy of the upgraded store. Restore the entire verified pre-upgrade backup to its original location with the matching previous application and worker binaries. Keep older schemas paired with their original binaries. Reconcile any external actions independently.

## Plugin contributions

Use Plugin Manager in the intended project, inspect the package and enable only the tool and workflow permissions needed. In Studio choose an available local plugin node or interval preset. Check the version and dependency grants if a saved node is unavailable. Native Durable workflows still use their original supported task types. See [the SDK and repository guide](PLUGIN-SDK.md) for examples. Back up developer signing keys separately before upgrading.

## A first workflow without AI

Open **Home → Getting started** at any time. On first launch **Take a guided tour** opens nine short topics. **Use defaults** goes directly to Command Center.

1. In **Automation → Automation Studio → Templates**, use **Format and verify**.
2. Select a node. The right side shows inputs, timeout and prerequisites. Drag a node to move it. Click or drag a palette entry to add one. New nodes follow the last node by default. **Run after** makes the selected node wait for checked prerequisites. Independent branches can run concurrently. Loops are bounded to 1–20 transform repetitions.
3. Use `$input` for the submission text, `$start` for the direct result of a prerequisite called start and `$var:city` for a variable named city. References occupy a whole data field. Targets must be explicit. Conditions compare literal text and return yes or no. A skipped branch also skips its descendants. Use separate endpoints for alternate branches.
4. Validate, save, enter `hello` and choose **Run workflow**. Verify the confirmation. Monitor shows IDs, progress, CPU time when recorded, results, requests and event logs. The final value should be `HELLO`. **Step through** starts manual mode. Initiate each ready step separately. Rejecting an approval blocks its dependants.
5. Save edits as a new version. Use **Versions** to reopen, duplicate or export an immutable version. Review JSON before sharing. Text inputs and variables can be sensitive. Import creates a draft without schedules, grants, run receipts or saved credentials. For a safe test of infrastructure integration, use **Local infrastructure health** and review the inspection.

The shared coordinator supports up to 16 tasks. Triggers pin a saved local version. Schedules start at 60 seconds. Event Triggers check an existing authorized project file for size or modification time changes. Leave the desktop open. Offline ticks do not replay. Rapid changes can coalesce. A claimed occurrence can be skipped after a crash. Check trigger status and History. There is no incoming webhook listener.

Agents use their actual configured identities. Grant an operation explicitly in the current scope. Use Agent Manager for templates or custom roles. For a remote node, grant the agent both remote access and the specific inspection and require controller and worker grants. Select the exact machine and mapped resource. Studio cannot execute arbitrary shells. Development commands use Workbench recipes. Infrastructure changes require the original plan, confirmation and approval. Project edits still require a reviewed model request and a separate reviewed file change.

**Variables & Secrets** stores named HTTPS bearer tokens through the existing project vault. Choose the reference on `api.send`. Raw headers and inline tokens are disallowed. Only status flows to the next step. Never place secrets in ordinary variables, URLs, prompts, templates or run input. Review exports manually.

## Connect a model

1. Select **AI → AI Provider Setup Center** in the correct project or Global mode. Choose an official service. A key is a private credential for that service. Use the official dashboard button, create a key there and paste it into the masked field. For a local runtime start Ollama or LM Studio with a chat model instead.
2. Test the connection. Choose a text model from the list. Check the current price, provider restrictions, quotas and data handling terms. API credits are your responsibility. Model listings can include non-chat models. A listing alone does not prove that generation or every capability will work. For a compatible server without a catalogue, use an independently verified manual ID.
3. Save to set the default for chat. Use Connections to choose a separate workflow model, offer an optional fallback, disable a connection or replace a key. Removal deletes the local credential. Revoke it at the provider as well. Agent Manager allows a provider and model per agent. A chat failure offers an explicit switch and never automatically resends your message. Agent fallback needs another review.
4. In Workflow Home try “Convert my input to uppercase and calculate a SHA-256 digest.” Review the destination and description, then check the proposed graph before saving. Only engine-supported operations and eligible assignments may run. A draft never starts itself.
5. For key errors check the service and project, replace revoked keys and review HTTP 401 or 403. For 404 check the base URL and model ID. For 429 wait or check quota. For local connection failures verify the runtime, model and port. The Compatible adapter accepts public HTTPS on port 443. Local accepts explicit loopback ports above 1023 and sends no API key.

## Durable connection and recovery

Durable is a separate optional service. The Windows archive does not install PostgreSQL, Python servers or a worker. Use the [inspected repository](https://github.com/shariffakbar735-lab/durable-workflow-engine/tree/7b8d9f454310d444782f248b041ab909f465364d) at this revision. The v1 interface has no authentication. Only use a trusted isolated local instance. Do not publish it on the network or use it with secrets or data from mutually untrusted projects. Its database holds its own inputs and outputs.

In the repository's `backend` folder, create a dedicated Python 3.11 environment and install its pinned `requirements.txt`. Provision a private PostgreSQL database for Durable following the repository setup. Set `DATABASE_URL` in each shell using the service's `postgresql+asyncpg` format. Configure `REDIS_URL` for the private queue if available. The verified service can poll PostgreSQL when Redis is unavailable. Do not point the service at PASCAL's database. Set `$env:ENABLE_LEGACY = '0'` to run only v1. From the activated environment run `python -m alembic upgrade head` once, then `python -m uvicorn app.main:app --host 127.0.0.1 --port 8001`. In a separate shell with the same environment run `python -m app.worker`.

1. Choose **Durable Engine** and check the service port. Check version, registry, database and worker health. No healthy worker means submitted work may remain queued.
2. Open **Templates → Durable text processing → Use template**, save, and submit JSON input `{"text":"Hello"}`. Inspect the outbound data and approve. Expect `HELLO!`. Studio supports a linear chain of built-in math, text, JSON validation, delay and controlled failure tasks. Positioning changes layout only. Durable validates the native definition at submission, owns execution and records events.
3. If submission is uncertain, return to **History → Monitor** on the original port. **Reconcile** uses the saved service workflow, version, input and identical idempotency key. Never submit a fresh run to investigate a lost response. If publication alone was interrupted before a receipt existed, inspect the service definition before resubmitting. Pause, resume, cancel and retry are separate reviewed actions. Verify their outcome on the timeline.
4. For local unknown outcomes inspect Execution History and confirm the external state separately. Retry is blocked for unresolved side effects. Cancellation is cooperative and does not undo external changes. Neither engine promises exactly-once external effects.

### Updating a saved Phase 11 text workflow

Phase 11.1 corrects new copies of the Durable text template. Existing versions keep their saved behavior. In a native chain, `depends` controls order. A task with no `source` reads the original run input. To consume an earlier result, set `source` to that step's ID in the task arguments.

For a previously saved copy of the template, open **report** in Visual Builder. Keep **format** as its predecessor and set the arguments to `{"source":"format","suffix":"!"}`. Save a **new version** and verify it with mixed-case input. Keep the original version and its execution history. Leave workflows that intentionally reuse the original input unchanged.
