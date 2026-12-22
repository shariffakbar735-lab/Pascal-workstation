# PASCAL worker setup and operations

This is a headless, read-only worker for one PASCAL controller. The Windows executable has been exercised on the build host. Linux ships as Python source with an optional user service template. Linux execution, a second physical machine and clean installations need qualification. The worker does not require the desktop or a browser. Phase 11 preserves the four approved inspection operations. Infrastructure Workspace, Development Workbench, Network Laboratory and Security Laboratory tools are local to the workstation.

## 1. Prepare the controller

Back up the full PASCAL storage directory with all instances closed before the schema 12 upgrade. Keep this directory private. Never copy it to a worker.

On the workstation open **Machines → Machine Manager** in Global mode. Select **Start listener**. Use a controller DNS hostname or IPv4 address reachable from the worker, and a fixed available TCP port such as 8843. The TLS name must match that name or IP. The optional local bind address can select an interface when using DNS. The default 127.0.0.1 works only on the same host. Port 0 is for temporary tests. Keep network access enabled and the listener running. Restart it explicitly after a controller restart. The workstation's browser interface stays bound to loopback.

Use a trusted private network with an existing authorized route and synchronized clocks. Restrict access to the controller port to intended peers. PASCAL makes no automatic firewall, port forwarding, relay, account, startup or service changes. The worker initiates every connection. Keep the same controller hostname and port when possible. Use a new rotation invitation if the endpoint changes. One active controller listener per profile is recommended.

## 2. Install the worker

Use an ordinary dedicated account. Verify the distribution hash against the controller release report. Keep executables separate from the worker's data and project directories. Do not share a worker data directory between machines, accounts, controller installations or simultaneously running workers.

### Windows x64

Extract the complete PASCAL-Worker-Windows-x64.zip folder and keep its _internal directory beside pascal-worker.exe. Open PowerShell in the extracted PASCAL-Worker directory.

~~~powershell
.\pascal-worker.exe --version
.\pascal-worker.exe status
~~~

The default profile is under the current user's home in .pascal-worker. Set PASCAL_WORKER_HOME to an absolute path before the first command if a different private directory is needed. Use the same location and account for every command. A dedicated native Windows service installer is not supplied. Use foreground mode on Windows.

### Linux source distribution

Requires Python 3.11 or later, a Python venv, TLS 1.3 and SQLite with FTS5. The distribution includes the shared Python modules, requirements, license, user service template and this guide. Install dependencies from a trusted package source. The following commands use a user-owned directory.

~~~sh
mkdir -p "$HOME/.local/share"
tar -xzf PASCAL-Worker-Linux-source.tar.gz -C "$HOME/.local/share"
cd "$HOME/.local/share/PASCAL-Worker"
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pascal.worker --version
.venv/bin/python -m pascal.worker status
~~~

For each Windows worker command below substitute **.venv/bin/python -m pascal.worker** on Linux. The worker requires private permissions on its profile and key directory. The default is ~/.pascal-worker.

## 3. Enroll an identity

1. On the controller choose **Generate invitation**. Transfer the complete single-line JSON privately using an authenticated channel. This is the trust bootstrap. It includes the endpoint, public authority certificate and a one-use token that expires after five minutes. Avoid shell history, public chat, ticket logs and unattended clipboard storage.
2. On the worker run the enrollment command and paste the JSON at the hidden prompt. Enrollment can also read a single JSON document from protected standard input. Do not put the invitation in a command-line argument.

~~~powershell
.\pascal-worker.exe enroll --name BuildLaptop
~~~

3. Compare the worker's displayed public-key SHA-256 fingerprint with **Machine Manager → Refresh → Verify identity** using an independent trusted channel. Paste the worker's full fingerprint to approve. Reject mismatches. An open or pending invitation can be revoked. A rejected or expired invitation requires a fresh one.
4. On the same worker finish enrollment. This verifies the certificate against the pinned authority and local key. Both grant lists start empty.

~~~powershell
.\pascal-worker.exe finish
.\pascal-worker.exe status
~~~

## 4. Authorize a first read-only operation

On the worker, give the Global operator just the desired operations. Starting the process alone grants nothing.

~~~powershell
.\pascal-worker.exe allow system.info machine.sample hash.text
.\pascal-worker.exe run --backoff 30
~~~

On the controller open **Machine Manager → Permissions** for the worker. Select Global, Operator and the corresponding operations. Choose **Save permissions**. A group ceiling can further restrict this list. The role describes purpose only. Refresh the view or open **Remote Worker Monitor**. Confirm connected status and inspect the last sample. Select **Run remotely**, choose **system.info**, leave Resource blank and request review. Confirm the machine identity, scope, operation and arguments. Approve once. The result includes both execution IDs.

| Operation | Accepted resource | Returned evidence |
|---|---|---|
| system.info | Empty | OS, architecture, hardware thread count and software version |
| machine.sample | Whole seconds from 1 to 30 | Bounded average CPU sample and duration |
| hash.text | Short non-sensitive test label, up to 120 characters | SHA-256 digest |
| files.hash | Non-hidden project-relative regular file up to 1 GiB | SHA-256 digest, with byte progress |

