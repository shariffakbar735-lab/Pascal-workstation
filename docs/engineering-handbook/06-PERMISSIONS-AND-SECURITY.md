# 06 Permissions and Security

[Handbook](README.md) · [Previous](05-CORE-EXECUTION-ENGINE.md) · [Next](07-PROJECTS-AND-ISOLATION.md)

[SOURCE VERIFIED] An authorization decision has three gates. First describe the actual target and required capabilities. Then check live policy and, when necessary, obtain a review bound to the specific action. Finally validate the consumed receipt and current target at execution. [pascal/permissions.py L263](../../pascal/permissions.py#L263) [pascal/permissions.py L751](../../pascal/permissions.py#L751) [pascal/permissions.py L847](../../pascal/permissions.py#L847). Caller.local binds an account and optional session. Delegated agent and worker claims come from execution context. A client setting approved cannot invent reviewer rights. [pascal/permissions.py L78](../../pascal/permissions.py#L78) [pascal/permissions.py L169](../../pascal/permissions.py#L169) [pascal/engine.py L47](../../pascal/engine.py#L47).

### Policy and integrity

Network and system modification switches must be Boolean. Global and selected project permissions intersect. Policy version includes the global revision and project revision when selected. A changed policy cancels outstanding authorization on refresh. Action carries tool/version, target, capabilities, level and project binding. Canonical encoding and a keyed fingerprint bind the values. Review previews use AES-GCM. Signatures and receipt checks guard approval rows. The 32-byte .approval-key lives with the profile. A missing key with existing ledger or objective state is a recovery problem. Do not regenerate it. [pascal/permissions.py L526](../../pascal/permissions.py#L526) [pascal/permissions.py L606](../../pascal/permissions.py#L606) [pascal/permissions.py L572](../../pascal/permissions.py#L572) [pascal/permissions.py L662](../../pascal/permissions.py#L662).

### Human and delegated authority

A direct user can inspect and decide via Reviewer. A review token links the decision to what was inspected. Pending and approved records expire after 300 seconds from creation, or fail on invalid clock ordering. Rejection, cancellation and consumption end reuse. Supervised tasks can pause. Automatic scheduling still has capability, tool and delegation limits. There is no blanket autonomous bypass. Plugin declarations and remote grants add gates. Same-account code with file and key access remains trusted. [pascal/permissions.py L22](../../pascal/permissions.py#L22) [pascal/permissions.py L708](../../pascal/permissions.py#L708) [pascal/permissions.py L951](../../pascal/permissions.py#L951) [pascal/extensions.py L242](../../pascal/extensions.py#L242) [pascal/worker.py L157](../../pascal/worker.py#L157).

### Maintenance exercise

[INFERRED] In the approval tests compare two identical consumers with a request for a changed resource. Check the receipt count and the actual handler call count separately. Keep both assertions when introducing another protected operation.

**Tests to read**  [tests/test_permissions.py](../../tests/test_permissions.py), [tests/vault_smoke.py](../../tests/vault_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 5 · Review a protected file copy

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/permissions-lifecycle.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Engine: Request files.copy
    Engine->>Ledger: Issue a pending action
    Ledger->>Page: Display the review
    Page->>Reviewer: Inspect and decide
    Page->>Engine: Resubmit with approval_id
    Engine->>Filesystem: Recheck and copy
```

1. **Request files.copy**. Resolve paths and capabilities from the normalized request. Disabled modifications end the request before review. [pascal/permissions.py L263](../../pascal/permissions.py#L263)
2. **Issue a pending action**. Persist the signed request, run binding and encrypted preview. A PendingApproval propagates the review identifier. [pascal/permissions.py L751](../../pascal/permissions.py#L751)
3. **Display the review**. The bridge returns ok false with review metadata. Only supported interactive paths prompt automatically. [pascal/ui/app.js L145](../../pascal/ui/app.js#L145)
4. **Inspect and decide**. Verify identity and scope, then validate the review token. Denial or expiry prevents dispatch. [pascal/permissions.py L951](../../pascal/permissions.py#L951)
5. **Resubmit with approval_id**. Verify action equality and status. Consume in a write transaction with a unique receipt so competing consumers cannot both execute. [pascal/permissions.py L823](../../pascal/permissions.py#L823)
6. **Recheck and copy**. Check live policy, expiry and resource identity. Only then call the local handler. Return the result or surface uncertainty on a late failure. No network transport is part of this example. [pascal/engine.py L288](../../pascal/engine.py#L288)

---

[Handbook](README.md) · [Previous](05-CORE-EXECUTION-ENGINE.md) · [Next](07-PROJECTS-AND-ISOLATION.md)
