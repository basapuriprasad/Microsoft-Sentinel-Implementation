# Azure Monitor Agent and DCR

## Diagnostic sequence

1. Check Azure VM power/provisioning or Azure Arc Connected status. For Arc, confirm machine registration and extension status. Check supported operating system and actual AMA version.
2. Inspect extension provisioning, managed identity and Azure Monitor connectivity, including required endpoint/DNS resolution and proxy/private-link configuration. A successful extension deployment is not proof of live collection.
3. Use scripts/inspect-ama-dcr.sh to enumerate current associations, inspect the selected rule and list DCR diagnostics. Confirm correct machine, destination workspace, DCR kind, stream and region/endpoint requirements. Review overlapping DCRs and policy-managed ownership.
4. Windows: confirm the event exists in the Security log using authorized local Event Viewer access. Compare XPath event IDs/channels and collection filter. Windows Security Events via AMA uses SecurityEvent; other Windows collection paths may use Event.
5. Linux: inspect local daemon, facility/severity and generated event. Microsoft-Syslog maps to Syslog; Microsoft-CommonSecurityLog maps to CommonSecurityLog for CEF. Verify actual installed daemon and generated AMA configuration; do not edit generated agent files manually.
6. Review DCR metrics for rows received/dropped, bytes and errors, plus DCRLogErrors when diagnostics are enabled. If the agent has heartbeat but events are absent, check source filter and association first.
7. Verify destination query context and independent event delivery. Inspect time skew and ingestion delay.

## Correction

Resolve the confirmed layer: approved identity/network change, scoped association correction, reviewed filter/transform revision or supported extension repair. Avoid reinstalling AMA or removing existing associations indiscriminately. Review dependent data sources before changing a rule.

## Recovery evidence

Known Windows event or approved Linux marker, expected table/fields, healthy heartbeat and sustained source-specific event delivery. If errors persist, collect restricted extension details, DCR resource ID and diagnostic correlation identifiers for Microsoft support. Do not export raw logs to public repositories.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-monitor
- https://learn.microsoft.com/en-us/azure/azure-monitor/agents/azure-monitor-agent-troubleshoot-linux-vm
