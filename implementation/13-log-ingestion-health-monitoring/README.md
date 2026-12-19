# 13 — Microsoft Sentinel Log Ingestion Health Monitoring

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [Operational runbook](operations.md) · [Notifications](notifications.md) · [Rule catalog](rule-catalog.csv) · [Verification](verification.kql) · [Validation](validation.md)

## Objective

Identify security telemetry interruptions, delays, processing errors and unexpected changes in volume before detection coverage is affected. Separate source availability, connector health, agent heartbeat, actual event delivery and platform health rather than treating one successful signal as proof of end-to-end ingestion.

## Architecture

```mermaid
flowchart LR
 S[Azure, AWS and firewall sources] --> C[Connectors and AMA]
 C --> D[DCR / ingestion path]
 D --> W[Sentinel workspace]
 C --> H[SentinelHealth where supported]
 D --> E[DCRLogErrors diagnostics]
 H --> W
 E --> W
 I[Approved expected-source inventory] --> R[Scheduled health analytics]
 W --> R
 R --> N[Sentinel incidents]
 H --> M[Azure Monitor log alert]
 M --> A[Approved action group]
 A --> O[Operations notification]
 X[Independent service and source checks] --> O
```

The independent checks are operational recommendations, not resources deployed by these templates. Same-workspace queries may fail during a workspace outage; use separately monitored source-side metrics, Azure Service Health and an independent notification path for critical coverage.

## Monitoring controls

| Signal | Detection |
|---|---|
| Connector health | Latest supported data-fetch status per resource |
| AMA heartbeat | Expected active machine inventory vs observed heartbeat |
| Palo Alto CEF | Expected device identity vs latest event |
| AWS CloudTrail | Expected active account vs latest event |
| Ingestion latency | P95 delay among recently ingested Windows security events |
| DCR processing | Ingestion / transformation error records by DCR and stream |
| CEF volume | Completed hour compared with historical same-hour median |

The seven rules produce investigation candidates, not compromise verdicts. They use illustrative thresholds, explicit time windows and a minimum-volume baseline where applicable. Missing-source checks rely on a maintained inventory, and must be tested with positive controls. Heartbeat does not establish that SecurityEvent or Syslog is arriving. Quiet or scheduled sources require cadence-aware monitoring.

## Deployment boundaries

Three ARM templates provide scheduled Sentinel analytics rules, a disabled-by-default synthetic watchlist, and an optional Azure Monitor log alert linked to an existing approved action group. All rules default to disabled, all sample inventory entries are disabled, and notifications are disabled. No source connectors, DCR associations or existing workspace settings are changed. Install only after relevant source tables and permissions are verified. Use a separate approved deployment label to avoid overwriting unrelated rules.

## References

- https://learn.microsoft.com/en-us/azure/sentinel/monitor-data-connector-health
- https://learn.microsoft.com/en-us/azure/sentinel/enable-monitoring
- https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-monitor
- https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/dcrlogerrors
- https://learn.microsoft.com/en-us/azure/templates/microsoft.securityinsights/2024-03-01/alertrules
- https://learn.microsoft.com/en-us/azure/templates/microsoft.insights/2023-12-01/scheduledqueryrules
