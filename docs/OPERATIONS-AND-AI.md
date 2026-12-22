# Operations and AI Engineering

## Upgrade and launch on Windows

1. In the current workstation, check Settings → Storage for the profile location. Close every PASCAL window, terminal, scheduler and worker using that profile. Finish pending actions and check external effects first.
2. Back up the whole folder, including hidden files, SQLite sidecars, approval keys and any existing snapshot keys. Use a private, access-controlled destination on an encrypted volume. Keep the old distribution with this backup. The following PowerShell uses the default profile unless PASCAL_DATA_DIR is set. Replace the destination if needed.

```powershell
$profilePath = if ($env:PASCAL_DATA_DIR) { $env:PASCAL_DATA_DIR } else { Join-Path $env:LOCALAPPDATA 'PASCAL' }
$copy = Join-Path $env:LOCALAPPDATA ('PASCAL-offline-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
if (Test-Path -LiteralPath $copy) { throw 'Choose a new backup destination.' }
Copy-Item -LiteralPath $profilePath -Destination $copy -Recurse -Force -ErrorAction Stop
Get-ChildItem -LiteralPath $copy -Force
```

3. Extract the entire portable archive into a new directory. Keep both executables and the `_internal` folder together. Launch `PASCAL Workstation.exe` with the same Windows account. The desktop requires WebView2. With the source workspace open at its root, use the following command.

```powershell
& '.\dist\Phase-15-16\PASCAL\PASCAL Workstation.exe'
```

To start with disposable state, use a new PowerShell session and set `$env:PASCAL_DATA_DIR = Join-Path $env:TEMP ('PASCAL-check-' + [guid]::NewGuid())` before launching. Close that PowerShell session afterward. A fresh profile has no saved connections. Existing registrations can still point at real files. Use a disposable project too.

## Daily use

Home → Operations works in Classic and Modern. Open a project to change the scope. The Overview shows the time of the read, current mode and recent observations. Use Ctrl+K to reach Operations, AI Engineering, Prompt Studio, RAG Studio or Execution Traces. The existing project page links to both workspaces.

- Platform Health and Dependencies distinguish local checks, reported resources and optional integrations. An executable on PATH says nothing about service login or reachability. Check the Durable Engine page in Automation Studio before reading Durable health. External status is inferred from recent requests for at most five minutes. A prior success cannot prove continued availability.
- Live Activity polls scoped execution state every 2.5 seconds while visible. Open Execution History for cancellation, reconciliation and eligible retries. Logs, traces and incidents support text and severity filters and a lookback period. Select Refresh to read new evidence. Trace links show a run tree or an agent objective, including correlated workflow nodes. Trace ordering reflects observed start order.
- Environment Checks offers a diagnostic bundle preview. Export only after reviewing it. The bundle omits prompts, raw errors, credentials, environment variables, paths, project names, endpoint addresses and inputs. Full log exports contain internal IDs and may include model identifiers. Treat them as private. Configuration exports contain your own datasets and prompts.
- Performance shows recent dispatch counts, failure and retry counts, measured durations and process CPU time. RSS growth is a difference between samples. A sustained rise warrants investigation. The sample interval and retained rows are configurable in Recovery. Project samples are taken on inspection. Background sampling runs in Global. A brief read cannot measure a startup that never reached local persistence.

## Incidents and recovery

Refresh Operations after a failure. Inspect the incident's code, run IDs, trace and suggested next check. Reports use measured evidence and rule-based explanations even offline. To run the same report as an agent, select **Create agent** under Overview. In Agent Manager explicitly grant `ops.report` in the intended scope, then use Agent Monitor to plan a task. This tools-only configuration has no shell, credentials or recovery tools.

Monitor is the default. Change to Supervised with an approved configuration update to refresh measurements, reload the on-demand plugin registry, roll back one retained Operations settings revision or manage recovery. A catalogue refresh uses the selected provider's authenticated discovery endpoint and its own network approval. Retry only through the existing Execution History or Automation Studio controls after reviewing possible effects. External workers and Windows services remain under their operators' control.

For a failure, repair the input or underlying dependency and run the relevant check. Verify records the later successful evidence or continues monitoring. There are at most three supervised verification attempts per incident. Resolve checks the evidence again. A successful run only verifies the observed operation in scope. It cannot prove external rollback or establish the original cause. Check the exact execution, especially for tools with multiple targets.

Policy authorizes one automatic local remeasurement for an eligible incident when an operator refreshes Operations with modifications allowed. This can update its monitoring or verified status. It never replays commands, submits workflows, sends model requests, restarts external services or automatically resolves incidents. Switch back to Monitor to stop recovery. Scheduled backups have their own opt-in interval.

## Backup and restore

In Global, open Operations → Backup and Restore. Create a snapshot and approve the exact action. Select a version and choose Verify and preview. For scheduling, set an hourly interval and copies under Recovery. Zero hours disables scheduled backups. The scheduler runs only while active and checks the current modification policy. Retention applies per snapshot type. Pre-migration backups are kept independently.

Each local .psb is authenticated and encrypted. Back up the separate snapshot.key file securely along with snapshots. Loss of this key prevents decryption. The limit is 256 MiB per SQLite image. Large or unreadable profiles require offline assistance before upgrade. The snapshot covers the PASCAL SQLite profile and its approval key, including supported metadata, documents, encrypted experiments and history. Windows Credential Manager entries, external repositories, model files, external Durable databases and services need separate backup plans.

