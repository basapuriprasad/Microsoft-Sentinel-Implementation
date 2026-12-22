# Workbooks, watchlists and ingestion health

Deploy operational visibility after the foundation and selected data sources are in place. Reuse the five Project 12 workbook definitions and seven Project 13 health-rule definitions directly from the reviewed repository checkout. Add a separate cost/usage workbook and read-only usage report. The runner creates selected resources; it does not replace existing resources or change retention, connectors, ingestion caps, pricing plans or diagnostic settings.

## Architecture

```mermaid
flowchart LR
 A[Customer CSV inventory] --> B[Watchlists]
 C[Sentinel and Azure Monitor data] --> D[Workbook queries]
 B --> D
 B --> E[Health rules]
 C --> E
 C --> F[Usage report]
 E --> G[Approved SOC monitoring]
 F --> H[Cost Management reconciliation]
```

## Select dashboards

| Workbook key | Required approved tables | Required watchlists |
|---|---|---|
| soc-operations | SecurityIncident, SecurityAlert | None |
| executive-security | SecurityIncident, Usage | None |
| ingestion-health | Usage, Heartbeat, SecurityEvent, SentinelHealth | expected-ama |
| identity-monitoring | SigninLogs, AuditLogs | vip-users |
| firewall-monitoring | CommonSecurityLog, AZFWNetworkRule | firewall-inventory, monitored-ips |
| cost-usage | Usage | None |

Each reused dashboard has four query panels. The extra cost/usage dashboard has one ingestion-volume panel. The runner binds notebook fallbackResourceIds and each KQL panel to the actual approved workspace, and rewrites known lab watchlist references to customer aliases. The original project templates remain untouched. Select only dashboards whose entire table and watchlist requirements are met; for partial environments review and adapt a dashboard separately rather than silently omitting panels. Verify query support and intended audience. Workbook access does not grant workspace query access, and some panels contain incident titles or identity data.

## Customer configuration

Copy monitoring.example.json outside Git. Keep CSVs in the same private directory or a child directory. No customer CSVs, plans or report outputs belong in the public repository. Empty selections and null rate are the default.

Example of a limited identity and usage deployment (replace the CSV with approved local inventory):

```json
{
  "workbooks": ["identity-monitoring", "cost-usage"],
  "watchlists": {"vip-users": "vip-users.csv"},
  "health_rules": ["connector-failure"],
  "approved_tables": ["SigninLogs", "AuditLogs", "Usage", "SentinelHealth"],
  "cost_rate_per_gb": null,
  "currency": "INR"
}
```

Set cost_rate_per_gb only after verifying the applicable approved effective rate in the indicated currency. For watchlist schemas and active source thresholds see [csv-configuration.md](csv-configuration.md). The included sample inventory is entirely fictional and disabled. Replace it; do not deploy sample values.

## Deployment

Use authorized commercial Azure CLI access to the same tenant and subscription as the prepared Project 16 foundation. Review Sentinel Contributor/watchlist write, Workbook Contributor, log query and appropriate resource discovery permissions at the approved scope. Register required providers and install the CLI query extension if needed. Enable supported Sentinel health/audit and DCR LogErrors diagnostics through separate approved changes when required by the selected rules; see [Project 13 deployment](../../13-log-ingestion-health-monitoring/deployment.md).

From this directory:

```bash
python -m unittest -v
python monitoring.py /private/prepared-dev /private/monitoring.json watchlists --plan-output /private/watchlists-plan.json
# Review the private exact plan and SHA-256 before approval.
python monitoring.py /private/prepared-dev /private/monitoring.json watchlists --apply-digest "$WATCHLIST_SHA" --change-reference "$CHANGE_REFERENCE"
# Confirm watchlists are populated and queryable before continuing.
python monitoring.py /private/prepared-dev /private/monitoring.json workbooks --plan-output /private/workbooks-plan.json
python monitoring.py /private/prepared-dev /private/monitoring.json workbooks --apply-digest "$WORKBOOK_SHA" --change-reference "$CHANGE_REFERENCE"
python monitoring.py /private/prepared-dev /private/monitoring.json health --plan-output /private/health-plan.json
python monitoring.py /private/prepared-dev /private/monitoring.json health --apply-digest "$HEALTH_SHA" --change-reference "$CHANGE_REFERENCE"
python monitoring.py /private/prepared-dev /private/monitoring.json report
```

Plan checks CLI tenant, subscription, actual workspace and Sentinel onboarding. For the write stages, it builds a deterministic payload and SHA-256; optional plan-output writes the complete sensitive payload to a new private file. Review that file and exact inputs, not only resource names. Apply rebuilds the plan, requires its matching digest and change reference, and refuses existing target IDs or selected collisions. Existing watchlist aliases are blocked; health rules with equal name/query are blocked. Workbook display names and equivalent detections under other names still need human review. Lists with continuation links fail closed. Use an exclusive change window: REST PUT is not an atomic create-only lock. Partial changes can remain after failure. Verify state before retrying. This approval reference is not an independent approval system.

Workbook and rule stages attempt actual KQL execution with bounded lookbacks and a one-row return limit. Zero results may be normal, especially for error/health queries. Confirm actual ingestion and positive controls separately. All health rules are disabled on creation; enable them individually only after verification and approved tuning. No alert delivery, source-side polling, Action Group creation or automated activation is included.

## Connector and ingestion health

| Rule key | Table | Purpose |
|---|---|---|
| connector-failure | SentinelHealth | Latest observed supported connector failures |
| ama-heartbeat-missing | Heartbeat | Expected active AMA machine missing |
| palo-alto-silent | CommonSecurityLog | Expected active Palo Alto device silent |
| aws-cloudtrail-silent | AWSCloudTrail | Expected active AWS account silent |
| ingestion-latency | SecurityEvent | Windows ingestion P95 delay |
| dcr-errors | DCRLogErrors | DCR processing failures |
| cef-volume-anomaly | CommonSecurityLog | Completed hour compared to baseline |

The missing-source rules require health-expected-sources with at least one enabled row of the relevant type. Validate every actual source key, cadence and owner; a count alone is not inventory quality assurance. No data is not proof of health. Use independent source-side checks and approved notification channels, especially for workspace outages. See [operations.md](operations.md).

## References

- https://learn.microsoft.com/en-us/azure/azure-monitor/visualize/workbooks-automate
- https://learn.microsoft.com/en-us/rest/api/securityinsights/watchlists/create-or-update?view=rest-securityinsights-2025-09-01
- https://learn.microsoft.com/en-us/azure/sentinel/monitor-data-connector-health
- https://learn.microsoft.com/en-us/azure/sentinel/billing-monitor-costs
- https://learn.microsoft.com/en-us/azure/azure-monitor/logs/analyze-usage
