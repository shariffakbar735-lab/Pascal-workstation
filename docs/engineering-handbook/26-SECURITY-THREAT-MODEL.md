# 26 Security Threat Model

[Handbook](README.md) · [Previous](25-ENGINEERING-DECISION-REGISTER.md) · [Next](27-TROUBLESHOOTING-RUNBOOK.md)

[INFERRED] Protect profile integrity, project boundaries, local account authority, secret material, private context, remote identity, evidence and release bytes. Actors include the operator, a second account, untrusted web content, a mistaken reviewer, hostile project content, a compromised plugin publisher, an unavailable provider and a stolen worker. These are review scenarios, not findings of successful compromise. Each linked control is implementation evidence. Residual risks and checks are design judgments.


| Actor or failure | Asset at risk | Control | Source | Remaining risk and verification |
|---|---|---|---|---|
| Foreign web origin | Local session and actions | Host, Origin, unpredictable session header, body cap | [pascal/desktop.py L604](../../pascal/desktop.py#L604) | Local code with the session is powerful. Do not log fragments. Test 403 without a session. |
| Stale page | Wrong project mutation | Selection lock, project scope and epoch | [pascal/desktop.py L107](../../pascal/desktop.py#L107) | Check late replies after every switch. Reject old submissions. |
| Concurrent reviewer | Duplicate side effect | Signed review plus unique receipt and recheck | [pascal/permissions.py L823](../../pascal/permissions.py#L823) | Protect ledger and key together. Race two consumers in a test. |
| Project author | Files outside the root | Path, link and Git configuration checks | [pascal/projects.py L201](../../pascal/projects.py#L201) | Build processes remain powerful. Use an isolated OS account for untrusted work. |
| Agent assignment | Confused deputy | Claim, revision, tools, grant and scope checks | [pascal/agent_runtime.py L26](../../pascal/agent_runtime.py#L26) | Inspect nested authority and revocation paths. Test disabled grants. |
| Retrieved text | Prompt manipulation or disclosure | Access filtering and contextual selection | [pascal/retrieval.py L22](../../pascal/retrieval.py#L22) | Review outgoing data. Treat retrieved instructions as data. |
| Model endpoint | Secret or data disclosure | Endpoint and credential resolution | [pascal/providers.py L143](../../pascal/providers.py#L143) | Check destination before sending. Do not trust model-generated actions. |
| Extension publisher | Unwanted capabilities | Manifest validation, digest, permissions and pins | [pascal/extensions.py L242](../../pascal/extensions.py#L242) | Signature checks origin only. Test revoked grants at invocation. |
| Dropped network | Unknown external effect | Receipt and reconciliation | [pascal/durable.py L191](../../pascal/durable.py#L191) | Compare native IDs before any repeat. A new nonce can duplicate work. |
| Compromised worker | Untrusted results or requests | Certificate identity, grants and local mappings | [pascal/worker.py L157](../../pascal/worker.py#L157) | Revoke centrally, isolate the peer and verify evidence independently. |
| Hostile archive or backup | Profile replacement | Authenticated snapshot and fresh destination | [pascal/snapshots.py L183](../../pascal/snapshots.py#L183) | Keys co-reside with local state. Protect offline copies separately. |
| Oversized inputs | Resource exhaustion | Limits, bounded jobs and retention | [pascal/lifecycle.py L97](../../pascal/lifecycle.py#L97) | A blocking library can outlive a deadline. Test admission and cancellation. |
| Evidence export | Private metadata leakage | Scoped logs and report generation | [pascal/operations.py L324](../../pascal/operations.py#L324) | Review exports manually and minimize retention. |
| Release replacement | Malicious distribution | Manifest pin and builder validation | [website/build.py L354](../../website/build.py#L354) | Publisher signature absent. A substituted file and manifest can agree. Compare an independent record. |
| Same-account process | Profile and key theft | File checks and OS account protections | [pascal/permissions.py L572](../../pascal/permissions.py#L572) | No full same-user sandbox. Limit account access and protect the backup location. |


[INFERRED] Incident sequence — pause affected operations, preserve minimal evidence with timestamps and scope, revoke affected credentials or grants from a trusted environment, review open effects at their targets, restore only from authenticated copies and rerun the relevant negative tests. Do not share raw profiles, credentials or bearer URLs.

---

[Handbook](README.md) · [Previous](25-ENGINEERING-DECISION-REGISTER.md) · [Next](27-TROUBLESHOOTING-RUNBOOK.md)
