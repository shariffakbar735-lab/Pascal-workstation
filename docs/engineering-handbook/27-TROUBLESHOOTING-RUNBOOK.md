# 27 Troubleshooting Runbook

[Handbook](README.md) · [Previous](26-SECURITY-THREAT-MODEL.md) · [Next](28-DEVELOPER-LEARNING-ROADMAP.md)

[INFERRED] Start with evidence preservation. Commands below assume a separate study environment and reviewed copies. Commands beginning python -m pascal can initialize and migrate the selected profile. Never use them to inspect the only copy of a failed migration. Set $id to the relevant scoped identifier, $db to an offline copy and use the correct port or stack for your environment. See [B All Important Commands](appendices/B-ALL-IMPORTANT-COMMANDS.md) for command safety. Redact credentials, paths, browser URLs and private text from logs. Phase 11.1 is a documented example of a successful run with the wrong data. Check intermediate values as well as status. [docs/PHASE-11.1-REPORT.md L15](../../docs/PHASE-11.1-REPORT.md#L15).


## 1 · Application does not launch

**Symptom** — No window appears. **Likely cause** — Missing import or rejected profile schema.

```powershell
python -m pascal gui
```

**Evidence and recovery** — Read console and startup_failure activity. Try a fresh study profile. Preserve the original. [pascal/desktop.py L656](../../pascal/desktop.py#L656)

**Avoid** — Deleting the profile. **Prevention** — Check dependency and migration tests before release.


## 2 · Desktop window is blank

**Symptom** — Empty content pane. **Likely cause** — Static files absent or boot failed.

```powershell
Test-Path .\pascal\ui\index.html
```

**Evidence and recovery** — Compare the browser console and first state response. Verify packaged UI tree. [pascal/ui/app.js L894](../../pascal/ui/app.js#L894)

**Avoid** — Sharing the session URL. **Prevention** — Check assets in extracted ZIP.


## 3 · WebView2 failure

**Symptom** — Native view fails while browser works. **Likely cause** — WebView2 or host runtime missing.

```powershell
python -m pascal gui --browser
```

**Evidence and recovery** — Compare console with Windows Application events. Repair approved runtime through managed distribution. [pascal/desktop.py L669](../../pascal/desktop.py#L669)

**Avoid** — Disabling browser protections. **Prevention** — Test a clean Windows image.


## 4 · Backend API fails

**Symptom** — 403 or ok false. **Likely cause** — Expired launch, origin mismatch or application exception.

```powershell
python -m pascal tools list
```

**Evidence and recovery** — Compare HTTP status with JSON error. Relaunch through the proper launcher. [pascal/desktop.py L603](../../pascal/desktop.py#L603)

**Avoid** — Reusing an old token. **Prevention** — Keep current epoch and local session checks.


## 5 · Port conflicts

**Symptom** — Listener bind error. **Likely cause** — Another listener or fixed port reserved.

```powershell
Get-NetTCPConnection -State Listen
```

**Evidence and recovery** — Read bind error and owning process. Desktop normally chooses a free port. Check controller and Durable ports separately. [pascal/desktop.py L640](../../pascal/desktop.py#L640)

**Avoid** — Killing unrelated processes. **Prevention** — Record service port allocation.


## 6 · Missing Python dependencies

**Symptom** — Module import fails. **Likely cause** — Wrong interpreter or incomplete venv.

```powershell
python -m pip check
```

**Evidence and recovery** — Read first traceback and resolve requirements in a clean environment. [requirements.txt](../../requirements.txt)

**Avoid** — Changing system Python globally. **Prevention** — Record resolved versions.


## 7 · Tool registry errors

**Symptom** — Unknown tool or duplicate ID. **Likely cause** — Missing registrar import or disabled scoped plugin.

```powershell
python -m pascal tools describe hash.text
```

**Evidence and recovery** — Inspect startup exception and catalogue. Verify imports and plugin state. [pascal/engine.py L98](../../pascal/engine.py#L98)

**Avoid** — Mutating REGISTRY by hand. **Prevention** — Test cold starts in CLI and GUI.


## 8 · Permission denied

**Symptom** — Action denied. **Likely cause** — Policy switch, stale scope or absent grant.

```powershell
python -m pascal runs list
```

**Evidence and recovery** — Read the error code and scoped policy. Ask for only the required authorized grant. [pascal/permissions.py L556](../../pascal/permissions.py#L556)

**Avoid** — Turning off protection. **Prevention** — Test the negative permission path.


## 9 · Approval expired

**Symptom** — Approval no longer usable. **Likely cause** — Timeout, policy change or prior consumption.

```powershell
python -m pascal approvals list
```

**Evidence and recovery** — Review status and receipt. Request a fresh decision for a still-needed unchanged action. [pascal/permissions.py L708](../../pascal/permissions.py#L708)

**Avoid** — Editing expiry or ledger. **Prevention** — Check clock and complete reviews promptly.


## 10 · Execution stuck

**Symptom** — No new progress. **Likely cause** — Queued, awaiting approval or blocked dependency.

```powershell
python -m pascal runs events $id
```

**Evidence and recovery** — Inspect the latest event, parent, limits and review state. Resolve a prerequisite first. [pascal/lifecycle.py L723](../../pascal/lifecycle.py#L723)

**Avoid** — Submitting another mutation. **Prevention** — Report checkpoints and deadlines.


## 11 · Execution cancellation failure

**Symptom** — Run stays cancelling. **Likely cause** — Blocked external process or post-effect race.

```powershell
python -m pascal runs show $id
```

**Evidence and recovery** — Review child events and actual target outcome. Wait for safe shutdown then reconcile. [pascal/lifecycle.py L551](../../pascal/lifecycle.py#L551)

**Avoid** — Calling a lost reply a rollback. **Prevention** — Test cancellation inside blocking adapters.


## 12 · Database migration failure

**Symptom** — Startup refuses schema. **Likely cause** — Unsupported version or incomplete upgrade.

```powershell
sqlite3 -readonly "$db" "PRAGMA user_version;"
```

**Evidence and recovery** — Read migration traceback on an offline copy. Return to a matched backup and executable. [pascal/store.py L39](../../pascal/store.py#L39)

**Avoid** — Forcing user_version. **Prevention** — Keep upgrade fixtures.


## 13 · SQLite locking

**Symptom** — Database busy. **Likely cause** — Another writer, migration or journal change.

```powershell
Get-Process -Name pascal*
```

**Evidence and recovery** — Inspect busy error and active jobs. Close owners normally and retry on a protected copy. [pascal/store.py L45](../../pascal/store.py#L45)

**Avoid** — Removing WAL files. **Prevention** — Keep write transactions short.


## 14 · Corrupted or missing data

**Symptom** — Records missing or corrupt. **Likely cause** — Wrong scope, wrong profile or damaged database.

```powershell
sqlite3 -readonly "$db" "PRAGMA integrity_check;"
```

**Evidence and recovery** — Check profile path and scope first. Preserve full closed copy. Verify snapshot authentication and stage fresh restore. [pascal/snapshots.py L133](../../pascal/snapshots.py#L133)

**Avoid** — Repairing the only copy. **Prevention** — Practice restoration including keys.


## 15 · Provider authentication failure

**Symptom** — Provider returns authentication error. **Likely cause** — Missing scoped vault item or revoked access.

```powershell
python -m pip show keyring
```

**Evidence and recovery** — Use redacted Setup Center status. Verify selected account and reauthorize through the provider UI. [pascal/providers.py L322](../../pascal/providers.py#L322)

**Avoid** — Printing secrets or headers. **Prevention** — Test scoped credential references.


## 16 · Model unavailable

**Symptom** — Model refused. **Likely cause** — Assignment stale, unsupported capability or model withdrawn.

```powershell
python -m pascal agents list
```

**Evidence and recovery** — Inspect saved identifier, capability metadata and error category. Select an approved available model. [pascal/providers.py L261](../../pascal/providers.py#L261)

**Avoid** — Assuming all compatible APIs support every option. **Prevention** — Validate fixtures and assignments.


## 17 · Ollama connection failure

**Symptom** — Local server unreachable. **Likely cause** — Listener absent or mismatched endpoint.

```powershell
Get-NetTCPConnection -LocalPort 11434 -State Listen
```

**Evidence and recovery** — Check local service log and configured port. Start the approved existing service if intended. [pascal/providers.py L17](../../pascal/providers.py#L17)

**Avoid** — Opening a public listener. **Prevention** — Verify local base before setup.


## 18 · RAG ingestion failure

**Symptom** — No indexed document. **Likely cause** — Excluded path, oversized file or extraction error.

```powershell
python -m pascal knowledge home
```

**Evidence and recovery** — Check kb_errors and source status. Test one authorized small text file. [pascal/knowledge.py L590](../../pascal/knowledge.py#L590)

**Avoid** — Broadening access globally. **Prevention** — Record filters and profile identity.


## 19 · Agent execution failure

**Symptom** — Task blocked or denied. **Likely cause** — Unmet dependency or changed agent configuration.

```powershell
python -m pascal objectives $id
```

**Evidence and recovery** — Inspect graph, agent events, outstanding review and prior evidence. Retry only if eligible. [pascal/orchestration.py L616](../../pascal/orchestration.py#L616)

**Avoid** — Bypassing graph validation. **Prevention** — Save versioned assignments.


## 20 · Durable API failure

**Symptom** — Workflow API unavailable. **Likely cause** — Service down or wrong port.

```powershell
Get-NetTCPConnection -LocalPort 8001 -State Listen
```

**Evidence and recovery** — Read API and Studio receipt evidence. Verify version and reconcile the same submission. [pascal/durable.py L134](../../pascal/durable.py#L134)

**Avoid** — Issuing a new nonce immediately. **Prevention** — Check task registry and version before publish.


## 21 · PostgreSQL connection failure

**Symptom** — External database unavailable. **Likely cause** — Service configuration or schema mismatch.

```powershell
docker compose -f build/durable11/docker-compose.yml -p pascalstudy ps
```

**Evidence and recovery** — Read redacted PostgreSQL and API service logs for the matching stack. Verify service migrations. [build/durable11/backend/app/db.py](../../build/durable11/backend/app/db.py)

**Avoid** — Dropping volumes. **Prevention** — Back up the external database independently.


## 22 · Worker disconnection

**Symptom** — Worker stale. **Likely cause** — Clock, trust, revoked certificate or route failure.

```powershell
python -m pascal.worker status
```

**Evidence and recovery** — Inspect Machine Manager and worker receipts. Verify clocks, enrollment and authorized connectivity. [pascal/transport.py L132](../../pascal/transport.py#L132)

**Avoid** — Disabling certificate checks. **Prevention** — Test reconnection and rotation.


## 23 · Plugin validation failure

**Symptom** — Package rejected. **Likely cause** — Bad schema, dependency or signature.

```powershell
python -m pascal_sdk check my-label/plugin.json
```

**Evidence and recovery** — Read validation error, compare trusted fingerprint and rebuild from reviewed source. [pascal/market.py L133](../../pascal/market.py#L133)

**Avoid** — Bypassing signature validation. **Prevention** — Check versions and grants before update.


## 24 · GitHub authentication failure

**Symptom** — GitHub command fails. **Likely cause** — Wrong account or insufficient repository access.

```powershell
gh auth status
```

**Evidence and recovery** — Read CLI error privately. Verify the exact repository and sign in through approved browser flow. [website/pages.py L40](../../website/pages.py#L40)

**Avoid** — Printing authentication tokens. **Prevention** — Check account and scope before release.


## 25 · Network tool failure

**Symptom** — Observation unavailable. **Likely cause** — Unsupported OS data or blocked policy.

```powershell
python -m pascal lab.history
```

**Evidence and recovery** — Read report metadata and availability reason. Compare offline fixtures only. [pascal/lab.py L184](../../pascal/lab.py#L184)

**Avoid** — Escalating privileges to force results. **Prevention** — Expose unsupported states distinctly.


## 26 · Packaging failure

**Symptom** — Missing executable or asset. **Likely cause** — Wrong spec, dependency or output root.

```powershell
python -m pip show pyinstaller
```

**Evidence and recovery** — Read build warnings and compare collection paths. Rebuild in a clean copy. [PASCAL.spec](../../PASCAL.spec)

**Avoid** — Deleting preserved releases. **Prevention** — Run extracted-package smoke tests.


## 27 · Installer failure

**Symptom** — Setup refuses to proceed. **Likely cause** — Digest mismatch, downgrade, occupied target or policy.

```powershell
Get-AuthenticodeSignature .\dist\Phase-15-16\PASCAL-Setup-Windows-x64.exe
```

**Evidence and recovery** — Inspect Windows policy and setup error. Verify release hash and registered version. [packaging/windows/workstation.iss](../../packaging/windows/workstation.iss)

**Avoid** — Bypassing managed security policy. **Prevention** — Test clean account install and upgrade.


## 28 · Website deployment failure

**Symptom** — Pages shows old revision. **Likely cause** — Wrong branch, output checkout or failed build.

```powershell
git -C website/publish status --short --branch
```

**Evidence and recovery** — Compare commit, Pages build log and configured source. Restore approved content through review. [website/DEPLOYMENT.md](../../website/DEPLOYMENT.md)

**Avoid** — Force pushing. **Prevention** — Check deployment revision after publishing.


## 29 · Broken download links

**Symptom** — Download missing or wrong hash. **Likely cause** — Stale manifest, filename case or incomplete deployment.

```powershell
Get-FileHash .\website\dist\downloads\* -Algorithm SHA256
```

**Evidence and recovery** — Compare release.json, local files and published paths. Stop distribution on mismatch. [website/build.py L343](../../website/build.py#L343)

**Avoid** — Executing mismatched files. **Prevention** — Gate every package on a hash check.

---

[Handbook](README.md) · [Previous](26-SECURITY-THREAT-MODEL.md) · [Next](28-DEVELOPER-LEARNING-ROADMAP.md)