The test label or relative file path is transmitted to the selected worker. Do not enter secrets. The optional workflow field accepts a matching saved, single-step system.info or hash.text workflow with literal arguments. The request still requires explicit review. Automatic workflow, model and plugin dispatch are blocked. The worker does not run arbitrary commands, shell sessions, builds, tests, uploads or downloaded code.

## 5. Map a project or authorize an agent

The controller project ID is visible in the selected project’s Machine Manager. A mapping requires an existing worker-side directory. Use only a directory the worker account is allowed to access. Replace the example ID and path.

~~~powershell
.\pascal-worker.exe map PROJECT_ID "D:\Work\ExistingProject"
.\pascal-worker.exe allow --project PROJECT_ID files.hash
~~~

Set the project's network permission in the controller project settings. In Global Machine Manager assign that same project and operation under **Permissions**. Open the project and run files.hash with a relative path such as src/main.py. Use forward slashes. The worker pins the root identity through its own project registry. No project files are copied. A replacement directory, link, traversal or missing mapping fails closed. A mapping is a manual assertion of correspondence. It does not prove matching source revisions.

For agent work use the exact registered agent ID as the principal in **both** permission lists.

~~~powershell
.\pascal-worker.exe allow --project PROJECT_ID --principal AGENT_ID files.hash
~~~

In Agent Manager add **remote.run** and the underlying inspection tool to the agent's definition, then explicitly grant both tools in the appropriate scope. Use **Agent Monitor → Add assignment → remote.run**. Select the operation and specify the machine ID or auto. Auto resolves to a single matching worker at plan creation. Check the resulting plan and review the operation. The assignment never silently moves to a different worker.

An allow command replaces the entire list for that project and principal. An empty list clears access. The controller's Save permissions works the same way. Stop the worker before changing identity or removing a mapping.

~~~powershell
.\pascal-worker.exe allow --project PROJECT_ID
.\pascal-worker.exe unmap PROJECT_ID
~~~

## 6. Operation, updates and removal

* **Stop** a foreground worker with Ctrl+C. The worker requests cooperative cancellation. Check both histories before assuming an outcome. Restart with run. Backoff is capped by --backoff in seconds. The controller can configure a 1–60 second heartbeat. During work the worker polls more frequently. Samples are periodic and self-reported.
* **Disconnect or disable** in Machine Manager to suspend delivery. Reconnect restores eligibility following fresh authentication. A temporary outage cannot prove work stopped. Inspect Remote Worker Monitor and Execution History. A lost execution remains unknown until the worker returns evidence or an operator reconciles it. Never blindly replay it.
* **Rotate** by stopping the worker, selecting Rotate on its controller record, then repeating enroll, fingerprint approval and finish from the same worker profile. The machine ID is retained. The old certificate is revoked and both sides require fresh grants. Client certificates are valid for 90 days. Rotate before expiry. A controller leaf is renewed at listener startup when near expiry or after a hostname change. Changing the controller authority requires deliberate fresh enrollment.
* **Update** with the worker stopped. Keep the private profile on the same account and host. Replace the complete application folder with a matching verified release, reinstall the Linux venv if applicable, check --version and status, then start again. Keep profile backups protected. Restoring an older sequence counter can require rotation. Never duplicate a live credential or downgrade a migrated database.
* **Remove** by reviewing outstanding runs, revoking trust on the controller and stopping the worker. Unmap its projects, then run **forget** on the worker and **Remove** on the revoked controller record. Forget clears local registration settings. It does not securely erase key files, backups or retained execution records. Retire the dedicated profile under your data-retention policy. The controller does not modify worker project files.

### Optional Linux user service

After foreground enrollment and testing, an operator may explicitly install the supplied systemd user unit. It assumes the directory layout above and the default profile. These actions are optional and have not been tested on Linux.

~~~sh
mkdir -p "$HOME/.config/systemd/user"
cp pascal-worker.service "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user start pascal-worker.service
systemctl --user status pascal-worker.service
systemctl --user stop pascal-worker.service
~~~

Starting the unit does not request automatic startup. Use the user service manager to enable it only if you explicitly want that behavior. To uninstall, stop and disable the unit, remove that specific copied unit file and reload the user manager. The worker has no privilege escalation or service-install command.

## Troubleshooting

* **Connection refused or unavailable** — check the listener, authorized route, DNS, endpoint, clock and certificate validity. A controller running in another window or CLI may have its own listener. Check the last heartbeat. Never disable TLS verification.
* **Missing operation** — compare worker status, project mapping, both grant lists, agent access, group ceiling, versions and controller network permission. An executable detected on PATH does not make it remotely executable.
* **Stale approval** — after a policy, identity, label or configuration change inspect the new target and request a fresh review.
* **No result after restart** — check the original run and worker execution IDs. Let the original profile reconnect. Loss of a worker profile or its credentials can prevent automatic reconciliation.
* **Rotated or revoked** — a revoked registration cannot simply reconnect. Verify the controller, remove the retired identity and start fresh enrollment with a new worker profile if needed.
