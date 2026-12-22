# PASCAL authenticated workers

Phase 6 adds one optional controller and multiple independently enrolled workers. Verification covered Windows processes on one host over IPv4 loopback. See the [deployment guide](WORKER-SETUP.md) for installation, networking, enrollment, updates and removal. The [qualification report](PHASE-6-REPORT.md) covers test evidence and remaining work.

## Service boundaries

| Responsibility | Implementation |
|---|---|
| Administration | The desktop Machines workspace and standalone CLI use machines.manage under the local operator identity. Trust, groups and configuration are Global operations. Project views filter machines, grants, logs and executions by scope. |
| Controller | The desktop or CLI explicitly starts a TCP listener in Global mode. The existing local desktop RPC endpoint stays on loopback. Local work needs no worker or listener. |
| Execution | remote.run is a reviewed network tool in the existing registry. The controller records delivery against the existing run. The worker uses its own copy of the same registry, permissions service and lifecycle in a private profile. |
| Transport | Each poll is a new outbound TLS exchange. Workers expose no listening port, shell channel, desktop access or inbound management interface. |

## Trust and credentials

1. Listener startup checks Global network access, uses an explicit TLS name or IPv4 address, port and optional local bind address, then loads or creates a per-account certificate authority and server identity. No startup or firewall changes are made.
2. An invitation carries the endpoint, public authority certificate, invitation ID and a random 32-byte token. SQLite stores only a SHA-256 digest of that token. Use an authenticated private transfer channel. Substitution of the complete invitation could replace the trust anchor.
3. The worker verifies the server chain against the supplied authority and checks the hostname or IP. Existing connections also require the previous authority. The worker generates a fresh P-256 key and submits a signed certificate request tied to its installation ID. A transaction consumes the five-minute token, clears its digest and records a pending request. Stale invitations, malformed requests and duplicate installations or keys are refused.
4. The operator compares the full public-key SHA-256 fingerprint over an independent trusted channel. Approving a matching pending request assigns a machine UUID and signs the worker's public key. The worker fetches the public certificate and checks issuer, machine ID and key ownership. Rejected, withdrawn or expired requests require a new invitation.
5. TLS 1.3 is the minimum. The listener uses [Python SSL client certificate verification](https://docs.python.org/3/library/ssl.html#ssl.CERT_OPTIONAL) to admit two bootstrap requests without a client certificate, enrollment and ticket lookup. Every poll requires a verified client certificate. The controller checks its fingerprint against the registered machine, expiry, live mode, revocation list and strictly increasing durable sequence. It rechecks network policy and the active controller key at each exchange.
6. Each task also has an ECDSA SHA-256 signature over canonical JSON. The worker verifies it using the leaf certificate from its verified connection. PASCAL uses [cryptography X.509 primitives](https://cryptography.io/en/latest/x509/tutorial/) and Python ssl. Neither the controller key, local approval signing secret nor provider and project credentials are sent to workers.

Encrypted PKCS#8 key files live in machine-keys. Random per-key passphrases use per-user DPAPI on Windows. On POSIX the adjacent passphrase file and key rely on owner-only files and directories (0600 and 0700). Anyone with both POSIX files can use the key. Use a dedicated account, encrypted storage and protected backups. SQLite holds public certificates, fingerprints and key references. Request bodies and returned evidence use the existing authenticated encryption helper with run-specific context. Operational metadata remains readable to the account.

Client certificates last 90 days. Rotation requires the same installation, a new key and manual verification. It preserves the machine ID, retires the previous certificate and clears grants on both sides. The 365-day server leaf is replaced at listener startup on a name change or within a day of expiry. The 3,650-day authority needs manual replacement and fresh enrollment. Startup refuses an authority within 91 days of expiry. Revocation blocks future exchanges. Issued work may still complete. Removing a registration preserves a tombstone and audit history. Forgetting it does not securely erase files.

## Admission and execution

* Global and selected project settings must authorize network access. Every project operation requires an explicit worker mapping to an existing local directory. The mapping asserts correspondence between two project IDs. It does not prove equal source revisions.
* Require a connected worker, matching runtime and registered tool versions, an explicit controller grant and a separate worker grant for this project, principal and operation. Global grants are distinct from project grants. Roles describe purpose. Groups restrict grants through a ceiling. An empty ceiling blocks all tools.
* A supervised assignment requires agent permissions for both remote.run and the underlying tool. Limited profiles cannot dispatch remotely. The planner can use worker_preferences to filter by OS, architecture, group and minimum free memory. It pins the eligible worker with the most reported free memory, breaking ties by ID. No silent reassignment or model prompt transmission occurs.
* Action review binds caller, project, normalized arguments, resource, machine label, machine ID, certificate fingerprint, revision, operation and version. Consumption binds one approval to one controller execution ID. The controller rechecks the policy, task and target at delivery. Direct review can reference a matching saved single-step literal system.info or hash.text workflow. No unattended workflow, model or plugin delivery is available.
* The signed protocol 1 envelope contains controller run, parent and task IDs, machine and certificate identity, project, principal, tool version, arguments and resource, approval reference, policy revision, issuance and deadline. The deadline is limited by approval expiry, run timeout and 300 seconds. Clocks must agree.
* The worker verifies schema, signature, audience, expiry and authorization, reconstructs arguments, then durably reserves the run and approval IDs. It trusts the controller's signed attestation of review. It cannot independently establish that a human approved an operation on a compromised controller.
* engine.prepare and engine.execute_prepared use a Worker claim and an idempotency key derived from the controller run. The existing policy service checks that the claim matches the local run, tool, arguments, mapping and current grants. Only bounded result shapes are returned. File checksums require project path checks, an eligible relative name and a regular file up to 1 GiB. No file contents are transferred. Local file contents can change concurrently.

## Progress and recovery

| Phase | Durable interpretation |
|---|---|
| dispatching | The controller run has a pending delivery. Cancellation can prevent issue. |
| issued | The controller commits before sending bytes. A lost response can leave delivery uncertain. No blind resend occurs. |
| accepted → queued → running | The worker reserves a receipt. Polls advance the task with renewed controller authorization. Worker run ID and item or byte progress link to the controller timeline. |
| completed, failed, rejected or cancelled | Terminal evidence is persisted before reporting and retained for acknowledgment. Unique receipts continue to prevent replay. |
| unknown | An issued task lacks conclusive evidence after loss, timeout or cancellation. The existing run can enter recovery_required. Stopping a process proves no rollback. |
| reconciliation | An authenticated matching receipt can settle recovery. A completed receipt resolves to completed. Other recovered terminal outcomes resolve to failed with the specific remote phase retained. A worker crash during execution can leave a lost receipt requiring human review. |

A worker runs one operation at a time. Active polling uses a delay of about 250 ms plus processing and transport time. Idle heartbeats range from 1 to 60 seconds. The controller treats the sample as stale after the greater of eight seconds or three intervals. Reconnection backs off exponentially to a configurable cap of 1–300 seconds. The worker requests local cancellation after loss of contact for the greater of six seconds or three intervals. Shutdown also requests cooperative cancellation. The controller waits about six seconds for confirmation unless loss or deadline expiry intervenes. Reconnect the original profile and inspect both histories before any new review.

JSON frames are limited to 65,536 bytes with a four-byte length prefix, socket timeouts, a receive deadline and 16 concurrent handlers. Workers can report up to 64 project mappings and 128 grant entries. CPU, memory, disk, active and queued counts and available tools are periodic peer reports. Development tool discovery checks PATH periodically and on request. It provides no attestation of versions, toolchain readiness or returned results.

## Database and audit

Schema 7 extends the existing immediate SQLite migration. Current records and IDs remain intact. Newer schemas are rejected. Restore a full pre-upgrade backup with a matching older application for rollback. Avoid restoring stale live credentials or poll counters.

| Tables | Purpose |
|---|---|
| rm_controller, rm_machines | Authority references, identities, endpoints, last sequence, mode, last contact, sampled capabilities and revisions |
| rm_invites, rm_revoked | Invitation digests, certificate requests, decisions, public certificates and retired fingerprints |
| rm_groups, rm_grants | Group ceilings and composite machine, project, principal and operation grants |
| rm_dispatch, rm_receipts | Controller delivery, worker acceptance, unique approvals, linked run IDs, acknowledgments and sealed evidence |
| rm_worker | Local connection settings, key references, project mappings, grants and sequence |
| rm_audit | Timestamped events by owner, machine or invitation, project and run |

Foreign keys and indexes support group and machine lookup, delivery, audit and unacknowledged receipts. Existing runs, run_events, approvals and agent tables retain lifecycle ownership. Machine audit entries omit raw payloads and keys. Repeated connection denials are rate limited. Invitation screens and command output intentionally expose a one-use token. Avoid recording them. Audit storage is local and lacks independent tamper-proof retention.

## Standalone CLI

Run the listener in one foreground terminal. Use a second terminal with the same account and controller profile for management. Replace example identifiers and configure grants on both sides per the [worker guide](WORKER-SETUP.md). A pending approval exits with code 3. Review in the interactive CLI or desktop Permissions and repeat the exact action with its ID.

~~~powershell
.\pascal.exe machines serve 127.0.0.1 8843
.\pascal.exe machines invite
.\pascal.exe machines pending
.\pascal.exe machines approve TICKET WORKER_PUBLIC_KEY_SHA256
.\pascal.exe machines list
.\pascal.exe machines capabilities MACHINE_ID
.\pascal.exe remote.run --machine MACHINE_ID --operation system.info
.\pascal.exe approvals review APPROVAL_ID
.\pascal.exe remote.run --machine MACHINE_ID --operation system.info --approval-id APPROVAL_ID
.\pascal.exe machines runs
.\pascal.exe machines run RUN_ID
~~~

For project work put --project PROJECT_ID before the command, including during review. Use the operator desktop or standalone CLI for administration.

| After machines | Purpose |
|---|---|
| serve HOST PORT [BIND] | Start a listener with an optional separate local bind address. Stop with Ctrl+C. |
| home, list, pending | View the registry or enrollment list. |
| invite [MACHINE_ID], approve TICKET FINGERPRINT, reject TICKET, withdraw TICKET | Start enrollment or rotation and manage decisions. |
| show ID, status ID, capabilities ID, logs ID, refresh ID | Inspect a machine, the last capability sample or scoped audit, or request a refresh. |
| configure JSON, group JSON, grant JSON | Update a machine, create or edit a group, or replace a principal's operation list. |
| enable ID, disable ID, connect ID, disconnect ID, revoke ID, remove ID | Control availability or retire a machine. Revoke before removal. |
| runs, run RUN_ID, cancel RUN_ID | Inspect linked executions or request cancellation. |

Example JSON payloads for group, configure and grant appear below in that order. Pass one as a single argument. Supply the group ID when retaining membership because omitting it clears membership.

~~~json
{"name":"Testing","operations":["system.info","machine.sample"]}
~~~
~~~json
{"id":"MACHINE_ID","name":"Lab PC","role":"Testing Machine","heartbeat":3,"group":"GROUP_ID"}
~~~
~~~json
{"id":"MACHINE_ID","principal":"operator","operations":["system.info"]}
~~~
