# 12 — Microsoft Sentinel Workbooks and Watchlists

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [Dashboard catalog](dashboard-catalog.md) · [Watchlist governance](watchlist-governance.md) · [Validation](validation.md)

## Objective

Provide operational and executive visibility into security incidents, telemetry ingestion, identity activity and firewall events. Enrich investigations using controlled reference datasets without changing detection or response policy.

## Architecture

```mermaid
flowchart LR
 S[Sentinel incidents and alerts] --> W[Log Analytics workspace]
 I[Identity logs] --> W
 F[CEF and Azure Firewall logs] --> W
 H[Heartbeat and Usage] --> W
 CSV[Approved reference CSVs] --> L[Sentinel watchlists]
 L --> Q[KQL enrichment with SearchKey]
 W --> Q
 Q --> SOC[SOC operations]
 Q --> EX[Executive security]
 Q --> IN[Ingestion health]
 Q --> ID[Identity monitoring]
 Q --> FW[Firewall monitoring]
```

## Dashboard catalog

| Dashboard | Focus |
|---|---|
| SOC operations | Latest observed incident states, aging, assignment and alert sources |
| Executive security | Incident trends, severity, closure elapsed time and ingestion volume |
| Ingestion health | Usage, expected AMA resources, latency and connector health |
| Identity monitoring | Interactive sign-ins, result codes, VIP matches and directory changes |
| Firewall monitoring | Palo Alto CEF, expected devices, monitored IPs and Azure Firewall |

Each workbook contains four original query panels with fixed lookbacks, explicit workspace binding and interpretation notes. The five sample watchlists use reserved domain names, documentation IPs and fictional resource IDs. Critical asset enrichment is supplied as a separate KQL query.

## Implementation

- Deploy or import workbook definitions into an approved Sentinel workspace.
- Use the workbook ARM template to bind all five dashboards to the target workspace.
- Import the sample watchlists through the portal or explicitly enabled ARM template; replace fictional inventory before operational use.
- Verify source tables, permissions, query windows and positive controls.
- Assign workbook read/write permissions independently of workspace query access.
- Publish aggregated dashboards to approved audiences only; underlying query access remains governed by RBAC.

The dashboards are read-only query definitions. No analytics rules, suppression lists or automatic containment actions are deployed.

## References

- https://learn.microsoft.com/en-us/azure/sentinel/monitor-your-data
- https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/workbooks-automate
- https://learn.microsoft.com/en-us/azure/sentinel/watchlists-create
- https://learn.microsoft.com/en-us/azure/sentinel/watchlists-queries
- https://learn.microsoft.com/en-us/azure/sentinel/manage-soc-with-incident-metrics
