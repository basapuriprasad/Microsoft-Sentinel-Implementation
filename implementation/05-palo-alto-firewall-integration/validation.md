# Validation and acceptance

Execution record: reference design, template and scripts authored; no live PAN-OS, Azure or KQL execution recorded.

| Scenario | Acceptance evidence |
|---|---|
| Approved network access | Only approved senders reach TCP 514; UDP and local 28330 not externally exposed |
| Installer inspection | No configuration changes in default mode |
| Installer apply | Reviewed script hash, backup, approved change and resulting listener checks |
| DCR | Valid ARM deployment, local4 and Microsoft-CommonSecurityLog, correct associations |
| Synthetic CEF | Matching marker and parsed fields in CommonSecurityLog |
| Real PAN-OS logs | Known authorized event per firewall with correct device identity |
| Required categories | Traffic/threat/system/config and applicable categories verified |
| Partial source failure | Inventory check identifies silent devices |
| Duplicates | No unexplained duplicate export or ingestion during controlled test |
| Failover | Measured loss, delay, capacity and recovery on alternate collector |
| Security | Network scope, approved roles and no unauthorized public listener |
| Cost | Actual measured GB/day and capacity reviewed |
| Rollback | Only owned changes reverted without disrupting other workloads |

Capture UTC time, source alias, agent/firmware version, approved change ID, expected/observed result, reviewer and sanitized evidence. The test marker uses documentation-only IP addresses. Do not publish real firewall configuration, internal IPs, packet payloads or credentials.
