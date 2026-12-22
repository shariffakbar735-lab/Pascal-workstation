# PASCAL Network Laboratory

## Before opening an upgraded profile

1. In the older workstation note the data directory under Settings → Storage. Close the desktop and any PASCAL CLI, scheduler, listener or worker using the profile.
2. Back up the entire data directory, including hidden files, keys and SQLite sidecars. The default Windows controller directory is %LOCALAPPDATA%\PASCAL. Back up a separate worker profile if updating a worker. A program ZIP is not a data backup.
3. Extract the full verified Windows ZIP into its own location. Keep _internal beside both executables. The desktop requires Microsoft Edge WebView2. Launch PASCAL Workstation.exe. The first desktop or CLI start migrates older workspaces transactionally to schema 8. Never open the migrated directory in a previous release. For rollback restore a full matching pre-upgrade profile.
4. Choose **Networking → Network Laboratory**. No cloud account, model, listener, administrator rights or driver is necessary for ordinary diagnostics. Some OS details may be unavailable to your account.

## A first investigation

Run **Interface Monitor**. Start with one sample, then try five to see counter changes. Choose **Use** on an adapter to carry its name and assigned IPv4 network into later tools. Confirm the network displayed before requesting discovery or topology. **Refresh adapters** reloads actual interface names. The search box filters launch buttons, evidence tables, graph nodes and history entries. Use **Execution History** for the full run state and cancellation.

For a name resolution problem, open **DNS Diagnostics**, enter one hostname and choose A or AAAA. A blank server field uses the system resolver configuration. Compare up to three explicitly selected resolver addresses. Use PTR with an IP address for reverse resolution. Inspect the response and failure status before drawing conclusions. Next open **TLS and Certificate Analyzer** to check the same host. The shared host is a convenience. Confirm it and the endpoint, port and scope before sending any request.

## Registry and limits

All commands below are local. Starting a reviewed action produces a decision for the exact arguments and selected context. No tool changes routes, firewall policy, DNS configuration, adapter configuration or system privileges.

| Module | Tool ID | Behavior |
|---|---|---|
| Interface Monitor | lab.interfaces | 1–10 samples about a second apart. Names, IPs, MACs, status, speed, cumulative byte counters, availability changes and derived byte rates. Type labels based on names are estimates. |
| IP and Subnet Manager | lab.subnet | IPv4/IPv6 boundaries, masks, classification, usable range and local assignment. IPv6 has no broadcast address. |
| DNS Diagnostics | lab.dns | A, AAAA, CNAME, MX, TXT, NS, PTR. Up to three resolvers, four seconds each, answer comparison, timing and response text when available. |
| Port and Socket Monitor | lab.sockets | Up to 500 OS-visible TCP and UDP entries with optional process information. Filter by interface, state, protocol or text. No port scanning. |
| Packet Inspection | lab.capture | Review one adapter and a fixed protocol filter, optional endpoint IP, 1–20 seconds, 1–256 accepted headers. Requires authorized Npcap and Ethernet framing. |
| HTTP Inspector | lab.http | Review each GET, HEAD, POST, PUT, PATCH or DELETE. One HTTP(S) request, no redirects. Up to 8 KiB of submitted header text, 4 KiB of query input, 64 KiB of request body and 256 KiB of response data. JSON is formatted when parseable. |
| TLS and Certificate Analyzer | lab.tls | One host and port. Verified certificate subject, issuer, fingerprint, dates, SANs, protocol and cipher. A full chain depends on Python support. Verification errors remain untrusted. |
| Routing Table | lab.routes | Read and compare successive OS route snapshots. A default route covers destinations without more specific matches. OS policy and metrics affect selection. |
| Local Network Discovery | lab.discovery | Review a directly connected private IPv4 CIDR and adapter. At most 256 cached mappings. No sweeps or hostname probes. An absent mapping does not establish absence. |
| Bandwidth and Latency Monitor | lab.ping and lab.bandwidth | Review 1–8 individual ICMP requests or one HTTP(S) download up to 4 MiB from your own chosen endpoint. Elapsed time includes setup. The measured rate is specific to that transfer. |
| Wi-Fi Diagnostics | lab.wifi | Read WLAN status, networks visible to the OS and drivers. Signal, band, frequency, channel and identifiers depend on OS output. Stored passwords are never queried. |
| Network Topology | lab.topology | Review the adapter and private IPv4 subnet. Logical links indicate cached mappings, selected adapter default routes or observed socket peers. Peers can be outside the subnet. Select a node for details. Filter to inspect more than the first 30 matching nodes. Physical connections are unknown. |

