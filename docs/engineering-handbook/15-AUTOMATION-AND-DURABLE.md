# 15 Automation and Durable

[Handbook](README.md) · [Previous](14-INFRASTRUCTURE-WORKSPACE.md) · [Next](16-PLUGIN-ECOSYSTEM.md)

[SOURCE VERIFIED] There are three paths. A stored workflow.run sequence iterates tools. Studio local mode compiles a bounded graph into the coordinator. Durable mode translates native tasks into an external service definition. Studio saves versions and scoped submission receipts. Triggers have their own state. A local graph validates 1–16 nodes and distinguishes control dependencies from data references. Use `$input`, `$var:name` or a direct dependency such as `$format` only in permitted data positions. [pascal/automation.py L50](../../pascal/automation.py#L50) [pascal/studio.py L189](../../pascal/studio.py#L189) [pascal/studio.py L349](../../pascal/studio.py#L349) [pascal/studio.py L378](../../pascal/studio.py#L378) [pascal/studio.py L540](../../pascal/studio.py#L540).

### Why the original template passed

[DOCUMENTED] A mixed-case input pAsCaL produced pAsCaL! because the second node read the original value. Uppercase test data hid that difference. Phase 11.1 recorded PASCAL! and an additional trim, uppercase and wrap chain yielding [STUDY]. Earlier saved copies were deliberately preserved. [docs/PHASE-11.1-REPORT.md L15](../../docs/PHASE-11.1-REPORT.md#L15) [docs/PHASE-11.1-REPORT.md L34](../../docs/PHASE-11.1-REPORT.md#L34).

[SOURCE VERIFIED] depends establishes order. Native config.source selects previous_outputs by earlier key. Absent source intentionally selects original workflow input. Bare format is correct in the native configuration. $format belongs to local Studio. The adapter rejects self, forward and unknown keys. Edit the report node and save a new version to correct a legacy copy. [pascal/durable.py L25](../../pascal/durable.py#L25) [build/durable11/backend/app/tasks.py L186](../../build/durable11/backend/app/tasks.py#L186) [tests/test_studio.py L279](../../tests/test_studio.py#L279).

### The service boundary

The integration uses Python HTTP to loopback /api/v1, default UI port 8001. It validates task compatibility, publishes a version and associates a nonce with a native idempotency key. Timeline and attempts are fetched separately and checked against the receipt. Preserve the original submission when a response is lost. A replacement nonce risks a second operation. The adjacent checkout implements PostgreSQL state, a queue and worker leases. A PASCAL process restart cannot restore an unavailable database. [pascal/durable.py L96](../../pascal/durable.py#L96) [pascal/durable.py L134](../../pascal/durable.py#L134) [pascal/durable.py L191](../../pascal/durable.py#L191) [build/durable11/backend/app/engine.py L106](../../build/durable11/backend/app/engine.py#L106) [build/durable11/backend/app/queue.py](../../build/durable11/backend/app/queue.py) [build/durable11/docker-compose.yml](../../build/durable11/docker-compose.yml).

### Maintenance exercise

[INFERRED] Read test_durable_preserves_input_selection_across_saved_versions and predict both outputs for mixed case. Then trace the actual three-node local run below. Compare the two different reference grammars before debugging the service.

**Tests to read**  [tests/test_studio.py](../../tests/test_studio.py), [tests/studio_smoke.py](../../tests/studio_smoke.py), [tests/studio_durable_smoke.py](../../tests/studio_durable_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


### Bundled native definition

[docs/PHASE-11-DURABLE-EXAMPLE.json L1-L24](../../docs/PHASE-11-DURABLE-EXAMPLE.json#L1-L24)

```json
{
  "name": "Durable text processing",
  "mode": "Durable",
  "nodes": [
    {
      "id": "format",
      "kind": "text.transform",
      "args": {
        "mode": "upper"
      }
    },
    {
      "id": "report",
      "kind": "text.concatenate",
      "args": {
        "suffix": "!",
        "source": "format"
      },
      "depends": [
        "format"
      ]
    }
  ]
}
```

### Reproduce the local three-step execution

[TEST VERIFIED] From the project root with the prepared Python environment, run this PowerShell block. It creates and removes its own fresh temporary profile. The Desktop dispatch is real. No webview, external Durable server or model is involved.

```powershell
@'
import os, tempfile, time, uuid
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ['PASCAL_DATA_DIR'] = str(Path(tmp) / 'fresh')
    from pascal.desktop import Desktop
    from pascal import store
    app = Desktop()
    try:
        call = app.dispatch
        doc = dict(name='Handbook trial', nodes=[
            dict(id='start',kind='input'),
            dict(id='format',kind='transform',args=dict(mode='upper',value='$start'),depends=['start']),
            dict(id='report',kind='output',args=dict(value='$format'),depends=['format'])])
        saved = call('studio',dict(action='save',doc=doc))
        oid = call('studio',dict(action='start',nonce=uuid.uuid4().hex,text='Hello Atlas',**saved))
        for _ in range(200):
            obj = call('objectives',dict(action='inspect',id=oid))
            if obj['finished'] is not None: break
            time.sleep(0.1)
        values = [t['result']['evidence']['observation'] for t in obj['tasks']]
        print(obj['state'],values)
        assert values == ['Hello Atlas','HELLO ATLAS','HELLO ATLAS']
        with store.db() as c:
            print('schema',c.execute('PRAGMA user_version').fetchone()[0],
                  'integrity',c.execute('PRAGMA integrity_check').fetchone()[0],
                  'receipts',c.execute('SELECT count(*) FROM studio_receipts').fetchone()[0])
    finally:
        app.close()
'@ | python -B -
```

```text
completed ['Hello Atlas', 'HELLO ATLAS', 'HELLO ATLAS']
schema 12 integrity ok receipts 1
```


## Walkthrough 12 · Submit a Durable version

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/durable-workflow.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Studio: Save a native workflow
    Studio->>Adapter: Request studio.durable
    Adapter->>API: Validate and publish
    API->>Database: Create a native run
    Worker->>Database: Run eligible work under a lease
    Studio->>API: Read timeline and attempts
```

1. **Save a native workflow**. Validate supported task types, chain order and earlier references. Store the version in Studio. [pascal/studio.py L349](../../pascal/studio.py#L349)
2. **Request studio.durable**. Apply shared tool authorization and scope. Bind the original nonce, port, version and input to a local receipt. [pascal/durable.py L251](../../pascal/durable.py#L251)
3. **Validate and publish**. Compare any matching workflow, validate the definition and use the published native version. An incompatible service fails here. [pascal/durable.py L147](../../pascal/durable.py#L147)
4. **Create a native run**. Submit with the same idempotency key for the same intent. Native run and attempt state live outside workstation SQLite. [build/durable11/backend/app/api.py L180](../../build/durable11/backend/app/api.py#L180)
5. **Run eligible work under a lease**. Check ownership and persist attempts. A crash can require service recovery. External effects are not transactionally rolled back. [build/durable11/backend/app/engine.py L106](../../build/durable11/backend/app/engine.py#L106)
6. **Read timeline and attempts**. Verify the native identity before displaying history. If no run ID was confirmed, use original submission reconciliation. Do not silently run a local substitute. [pascal/durable.py L202](../../pascal/durable.py#L202)


## Scheduling, routing and failover

[SOURCE VERIFIED] A Studio trigger can bind a saved local version to an interval from 60 seconds to a year or a watched project file with no interval. A Durable version requires interactive submission here. A selected extension timer must still match the current catalogue. A local wait checks lifecycle state while sleeping and emits progress. Condition and validation nodes have different failure semantics. [pascal/studio.py L489](../../pascal/studio.py#L489) [pascal/studio.py L540](../../pascal/studio.py#L540) [pascal/studio.py L443](../../pascal/studio.py#L443).

[SOURCE VERIFIED] In the adjacent service checkout the database is authoritative. Redis carries bounded wake notifications. A failed notification leaves committed work discoverable. A failed blocking wait falls back to sleeping for the configured poll period. The worker claims eligible work and checks lease ownership before completing it. PASCAL separately reads a timeline and attempts through HTTP. Redis recovery cannot recreate a lost PostgreSQL database. [build/durable11/backend/app/queue.py L16](../../build/durable11/backend/app/queue.py#L16) [build/durable11/backend/app/queue.py L24](../../build/durable11/backend/app/queue.py#L24) [build/durable11/backend/app/worker.py L137](../../build/durable11/backend/app/worker.py#L137) [build/durable11/backend/app/engine.py L106](../../build/durable11/backend/app/engine.py#L106).

[DOCUMENTED] The original upstream suite recorded 34 passing tests in its separate checkout. This is a different suite from PASCAL discovery. [docs/PHASE-11-REPORT.md L40](../../docs/PHASE-11-REPORT.md#L40).

---

[Handbook](README.md) · [Previous](14-INFRASTRUCTURE-WORKSPACE.md) · [Next](16-PLUGIN-ECOSYSTEM.md)
