# 17 Remote Workers

[Handbook](README.md) · [Previous](16-PLUGIN-ECOSYSTEM.md) · [Next](18-OPERATIONS-AND-OBSERVABILITY.md)

[SOURCE VERIFIED] The controller owns enrollment, listener and policy. A worker has a separate home, identity, mapping, grants and receipt database. Use one dedicated account per worker. Pair by trusted controller identity, short-lived invitation and human acceptance. TLS 1.3 server mode allows a client without a certificate for enrollment. Normal polling requires a certificate and application checks. Signed messages and certificate state bind peers. Never copy controller storage into a worker home. [pascal/trust.py L265](../../pascal/trust.py#L265) [pascal/trust.py L274](../../pascal/trust.py#L274) [pascal/trust.py L283](../../pascal/trust.py#L283) [pascal/transport.py L168](../../pascal/transport.py#L168) [pascal/machines.py L134](../../pascal/machines.py#L134) [pascal/worker.py L45](../../pascal/worker.py#L45).

### Operation boundary

The reviewed operations cover system.info, machine.sample, files.hash and hash.text. A file requires a mapped project and constrained relative resource. The central permission, machine grant, worker rights, principal, capability version and current project all matter. Revocation and worker-side denial must be considered independently. A stale heartbeat is availability evidence only. [pascal/remote.py L51](../../pascal/remote.py#L51) [pascal/machines.py L192](../../pascal/machines.py#L192) [pascal/transport.py L61](../../pascal/transport.py#L61) [pascal/worker.py L203](../../pascal/worker.py#L203) [pascal/machines.py L122](../../pascal/machines.py#L122).

[DOCUMENTED] Phase 6 records independent loopback workers and Windows package checks. Shared host, clock and networking leave real routing, firewall, separate machines and Linux runtime unqualified. [docs/PHASE-6-REPORT.md](../../docs/PHASE-6-REPORT.md) [docs/WORKER-SETUP.md](../../docs/WORKER-SETUP.md).

### Maintenance exercise

[INFERRED] Read test_remote beside the worker distribution smoke. Identify which owns enrollment, which observes a packaged process and how duplicate receipts are handled. Draft an offline two-host qualification checklist covering clock skew, trust, revocation, cancellation and reconnect before enabling a real listener.

**Tests to read**  [tests/test_remote.py](../../tests/test_remote.py), [tests/machine_smoke.py](../../tests/machine_smoke.py), [tests/worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 14 · An approved worker sample

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/remote-worker-architecture.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Controller: Select machine.sample through remote.run
    Controller->>Ledger: Persist dispatch evidence
    Worker->>Controller: Poll over authenticated TLS
    Worker->>Ledger: Check local rights and receipt
    Worker->>Controller: Deliver status and outcome
```

1. **Select machine.sample through remote.run**. Validate duration and intended machine. Review the action and both project and controller rights. [pascal/remote.py L112](../../pascal/remote.py#L112)
2. **Persist dispatch evidence**. Bind the remote request to the local execution. A timeout does not prove non-delivery. [pascal/remote.py L141](../../pascal/remote.py#L141)
3. **Poll over authenticated TLS**. Present identity and capabilities. Controller returns eligible work or cancellation state. [pascal/transport.py L132](../../pascal/transport.py#L132)
4. **Check local rights and receipt**. Reject incompatible, revoked or duplicate assignments as appropriate. Execute permitted work locally and track state. [pascal/worker.py L363](../../pascal/worker.py#L363)
5. **Deliver status and outcome**. Update remote evidence. Reconnect and recovery must account for lost replies. The monitor reads these records, not a direct view into every worker process. [pascal/remote.py L424](../../pascal/remote.py#L424)

---

[Handbook](README.md) · [Previous](16-PLUGIN-ECOSYSTEM.md) · [Next](18-OPERATIONS-AND-OBSERVABILITY.md)
