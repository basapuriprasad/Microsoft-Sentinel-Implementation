# AMA and Azure Arc troubleshooting

## Investigation sequence

1. Check resource identity and status: Azure VM running with healthy guest agent, or Arc Connected with correct tenant/resource. Check azcmagent show and azcmagent check on hybrid hosts.
2. Inspect AMA extension provisioning state and version. Extension success does not prove agent runtime or data delivery.
3. Verify DCR association points to the approved rule; verify destination, stream, region and source filters. Review all overlapping DCRs and policy assignments.
4. Verify source logs locally. Windows: Get-WinEvent and auditpol /get /category:*. Linux: logger, journalctl, and syslog daemon status.
5. Check required outbound HTTPS endpoints, DNS, proxy, TLS and time sync. For private connectivity confirm DCE, AMPLS and routing.
6. Query Heartbeat then the expected event table with source identifiers and sufficient time range. Record observed event and ingestion timestamps.
7. Remediate the specific issue and repeat the controlled test. Do not delete agents or rules indiscriminately.

| Symptom | Common cause / check |
|---|---|
| Arc Disconnected | Connected Machine agent services, proxy, network or registration |
| AMA extension failed | Unsupported OS, guest agent, permissions, extension logs |
| No heartbeat | Agent runtime, identity, DCR, destination or network |
| Heartbeat but no SecurityEvent | Incorrect stream, missing audit policy, XPath mismatch, wrong DCR association |
| Events in Event instead of SecurityEvent | Generic Microsoft-Event stream instead of Sentinel security connector |
| Heartbeat but no Syslog | Facility or severity exclusion, daemon forwarding or local AMA config |
| Some Windows event IDs absent | Source audit settings, machine role, event activity or filter |
| Duplicate events | Overlapping DCRs, legacy agent, policy-managed collection |
| Delay or stale data | Network/backlog, clock skew, agent health, source volume |
| Association denied | Scoped DCRA write and DCR read rights; correct subscription context |

## Diagnostic locations

Windows Azure VM: inspect extension logs under C:\WindowsAzure\Logs\Plugins\Microsoft.Azure.Monitor.AzureMonitorWindowsAgent\ and agent service/diagnostic status. Arc Windows extension logs are under C:\ProgramData\GuestConfig\extension_logs\Microsoft.Azure.Monitor.AzureMonitorWindowsAgent. Arc registration logs are under C:\ProgramData\AzureConnectedMachineAgent\Log.

Linux: review AMA extension logs under /var/log/azure/Microsoft.Azure.Monitor.AzureMonitorLinuxAgent/ on Azure VMs, /var/opt/microsoft/azuremonitoragent/log/ where present, and downloaded DCR configuration under /etc/opt/microsoft/azuremonitoragent/config-cache/. Arc extension logs may be under /var/lib/GuestConfig/extension_logs/. Arc connection logs are under /var/opt/azcmagent/log/. Check actual installed versions and official troubleshooting paths before changing anything.

Use read-only local diagnostics such as systemctl status azuremonitoragent and systemctl status rsyslog (or syslog-ng as applicable). Do not edit generated AMA config files. Redact identities, hostnames, event details and credentials when sharing logs.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-troubleshoot-windows-vm
- https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-troubleshoot-linux-vm
- https://learn.microsoft.com/en-us/azure/azure-arc/servers/troubleshoot-agent-onboard
