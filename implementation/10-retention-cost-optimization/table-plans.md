# Data placement and retention

## Azure Monitor Logs table plans

| Capability | Analytics | Basic | Auxiliary |
|---|---|---|---|
| Typical data | Detection and active investigation | Infrequent investigation | Low-touch verbose custom telemetry |
| Query window | Configured analytics retention | 30 days for interactive queries | Query across configured total retention |
| Query capability | Full KQL within supported context | Plan-specific query restrictions | Plan-specific query restrictions |
| Query charges | Included for ordinary analytics-retention queries | Scanned data charges | Scanned data charges |
| Long-term retention | Up to 12 years total | Up to 12 years total | Up to 12 years total |
| Eligibility | Broad | Supported tables only | Supported DCR-based custom tables / supported service capabilities |

Verify current table eligibility, alerting, cross-table queries, workbooks, search jobs, API support and region before selecting a plan. Basic or Auxiliary must not be assumed to support standard Sentinel scheduled analytics rules. Search and historical retrieval can incur additional charges. Basic and Auxiliary retentionInDays is read-only; configure total retention using supported controls.

For Sentinel-connected workspaces, use the current supported Defender table management experience for tier and retention changes. Some tables are locked to Analytics because security services require them. Basic plans may require management through Azure Monitor or conversion to an eligible tier before Defender management. Do not apply generic ARM retention changes to existing Defender-managed tables.

## Sentinel data lake

The data lake provides lower-cost long-term security storage and historical analytics using its supported query/job capabilities. In onboarded workspaces, supported analytics data is mirrored for the configured retention. Data lake-only placement is a separate option for eligible data, and is not a replacement for analytics-dependent tables.

- Analytics retention for Sentinel is commonly 90 days by default, subject to documented table exceptions and current configuration.
- Configure total retention according to business requirements; supported Defender table management permits up to 12 years.
- When using analytics plus lake retention, avoid double-counting lake ingestion where included by the documented billing model; storage after analytics retention, lake-only ingestion, queries and jobs may have separate meters.
- Microsoft documents a 6:1 uniform compression assumption for relevant lake storage billing; confirm actual meter units before using it in a budget.
- Lake-only movement can interrupt analytics rules, advanced hunting and other detection features. Review dependencies and supported alternatives before migration.
- XDR defaults, extended retention, ISOC feature availability, data lake RBAC and regional requirements must be checked separately.

## Decision record

For each table record owner, event categories, detection dependencies, required lookback, evidence/legal retention, current plan and meter, approved destination, cost projection, replay availability and rollback owner. Never use a generic low-severity filter or shorter retention merely to hit a budget.

Sources: Microsoft Learn links in README; https://learn.microsoft.com/en-us/azure/azure-monitor/logs/basic-logs-query
