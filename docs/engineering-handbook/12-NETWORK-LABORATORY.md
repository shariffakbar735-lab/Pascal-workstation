# 12 Network Laboratory

[Handbook](README.md) · [Previous](11-DEVELOPMENT-WORKBENCH.md) · [Next](13-SECURITY-LABORATORY.md)

[SOURCE VERIFIED] Start with an offline subnet calculation or an existing report. lab separates field definitions, target selection, policy, performance and retained evidence. netobserve maps local OS interfaces, sockets and routes. netprobe implements protocol-specific requests. packets handles optional capture availability, control and decoding. The frontend is [pascal/ui/laboratory.js](../../pascal/ui/laboratory.js). A missing platform facility is a capability gap. Do not interpret an empty snapshot as proof of no activity. [pascal/lab.py L184](../../pascal/lab.py#L184) [pascal/netobserve.py L90](../../pascal/netobserve.py#L90) [pascal/netobserve.py L269](../../pascal/netobserve.py#L269) [pascal/netprobe.py L154](../../pascal/netprobe.py#L154) [pascal/packets.py L20](../../pascal/packets.py#L20).

### Data boundaries

The policy distinguishes offline calculation, history and publication, agent eligibility, network access, modification and direct user capture. Packet data and machine identifiers can be sensitive. Use redacted report metadata for support. A report above 512 KiB can retain only metadata. A stored report describes a sample taken at one time. Name resolution, OS visibility, cache state and collection timing affect it. [pascal/lab.py L196](../../pascal/lab.py#L196) [pascal/lab.py L258](../../pascal/lab.py#L258) [pascal/lab.py L285](../../pascal/lab.py#L285) [pascal/lab.py L416](../../pascal/lab.py#L416).

### Maintenance exercise

[INFERRED] Compare a deterministic subnet fixture with a stored network report. Find where an unsupported adapter and a truncated report become distinguishable. Keep learning exercises offline and restrict any later collection to approved systems.

**Tests to read**  [tests/test_laboratory.py](../../tests/test_laboratory.py), [tests/laboratory_smoke.py](../../tests/laboratory_smoke.py), [tests/lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Measurement provenance

[SOURCE VERIFIED] The UI offers a common report shape over different sources of evidence. Do not assume a measurement is available because another tool in the same workspace succeeded.

| Observation | Underlying source | Interpretation and failure boundary | Read |
|---|---|---|---|
| Interfaces and counters | psutil net_if_stats, net_if_addrs and net_io_counters | Addresses, operational state and counters are local samples. Counters can reset. | [pascal/netobserve.py L54](../../pascal/netobserve.py#L54) |
| Subnet | Local address arithmetic | Network bounds do not identify occupied hosts. | [pascal/netobserve.py L142](../../pascal/netobserve.py#L142) |
| DNS | dnspython resolver | Resolver answers depend on cache and selected resolver. Timeout is not absence. | [pascal/netprobe.py L81](../../pascal/netprobe.py#L81) |
| Ports and sockets | psutil net_connections and process metadata | Local ownership may be inaccessible and changes between reads. | [pascal/netobserve.py L181](../../pascal/netobserve.py#L181) |
| HTTP | http.client and URL parsing | Treat response metadata and redirects as untrusted. A request can reach an external service. | [pascal/netprobe.py L179](../../pascal/netprobe.py#L179) |
| TLS | ssl, socket and cryptography.x509 | A certificate observation is time and endpoint specific. | [pascal/netprobe.py L154](../../pascal/netprobe.py#L154) |
| Routing | Windows route output or platform ip route data | Parsing varies by OS and locale. | [pascal/netobserve.py L269](../../pascal/netobserve.py#L269) |
| Passive device evidence | Local ARP or neighbour cache | A missing cache entry does not establish absence. | [pascal/netobserve.py L315](../../pascal/netobserve.py#L315) |
| Traffic and packet inspector | Windows Npcap via ctypes | Driver presence and permission are needed. Metadata can still identify users. | [pascal/packets.py L20](../../pascal/packets.py#L20) |
| Transfer and latency | Bounded transfer timing and OS ping integration | Timing combines local load and remote behavior. An unresponsive endpoint is inconclusive. | [pascal/netprobe.py L298](../../pascal/netprobe.py#L298) |
| Wireless | Windows WLAN command output | Adapter availability and OS privacy policy affect fields. | [pascal/netobserve.py L400](../../pascal/netobserve.py#L400) |
| Topology | Join interface, route and neighbour evidence | Graph edges are observations, not a physical wiring map. | [pascal/netobserve.py L437](../../pascal/netobserve.py#L437) |


[DOCUMENTED] The Phase 7 host lacked Npcap. The unavailable path and header handling are separate from successful live capture. The report describes limits of 20 seconds and 256 accepted headers. [docs/PHASE-7-REPORT.md L7](../../docs/PHASE-7-REPORT.md#L7) [docs/PHASE-7-REPORT.md L16](../../docs/PHASE-7-REPORT.md#L16).

---

[Handbook](README.md) · [Previous](11-DEVELOPMENT-WORKBENCH.md) · [Next](13-SECURITY-LABORATORY.md)