Socket, capture, Wi-Fi, discovery and topology views require Global mode. Project runs use project network settings and read-review policy. HTTP methods other than GET and HEAD also require permission to modify. The roster shows **Local workstation** and enrolled machines visible to your scope. Choosing a worker restricts the view to operations it advertises and both sides authorize. The four possible Phase 6 operations are system.info, machine.sample, hash.text and files.hash. No lab operation is remotely executable. Cross-host qualification remains outstanding.

## Evidence and privacy

Use **Diagnostic history** to reopen a report or **Export report** for a JSON snapshot. The desktop export uses PASCAL's reviewed file dialog. Browser mode uses a user-initiated browser download. Reports are tied to account, project and run. Activity history controls retention of the latest 80 reports per account and scope. The full execution timeline remains separate. Clearing activity removes that scope's saved diagnostic reports. An explicitly published knowledge copy has independent retention.

Request headers, body, query, URL path, response headers and response body are excluded from saved HTTP reports. Only origin and safe measurements persist. DNS raw responses and TXT values stay in the immediate result. A live response can contain sensitive information. Avoid copying it to public channels. Reports still identify hosts, users, processes, addresses, SSIDs or other network details. Review the JSON before distributing it. An **Add to knowledge** operation requires a selected collection and a separate review. An indexed snapshot becomes searchable by authorized readers and may be eligible for separately reviewed embedding or model operations. Remove it in Knowledge Sources when no longer needed. It cannot be resynchronized as a live file.

## Capture requirements

Windows checks for an existing System32\Npcap\wpcap.dll and OS access. PASCAL never installs a driver or requests elevation. Use only an interface and traffic you are authorized to inspect. The driver is opened without promiscuous mode and with a fixed filter. Pause closes the handle and does not extend the wall-clock limit. **Stop and inspect** returns already accepted summaries. **Cancel execution** requests termination. Leaving the tab or losing desktop polling ends capture. A standalone CLI capture runs in the foreground. Avoid launching it unattended.

The native **Export header PCAP** action requires history enabled and a retained capture. Select a .pcap destination and review the file action. The standard Ethernet PCAP contains truncated Ethernet and fixed IP headers, original lengths and times. Transport ports appear in summaries where decodable. No packet payload, injection or arbitrary capture program is supported. A missing driver, denied access, unsupported adapter or a quiet filter can produce no observations. Windows live capture was not verified on the build host.

## Command line

Open PowerShell beside pascal.exe.

~~~powershell
.\pascal.exe lab.interfaces --samples 3
.\pascal.exe lab.subnet --address 2001:db8::1/126
.\pascal.exe lab.sockets --protocol Listening
.\pascal.exe lab.routes
.\pascal.exe lab.ping --host 127.0.0.1 --count 2
.\pascal.exe approvals review APPROVAL_ID
.\pascal.exe lab.ping --host 127.0.0.1 --count 2 --approval-id APPROVAL_ID
.\pascal.exe lab.history
.\pascal.exe lab.report --report RUN_ID
.\pascal.exe tools describe lab.http
~~~

An approval request exits with code 3. Review it interactively or under Permissions, then repeat the identical request with the one-use ID. Use --project PROJECT_ID before the command for project work. The CLI reserves --timeout for the lifecycle budget. For the HTTP socket timeout supply the field in --input-json. The HTTP controls allow 1–15 seconds. Blocking OS resolution, system utilities and libraries may take time to return after cancellation. A stopped request may already have affected an external service. Inspect its outcome before any new attempt.

## Platform notes

Windows is the tested desktop. netsh output and ping timing parsing depend on OS language. If Wi-Fi details are unavailable, check location permissions, WLAN service and adapter state. Missing process IDs, link speeds, neighbor hostnames or certificate chains are unknown. No automatic driver installation, system configuration, firewall rule or service startup is performed.
