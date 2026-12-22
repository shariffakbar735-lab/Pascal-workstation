# 05 Core Execution Engine

[Handbook](README.md) · [Previous](04-APPLICATION-STARTUP.md) · [Next](06-PERMISSIONS-AND-SECURITY.md)

[SOURCE VERIFIED] Follow a harmless `hash.text` request. Registration separates the Tool description from its callable. The decorator rejects duplicate identifiers, records fields, output kind, network and automation metadata, version and platform information. Registry.get can resolve installed scoped contributions. A visible catalogue omits some internal operations. A hidden entry is still subject to authorization. [pascal/engine.py L16](../../pascal/engine.py#L16) [pascal/engine.py L98](../../pascal/engine.py#L98) [pascal/engine.py L131](../../pascal/engine.py#L131).

### Contract and scheduling

ExecutionRequest carries source, optional timeout, approval and retry identifiers and plugin attribution. prepare resolves the handler and freezes what will execute. _dispatch validates field names, string sizes, defaults, choices and required values, establishes a caller, checks nested execution and constructs the action. The result must match object, array or text and serialize without nonfinite numbers. Distinguish validation failure, authorization unavailability, handler error, invalid output, timeout, explicit cancellation and interruption. Observer failure logs a warning. History failure must preserve the primary result or exception. [pascal/engine.py L151](../../pascal/engine.py#L151) [pascal/engine.py L233](../../pascal/engine.py#L233) [tests/test_execution_contract.py L127](../../tests/test_execution_contract.py#L127).

A direct CLI call runs synchronously. Jobs separates submission from collection for the desktop. Parent, root and step context let a workflow correlate children without reducing them to a single undifferentiated status. Run records and sequenced events survive the process. The live result cache is a different resource. Compare [pascal/cli.py L251](../../pascal/cli.py#L251), [pascal/jobs.py L29](../../pascal/jobs.py#L29), [pascal/jobs.py L103](../../pascal/jobs.py#L103), [pascal/automation.py L50](../../pascal/automation.py#L50) and [pascal/lifecycle.py L195](../../pascal/lifecycle.py#L195).

### Stop, retry and restart

Run.check, checkpoint, progress and remaining provide cooperative control. A blocking dependency needs its own timeout or termination implementation. Cancellation traverses child and retry edges. Recovery tests ownership and distinguishes lost work from effects needing reconciliation. A late confirmed result can matter after cancellation. Use run_reconcile only with independent target evidence. Idempotency keys reserve attempts. Retry requires an eligible earlier attempt, matching digest and policy, available budget and no prior retry child. A new key can still repeat an external effect. [pascal/lifecycle.py L551](../../pascal/lifecycle.py#L551) [pascal/lifecycle.py L618](../../pascal/lifecycle.py#L618) [pascal/lifecycle.py L660](../../pascal/lifecycle.py#L660) [pascal/lifecycle.py L274](../../pascal/lifecycle.py#L274) [pascal/engine.py L308](../../pascal/engine.py#L308).

Read each limit below as default, minimum and maximum. The SAFE set is deliberately enumerated. The transition map is the authoritative list of allowed next states. OPEN describes review waiting. FINAL does not include unknown_outcome.

### Maintenance exercise

[INFERRED] In a disposable profile follow a duplicate submission through run_keys. Compare parent_run_id, root_id and retry_of. Predict the second response before reading test_key_is_durable_and_concurrent_duplicate_is_refused. Never add a mutation to SAFE just to make retry convenient.

**Tests to read**  [tests/test_execution_contract.py](../../tests/test_execution_contract.py), [tests/test_lifecycle.py](../../tests/test_lifecycle.py), [tests/test_workstation.py](../../tests/test_workstation.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


[pascal/lifecycle.py L23-L80](../../pascal/lifecycle.py#L23-L80)

```python
LIMITS = {
    "workers": (4, 1, 16),
    "queue": (32, 0, 256),
    "timeout": (1800, 1, 86400),
    "retries": (0, 0, 5),
    "backoff_ms": (250, 10, 10000),
    "retention": (2000, 10, 50000),
}
SAFE = frozenset(
    {
        "hash.text",
        "files.hash",
        "files.inspect",
        "files.list",
        "json.format",
        "text.transform",
        "encoding.convert",
        "ip.calculate",
        "python.syntax",
        "system.info",
        "network.interfaces",
    }
)
FINAL = {"cancelled", "completed", "failed", "interrupted"}
OPEN = {"awaiting_approval", "approved"}
TRANSITIONS = {
    "created": {"queued", "failed", "interrupted"},
    "queued": {"validating", "cancelling", "failed", "interrupted"},
    "validating": {
        "running",
        "awaiting_approval",
        "approved",
        "cancelling",
        "failed",
        "interrupted",
    },
    "awaiting_approval": {"approved", "cancelled", "failed"},
    "approved": {
        "running",
        "completed",
        "failed",
        "cancelled",
        "cancelling",
        "interrupted",
    },
    "running": {"cancelling", "completed", "failed", "interrupted", "unknown_outcome"},
    "cancelling": {
        "cancelled",
        "completed",
        "failed",
        "interrupted",
        "unknown_outcome",
    },
    "interrupted": {"unknown_outcome"},
    "unknown_outcome": {"recovery_required"},
    "recovery_required": {"completed", "failed"},
}
BUSY = "(state IN ('queued','validating','running','cancelling') OR (state='approved' AND effect IS NOT NULL))"
```

[I Tool Catalogue](appendices/I-TOOL-CATALOGUE.md) lists the captured built-ins.


## Walkthrough 4 · Click Run on a text hash

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/execution-lifecycle.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Page: Submit a field form
    Page->>Desktop: Send submit_run
    Desktop->>Jobs: Schedule an ExecutionRequest
    Jobs->>Engine: Invoke prepared work
    Engine->>Jobs: Validate and retain the result
    Page->>Jobs: Poll run_result
```

1. **Submit a field form**. A generated tool view collects text and options. Metadata drives the control types. [pascal/ui/app.js L434](../../pascal/ui/app.js#L434)
2. **Send submit_run**. requestDesktop translates run into submit_run. Data includes id and args. HTTP rejection and JSON error replies have distinct paths. [pascal/ui/app.js L142](../../pascal/ui/app.js#L142)
3. **Schedule an ExecutionRequest**. The server sets source GUI and session, accepts optional timeout and idempotency key and returns a run identifier. [pascal/desktop.py L223](../../pascal/desktop.py#L223)
4. **Invoke prepared work**. Admission and transitions update runs and run_events. The engine checks normalized fields and local capability policy before the hash handler. This example needs no external service. [pascal/engine.py L275](../../pascal/engine.py#L275)
5. **Validate and retain the result**. Serialize the result, record the outcome and preserve stable failure codes if validation fails. [pascal/engine.py L312](../../pascal/engine.py#L312)
6. **Poll run_result**. collectRun waits 250 ms between unfinished replies and updates status. Return result.value to the renderer or raise the structured error. [pascal/ui/app.js L117](../../pascal/ui/app.js#L117)


## Compute the answer by hand

[SOURCE VERIFIED] For the input `{"text":"PASCAL"}`, hash.text supplies the default sha256 algorithm, encodes the text and returns a hexadecimal string. The engine checks that the tool declared text. It rejects extra keys, non-string fields and a value over 1,000,000 Python characters. The HTTP request size is independently bounded in bytes. A non-ASCII input can therefore meet one bound and fail the other. [pascal/toolkit.py L176](../../pascal/toolkit.py#L176) [pascal/engine.py L250](../../pascal/engine.py#L250) [pascal/desktop.py L616](../../pascal/desktop.py#L616). See chapter 33 for the observed CLI response.

---

[Handbook](README.md) · [Previous](04-APPLICATION-STARTUP.md) · [Next](06-PERMISSIONS-AND-SECURITY.md)