The preview lists table counts, integrity, checksum, conflicting appearance settings and the target behavior. Both restore choices require a current preview and an approval, and both take a fresh safety snapshot. Selective restore changes whitelisted presentation preferences. Reopen the application to apply them. Full restore writes to a new profile directory under snapshots and reports the path. Keep the original profile intact. Close PASCAL, then use a separate PowerShell session with the returned path.

```powershell
$env:PASCAL_DATA_DIR = 'C:\replace-with-the-returned-profile-path'
& '.\dist\Phase-15-16\PASCAL\PASCAL Workstation.exe'
```

A restore.paused marker suspends background schedules in this restored profile. Check for stale approvals, duplicated work, past endpoints and paths, and review all schedules before resuming. To resume, close the app and remove only that profile's restore.paused marker. Never run the old and restored schedules concurrently. To revert to the offline copy, close the app, point a fresh PowerShell session at the copied folder and launch the preserved matching version.

## Building and testing applications

Development Workbench keeps the editor, project explorer, tools, debugger, terminal, saved tasks, environment selection, history, Git and GitHub connections. References and Definitions use bounded patterns over saved project text. Check matches manually. Toolchain Manager verifies selected binaries with approval. The extra recipes need their respective local tools, including Ruff, Prettier, Bash or pytest-cov. Use the trace button on a development report to locate its matching log entry. No compiler or model is silently installed.

### AI Engineering

Open or create a normal project first. Configure its permitted network and modifications in project settings. Save a connection in AI Provider Setup Center in the same project. For local use, start the local inference server, load a model and use the appropriate Ollama, LM Studio or Local connection. Empty capability lists mean unknown. Check model requirements against available memory and the server's own GPU and context reports. A local endpoint may itself proxy requests elsewhere.

1. In Model Lab inspect the selected connection, reported capabilities and prices. In Prompt Studio enter a name, system text and a template such as `Classify {{item}}`. The case array can contain `[{"vars":{"item":"pear"},"required":["class"],"expected":{"class":"fruit"}}]`. Choose JSON and request a matching object in the system prompt. Save a version.
2. In Evaluation open the version, review the saved inputs and run a case or the dataset. Each model or semantic case requires its own approval. Costs can apply. Results store raw reported usage counters and cost if supplied. No currency or token counts are inferred. Tool mode validates one echo(text) call without executing proposals. Streaming tests an OpenAI-compatible event stream and records chunk count and first body timing. Anthropic and Gemini adapters expose text and JSON validation here. Unsupported options can fail.
3. Edit the template, model or cases and save another version. Compare the diff and compare trials by dataset ID, model, case and measured duration. Exact JSON equality, required keys, tool shape and exact text are deterministic checks. A missing expected text yields a diagnostic result. Outputs can vary even with identical settings.
4. In RAG Studio use Collections and Knowledge Sources to register authorized input, configure automatic extraction, chunk size and overlap, and synchronize. Use Knowledge Home for embedding configuration and index building. Keyword uses the existing local full-text index. Hybrid and Semantic require the existing embedding service. Save a source and filters. Start with `[{"query":"deployment"}]`. Inspect the returned excerpt, version, path, offset and chunk. Add exact document paths in sources to enable precision and recall. Optional citations check membership among retrieved documents. Facts check literal coverage, and answer word overlap is a weak indicator. These checks cannot establish truth or exclude hallucinations. Re-save after changing an indexed source or provider.
5. Agent Engineering opens the existing Agent Manager, grants, knowledge, memory, workflow and monitoring tools. Configure agent versions and explicit tool assignments there. Traces preserve the original decisions and objective identifiers. Existing plugin tools remain subject to their grants.
6. Starters opens seven templates. Summary, local summary and structured extraction require a configured chat model. The retrieval starter works offline after indexing. The agent starters create supervised plans using one or two agents granted hash.text. The workflow starter saves a Studio graph for a model-enabled agent granted hash.text and agent.model. Review the resulting plan, workflow and any model request before executing.

## Public integration surface

The sample under examples/ai_project uses only the documented CLI. Copy the directory to a private working project. Register the copy and index release.md using a Directory source with Markdown enabled. Replace the IDs and CLI path below. Export another saved configuration from Prompt Studio or RAG Studio to reuse the structure. Keep exports private and out of repository history.

```powershell
$cli = 'C:\path\to\PASCAL\pascal.exe'
& $cli projects list
$project = 'replace-with-the-project-id'
python .\run.py $project library --cli $cli
python .\run.py $project save --cli $cli
& $cli --project $project approvals review 'replace-with-the-pending-id'
python .\run.py $project save --cli $cli --approval-id 'replace-with-the-approved-id'
python .\run.py $project evaluate --cli $cli --version 1
python .\run.py $project trace --cli $cli
```

For a subsequent save use --previous with the current version. Review each request separately. Use `pascal tools describe` with experiment.library, experiment.open, experiment.save, experiment.search, experiment.run, experiment.result, ops.inspect or ops.report to inspect field definitions. Target one explicit project per invocation. Use --stdin definition for sensitive user input. Model configurations refer to a saved provider and model and never contain a provider key. For applications that need retrieved text as model input, inspect the permitted excerpts before incorporating them into a prompt case. The workstation does not forward retrieved content automatically.
