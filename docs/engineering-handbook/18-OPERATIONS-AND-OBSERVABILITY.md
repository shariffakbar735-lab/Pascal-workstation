# 18 Operations and Observability

[Handbook](README.md) · [Previous](17-REMOTE-WORKERS.md) · [Next](19-DATABASE-AND-PERSISTENCE.md)

[SOURCE VERIFIED] Operations combines evidence from the process, system, profile and existing executions. SQLite quick_check(1) and elapsed time produce Healthy, Degraded or Unavailable. psutil supplies process RSS, system CPU and available memory. Tick bounds sampling, configuration controls retention, and log/incident queries scope records by owner, project and machine. A memory delta is not a leak diagnosis. [pascal/operations.py L158](../../pascal/operations.py#L158) [pascal/operations.py L169](../../pascal/operations.py#L169) [pascal/operations.py L204](../../pascal/operations.py#L204) [pascal/operations.py L716](../../pascal/operations.py#L716).

### Evidence and remediation

Correlate run id, parent, attempts, events and op_links before opening a report. A diagnostic is a rule-based interpretation of available evidence. Inspect the scope and time interval before comparing machines. Incidents track a signature and status. Recovery actions have separate eligibility checks. An export can contain sensitive operational metadata even after sanitization. [pascal/operations.py L135](../../pascal/operations.py#L135) [pascal/operations.py L324](../../pascal/operations.py#L324) [pascal/operations.py L378](../../pascal/operations.py#L378) [pascal/operations.py L474](../../pascal/operations.py#L474) [pascal/operations.py L899](../../pascal/operations.py#L899).

[DOCUMENTED] The final report describes coverage limits including incomplete trace and hardware coverage. It does not qualify production fleet monitoring. [docs/PHASE-15-16-REPORT.md](../../docs/PHASE-15-16-REPORT.md).

### Maintenance exercise

[INFERRED] Start with an execution identifier in a test fixture. Reconstruct parent, child and observation links. Remove a sample mentally and decide whether a warning should become unknown. Verify the difference between sparse telemetry and a clean bill of health.

**Tests to read**  [tests/test_operations.py](../../tests/test_operations.py), [tests/operations_smoke.py](../../tests/operations_smoke.py), [tests/operations_upgrade.py](../../tests/operations_upgrade.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 15 · Generate a diagnostic

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/operations-diagnostic.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Operations: Request ops.inspect
    Operations->>Store: Read and collect evidence
    Store->>Operations: Correlate records
    Operations->>Page: Display platform details
```

1. **Request ops.inspect**. Resolve current scope and requested section under operations policy. [pascal/operations.py L77](../../pascal/operations.py#L77)
2. **Read and collect evidence**. Sample local resources and check storage. Persist bounded samples. An unavailable probe must not be reported as zero usage. [pascal/operations.py L169](../../pascal/operations.py#L169)
3. **Correlate records**. Group observations and derive diagnostic entries. Incident persistence has a separate write path. [pascal/operations.py L378](../../pascal/operations.py#L378)
4. **Display platform details**. Render evidence and actions. Generating a report or invoking recovery uses a separate operation. No cloud telemetry service is required for local measurements. [pascal/operations.py L825](../../pascal/operations.py#L825)


## Walkthrough 16 · Restore into a fresh profile

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/backup-restore.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Operations: Request ops.backup
    Operations->>Snapshot: Take a consistent copy
    Snapshot->>User: Preview a selected file
    User->>Snapshot: Confirm restore
    Snapshot->>User: Return the target profile
```

1. **Request ops.backup**. Use Global scope and the reviewed backup operation. A worker database and external services require their own backup plans. [pascal/operations.py L1053](../../pascal/operations.py#L1053)
2. **Take a consistent copy**. SQLite backup captures the database. Enforce the size bound, encrypt with a profile key and verify the saved snapshot. [pascal/snapshots.py L82](../../pascal/snapshots.py#L82)
3. **Preview a selected file**. Authenticate content and obtain a preview token. Stop if the key is unavailable or digest changes. [pascal/snapshots.py L133](../../pascal/snapshots.py#L133)
4. **Confirm restore**. Recheck token and digest. Take a safety snapshot. Preferences mode changes settings in place. Full restore writes a separate directory and restore.paused marker. [pascal/snapshots.py L183](../../pascal/snapshots.py#L183)
5. **Return the target profile**. Keep schedules paused. Original project paths still point at real directories. Verify offline before opening. Vault, repository and external service data are separate. [pascal/snapshots.py L178](../../pascal/snapshots.py#L178)


## Recovery controls and limits

[SOURCE VERIFIED] Configuration uses revision checks. Sampling interval accepts 10–3600, retention 30–1000, trials 5–500, scheduled backup hours 0–720 and copies 1–30. Monitor mode rejects recovery. Supervised and Policy paths still enforce action rules. Rollback here refers to saving an earlier configuration, while reloading plugins revalidates existing live state. Verification attempts have a limit. Inspect the exact branch before interpreting a button as service repair. [pascal/operations.py L903](../../pascal/operations.py#L903) [pascal/operations.py L948](../../pascal/operations.py#L948).

---

[Handbook](README.md) · [Previous](17-REMOTE-WORKERS.md) · [Next](19-DATABASE-AND-PERSISTENCE.md)
