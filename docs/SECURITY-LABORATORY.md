# PASCAL Security Laboratory · Operator guide

## Before upgrading

1. Locate the active data folder in **Settings → Storage**. The Windows default is `%LOCALAPPDATA%\PASCAL`. A custom `PASCAL_DATA_DIR` takes precedence. Record separate worker profiles too.
2. Finish active work and close the desktop, CLI, scheduler, listeners and workers. Copy each whole data folder, including hidden key files, database and any sidecars, to a secure separate backup. Leave Windows Credential Manager entries in place. Do not send controller data to workers.
3. Keep the previous application. For the portable ZIP, extract the whole PASCAL directory to a separate folder. Keep `_internal` next to both executables. The desktop needs Microsoft Edge WebView2.
4. Start **PASCAL Workstation.exe**. First use of the new desktop, CLI or worker upgrades its own profile to schema 9. Do not mix releases on a profile. To roll back, close everything, preserve the upgraded copy separately and use the matching pre-upgrade backup with the earlier release.
5. Open **Cybersecurity → Security Laboratory**. The caption shows the current workspace and local computer. Start in Global mode for Windows settings. Open a project before working on registered project files.

## First assessment

Choose **Vulnerability Assessment**, select PyPI, enter `requests` and `2.31.0`, then run the inspection. This is a sample inventory declaration that says nothing about packages installed on this computer. Inspect the source, affected range and recommendation. Compare with a second declaration for another version using **Hardening and Remediation**. A missing match never certifies a fix.

**Findings and history** searches one page of 20 assessments at a time. Filter by severity or status, open the finding, read its evidence, select a different status and choose **Record status**. Verify the old and new values in the one-use review. To revisit older reports use **Older**. A status is an operator decision. No action modifies the target.

Use **Export JSON** to save the displayed assessment or comparison. The desktop uses its standard reviewed file export and browser mode uses a download. Protect exports as sensitive inventory. **Add to knowledge** indexes a reviewed point-in-time copy. Inspect and remove it in **Knowledge Sources**. Add vendor documentation through the existing document or web source controls, then use **Knowledge Search** for citations. Clearing activity removes current scoped security reports and decisions along with network history. It leaves published snapshots, the approval ledger and execution timeline intact. With history disabled, new reports are transient and cannot be tracked, compared or indexed after the run.

## Ten work areas

| Area | Scope and method | Reading the result |
|---|---|---|
| Vulnerability Assessment | One declared package and version offline. Optionally supply a known numeric release baseline. OSV lookup sends only one approved public coordinate. | A version match is potential exposure. Confirm applicability and installed state with the owner. See the source coverage below. |
| Web Application Security | Enter a public, non-secret HTTP(S) URL you are authorized to inspect. Review the exact page in the approval. One HEAD, no query, cookies, credentials, body, redirect following or crawling. | Checks HSTS, CSP presence, nosniff, referrer policy, cookie attributes, CORS, redirects, selected metadata, negotiated TLS and leaf validity. HEAD may differ from GET. No full CSP semantics, cipher enumeration or application testing. |
| Network Security Assessment | Choose up to ten saved local Network Laboratory reports. Use the same hosts, adapter, filters and ordering when comparing snapshots. | Correlates listeners, adapter addresses, default routes, cached devices, Wi-Fi, topology, resolver agreement and TLS observations. Review wildcard listeners against firewall rules. Cached neighbors and binds cannot establish remote reachability. No DNSSEC or probe-based discovery. |
| File and Malware Analysis | Select one regular file or a flat directory. Optionally enter a trusted expected SHA-256 for one file and a whitespace-separated list of reference SHA-256 indicators. | SHA-256/512, magic bytes, PE headers and up to 64 library names, ELF metadata, printable counts and selected string identifiers in the first MiB. Flags include truncated structures, document-extension mismatches and indicator matches. No raw string dump, Authenticode validation, YARA runtime, sandbox or upload. |
| Authentication and JWT | Use **Token inspection** locally. Choose Decode only, RS256 or EdDSA with the trusted Ed25519 public key. **Authentication configuration** takes a non-secret label and declared settings. | Live standard claims and header fields are untrusted. Signature verification alone does not validate issuer, audience, privileges or revocation. Password storage, MFA and session checks are self-reported. No private keys or passwords required. |
| Cryptography Workbench | UTF-8 text, SHA-256/512, HMAC-SHA256, random bytes as hex, Base64, PEM X.509 or public PEM/SSH keys and detached signatures. | Use the desktop for HMAC. Supply a hex MAC or Base64 signature to verify. RS256 uses RSA PKCS#1 v1.5 with SHA-256. Ed25519 uses the original bytes. Certificate inspection alone does not validate a trust path. Clear live output after use. |
| Digital Forensics | Acquire one file or a flat directory in memory. For text LOG, TXT, CSV and JSONL, inspect the first 512 KiB and 5,000 lines for up to 100 selected event classes with ISO-like timestamps per file. | The manifest records acquisition time, name, byte count, hashes and file times. Compare SHA-256 against an independent reference or earlier acquisition. Log times remain in their original clock. Access times can change. No disk imaging, EVTX parsing, write blocker or chain-of-custody guarantee. |
| Security Auditing | Global only. Approve a fixed, read-only Windows inspection. Review application controls separately under Authentication. | Firewall profiles, count of enabled inbound allows, service and startup counts, enabled local accounts, password requirement counts, UAC, Defender and a limited Program Files ACL check where available. Missing fields are unknown. Review service exposure with Network evidence. No elevation. |
| Dependency Security | Choose one supported manifest or directory. Optional numeric release baselines use one line per package, e.g. `PyPI requests 2.32.3`. | Project repository association, available license labels, parent relationships, exact releases, hashes and known ranges. Compare snapshots before and after a Git change. Inspect diffs in Git. No package execution, implicit registry queries, installing or upgrades. |
| Hardening and Remediation | Open a report to prioritize recommendations. After separately authorized changes outside this laboratory, collect another assessment and select the earlier and later IDs. | Compare coverage, differences and observed rule sets before reviewing status. Token and cryptography runs cannot serve as stable baselines. Preserve a configuration backup, previous lockfile or recovery commit and verify rollback access before changes. |

