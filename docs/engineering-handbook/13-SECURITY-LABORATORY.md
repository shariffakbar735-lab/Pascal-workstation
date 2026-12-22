# 13 Security Laboratory

[Handbook](README.md) · [Previous](12-NETWORK-LABORATORY.md) · [Next](14-INFRASTRUCTURE-WORKSPACE.md)

[SOURCE VERIFIED] Separate evidence collection from human interpretation. security.scope and policy constrain the assessment context. Specialized modules handle local evidence, dependency inventories, defensive protocol observations and public material verification. save persists an assessment and findings. Decisions carry revision and history. Compare relates assessment versions, while a brief presents selected information. A verification label is an operator decision, not an exploit result. [pascal/security.py L270](../../pascal/security.py#L270) [pascal/security.py L350](../../pascal/security.py#L350) [pascal/security.py L628](../../pascal/security.py#L628) [pascal/security.py L719](../../pascal/security.py#L719) [pascal/security.py L778](../../pascal/security.py#L778).

### Review lifecycle

Keep severity, disposition and verification independent. A high-severity item can still need manual review. A finding marked Fixed needs fresh evidence before Verified is meaningful. Validate provenance and inspect redaction before publishing a report to another knowledge scope. Do not store private keys or raw tokens in notes. [pascal/security.py L672](../../pascal/security.py#L672) [pascal/security_reports.py](../../pascal/security_reports.py) [pascal/security_files.py L138](../../pascal/security_files.py#L138) [pascal/security_dependencies.py L103](../../pascal/security_dependencies.py#L103).

[DOCUMENTED] The Phase 14 increment covers local record review, decisions and reports. Apex, autonomous target execution and a dedicated OS sandbox were explicitly outside the delivered implementation. [docs/PHASE-14-REPORT.md L5](../../docs/PHASE-14-REPORT.md#L5).

### Maintenance exercise

[INFERRED] Read the review tests with fabricated local evidence. Record the revision expected for an update, then explain why accepting a stale decision would lose the previous review. Keep any demonstration within synthetic records.

**Tests to read**  [tests/test_security.py](../../tests/test_security.py), [tests/test_security_review.py](../../tests/test_security_review.py), [tests/security_review_smoke.py](../../tests/security_review_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


[pascal/security.py L18-L38](../../pascal/security.py#L18-L38)

```python
GROUP = "Security Laboratory"
RULESET = "8.1"
LEVELS = ["Critical", "High", "Medium", "Low", "Informational"]
STATES = [
    "Open",
    "Acknowledged",
    "In progress",
    "Resolved",
    "Accepted risk",
    "False positive",
    "Fixed",
    "Reassessment required",
    "Verified",
]
VERIFICATION = [
    "Needs Manual Review",
    "Potential",
    "Probable",
    "Confirmed",
    "False Positive",
]
```


## What the observations mean

[SOURCE VERIFIED] The registration map and policy decide which evidence source is allowed. All of the following describe existing review paths. The list is not a procedure for testing a target.

| Tool family | Evidence source | Do not infer | Implementation |
|---|---|---|---|
| Assessment | Supplied package and version against a bounded offline advisory subset | Absence of other advisories or actual exploitability | [pascal/security_dependencies.py L103](../../pascal/security_dependencies.py#L103) |
| Advisory lookup | An optional external public package metadata lookup | Coverage of private packages or the whole project | [pascal/security_dependencies.py L149](../../pascal/security_dependencies.py#L149) |
| Dependencies | Supported manifest parsing and package baselines | A complete transitive runtime inventory | [pascal/security_dependencies.py L319](../../pascal/security_dependencies.py#L319) |
| Web review | Limited HTTP response metadata | Full application assessment or authenticated coverage | [pascal/security_checks.py L81](../../pascal/security_checks.py#L81) |
| Network review | Selected saved local diagnostic evidence | Any new active measurement | [pascal/security_checks.py L244](../../pascal/security_checks.py#L244) |
| Files and forensics | Local file identity, metadata, digest, executable observations and timeline | A malware verdict or safe execution | [pascal/security_files.py L259](../../pascal/security_files.py#L259) |
| Authentication configuration | Operator declarations about storage, MFA and session handling | Independent measurement of server settings | [pascal/security_crypto.py L308](../../pascal/security_crypto.py#L308) |
| JWT | Local parsing plus optional expected-algorithm public-key verification | Trusted origin from decoded text alone | [pascal/security_crypto.py L198](../../pascal/security_crypto.py#L198) |
| Cryptographic utility | Local checks using supplied public material | Safety of a private key or an entire protocol | [pascal/security_crypto.py L73](../../pascal/security_crypto.py#L73) |
| System audit | Platform observations including Windows policy data where available | Compliance of an inaccessible host | [pascal/security_checks.py L400](../../pascal/security_checks.py#L400) |
| History, report and compare | Versioned local assessment records | Current state of the original subject | [pascal/security.py L719](../../pascal/security.py#L719) |
| Status, verification and brief | Human decisions and recorded evidence | Automated proof of remediation | [pascal/security.py L624](../../pascal/security.py#L624) |
| Publication | An explicit transfer into an allowed knowledge scope | Implicit permission to publish externally | [pascal/security.py L672](../../pascal/security.py#L672) |


### Defensive Review Edition

[SOURCE VERIFIED] Read security_assessments as the report container, security_findings as per-item state and security_changes as the change trail. A decision must refer to an existing finding and current revision. Preserve scope, observation date and evidence identifiers during reassessment. Check the selected rows and evidence summary before exporting JSON or PDF. The report renderer and destination checks are in [pascal/security_reports.py L41](../../pascal/security_reports.py#L41), [pascal/security_reports.py L171](../../pascal/security_reports.py#L171), [pascal/security_reports.py L331](../../pascal/security_reports.py#L331) and [pascal/security_reports.py L349](../../pascal/security_reports.py#L349). No stored review upgrades the privilege of the next operation.

---

[Handbook](README.md) · [Previous](12-NETWORK-LABORATORY.md) · [Next](14-INFRASTRUCTURE-WORKSPACE.md)
