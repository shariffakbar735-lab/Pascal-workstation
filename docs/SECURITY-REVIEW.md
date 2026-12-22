# Security evidence review

This defensive review edition extends the existing Security Laboratory. It does not install Apex, start containers, clone repositories, run target software, probe applications or use models to discover vulnerabilities. No new assessment runtime is enabled. Docker detection is informational. A Docker installation does not enable active testing.

## Before launch

If upgrading, follow the closed-folder backup and verification procedure in [the operator guide](AUTOMATION-STUDIO.md#protect-existing-data-before-first-launch) before running the CLI or desktop. Keep the Phase 13 application and backup together for recovery. Use the entire **Phase-14/PASCAL** directory or extract this edition's ZIP into a new directory. Start **PASCAL Workstation.exe** on Windows x64 with Edge WebView2. The generic operator guide describes the previous Phase 13 executable path. Use this edition's executable for the features below.

## Review a record

1. Open **Development → Projects** for the desired workspace, or stay in Global. A change of project clears the desktop session. Save drafts first.
2. Open **Cybersecurity → Security Overview**. The total includes all saved assessments for this operator, project and machine. Critical, High and Awaiting review count observations on the displayed page, up to 20 assessments. A record of a completed check does not establish coverage. Review failed, cancelled or interrupted operations separately in **Execution History**.
3. For an offline example, choose **Review declared settings**, enter a non-secret application label and select the configuration as reported by its owner. This records a declaration. It does not test a running service. The existing **Security Laboratory** remains available. Save history must be enabled for persistent records.
4. Open **Findings** to filter by text, severity, verification or remediation status. Choose the finding title to see the source observation. Check the original evidence and applicability. Use **Review evidence** to propose an operator decision. Check the exact change before approving. Use **Needs Manual Review** for unresolved uncertainty.
5. Use **Record status** separately for the remediation lifecycle. Fixed, Reassessment required and Verified record human decisions. They never patch a repository, run tests, prove a fix or close a separate finding automatically. A false-positive decision can be overturned after review. Reopen the old False positive remediation state first if one exists.
6. **Compare assessments** uses the existing comparison tool. Choose two comparable records of the same operation and target in chronological order. Check coverage changes before treating a missing observation as resolved. The tool does not identify repository commits or prove causality.

## Export a report

Open **Security Reports**, select a saved record and choose a severity or All. Select **Export redacted PDF** or **Export redacted JSON**. Approve only the intended assessment and filter. In the native application choose a new filename ending in the selected extension. Project mode enforces project path and modification policies. Existing files are never overwritten by the new report writer. The browser asks for approval before generating the report and then uses the browser download manager. Its destination is controlled by the browser. An outdated approval requires you to reopen the updated record.

The PDF summarizes the recorded scope, severity distribution, limitations, evidence identifiers, possible impact and recommended actions. JSON includes filtered decision history. Both carry the original assessment ID. The report omits raw evidence, target labels, file paths, machine and operator names. The local IDs and fingerprints can still identify related records. Keep both formats private and review them before sharing. A fingerprint cannot conceal a guessable value. The **Full local assessment** disclosure retains the pre-existing unredacted local JSON option. That file may include paths, labels and technical evidence. Avoid secrets in all input labels.

## Storage and recovery

The existing SQLite database remains at schema 12 with extension schema 1. The original evidence stays in its encrypted record. Changes use the existing local decision journal and revision counter. A verification change leaves the remediation field unchanged. Missing historical verification is interpreted as Needs Manual Review except for legacy false positives. Reading data does not rewrite it.

Use **Settings → Storage** to locate data. Deleting history can remove security evidence and its linked decisions. Reports already saved to disk remain separate. If an export is interrupted, inspect the destination and choose a fresh filename for a retry. Closing the application cannot retract a file already written. No background worker or new service needs to be uninstalled. Remove only this extracted application directory to uninstall its binaries. Keep all data and backups.