## Coverage and limits

* The offline subset was reviewed on 18 December 2026. The [requests advisory](https://github.com/advisories/GHSA-9wx4-h78v-vm56) covers releases below 2.32.0, CVE-2024-35195, published CVSS 3.1 score 5.6. The [lodash advisory](https://github.com/advisories/GHSA-35jh-r3h4-6jhm) covers lodash and lodash-es below 4.17.21, CVE-2021-23337, published score 7.2. The subset has no auto-update service. Fixed thresholds address the cited issue only.
* The optional [OSV API](https://google.github.io/osv.dev/post-v1-query/) accepts a single public PyPI, npm, crates.io or Maven coordinate. The report records retrieval time, available identifiers and [CVSS vectors](https://ossf.github.io/osv-schema/), without calculating a score. At most one page, 40 records and 1 MiB. Results depend on upstream coverage. No response or no match is insufficient evidence for clearance.
* The supported files are requirements.txt, pyproject.toml, poetry.lock, Pipfile.lock, package.json, package-lock.json, Cargo.toml, Cargo.lock, pom.xml, vcpkg.json and conanfile.txt. UTF-8 static subsets only. No execution, dependency solving, variable expansion or private URL resolution. At most 500 inventory entries are displayed and checked. Complex constraints, build profiles, overrides, alternate names and nonnumeric versions may be omitted or indeterminate.
* Batch limits are 256 directory entries, 32 files, 16 MiB per file, 2 MiB per manifest and 64 MiB total. Links, reparse points, hard-linked files, reserved paths, private workstation state and recognized credential filenames are refused. Use authorized local copies. The laboratory does not inspect archives recursively.
* Web checks use a single slot per process and a six-second socket timeout. OSV uses an eight-second socket timeout. Execution limits remain in **Settings**. Cancellation is cooperative. DNS resolution or a blocked OS call can delay completion. Already sent requests cannot be recalled.
* See the [OWASP HTTP headers guide](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html), [OWASP password storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) and [JWT best current practices](https://www.rfc-editor.org/rfc/rfc8725) when validating recommendations against the application's threat model.

## CLI and agents

Run these in the extracted application directory. The last command requests review before examining a project directory.

~~~powershell
.\pascal.exe tools describe security.assess
.\pascal.exe security.assess --ecosystem PyPI --package requests --version 2.31.0
.\pascal.exe security.history
.\pascal.exe --project <project-id> security.dependencies --path .
~~~

Use the same project selector for `approvals review <approval-id>`, then repeat the exact command with `--approval-id <approval-id>`. A changed file selection requires a fresh review. Use the GUI for sensitive operations. Standalone CLI accepts sensitive text via `--stdin token`, `--stdin key` or `--stdin text`. Avoid shell history, terminal recording and redirected live output. The embedded terminal does not accept JWT or cryptography utility sessions.

In **Agent Manager**, select a tools-only identity or configure a provider separately. Explicitly configure and grant only the needed tools in the active scope. Existing definitions remain intact. In **Agent Monitor**, plan a project security review or add a supervised assignment with a report ID. An eligible agent can review inventory, correlate selected network reports and compare assessments. Model disclosure requires separate review. Interpretations live on the assigned task. The laboratory never treats an agent opinion as a recorded technical observation or permission to apply a change.
