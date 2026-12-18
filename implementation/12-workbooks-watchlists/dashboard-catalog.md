# Dashboard design and KPI definitions

| Dashboard | Required source tables | Operational interpretation |
|---|---|---|
| SOC | SecurityIncident, SecurityAlert | Latest observed incident state, not authoritative open inventory |
| Executive | SecurityIncident, Usage | Observed new/closed cohorts and billable volume, not invoice or security score |
| Ingestion | Usage, Heartbeat, SecurityEvent, SentinelHealth, lab-expected-ama | Source coverage and latency; absence requires investigation |
| Identity | SigninLogs, AuditLogs, lab-vip-users | Interactive sign-in outcomes and directory activity |
| Firewall | CommonSecurityLog, AZFWNetworkRule, lab-firewall-inventory, lab-monitored-ips | Vendor-specific log coverage and matches |

## Metric rules

SecurityIncident is a lifecycle record table. Use arg_max(TimeGenerated, *) by IncidentName before aggregating. The 90-day record window may omit older untouched incidents; reconcile against the Defender incident experience or authorized API for authoritative counts. Closure elapsed time is ClosedTime minus CreatedTime for observed closed incidents; it is not MTTR/MTTD or analyst effort. Reopening affects interpretation. Trend bins with no observed records may be absent; do not fill missing telemetry with zero without coverage checks.

Usage quantities are MB; divide by 1000 for decimal GB estimates. Data lake, billing benefits and other meters require separate cost reporting. Ingestion_time is approximate; negative latency can indicate clock skew. Heartbeat freshness does not prove event collection.

Interactive sign-in non-success results can include user interruptions and policy decisions. Do not classify every nonzero code as an attack. Firewall action strings and device identities depend on actual vendor mappings. IP watchlist matches are review signals only, not verdicts.

## Panel inventory

### SOC Operations
- Incident status and severity: 90-day query context, barchart visualization.
- Open incident aging: 90-day query context, table visualization.
- Observed unassigned incidents: 90-day query context, table visualization.
- Alert records by provider: 7-day query context, table visualization.

### Executive Security
- New incident trend (observed): 90-day query context, timechart visualization.
- Severity of observed new incidents: 90-day query context, barchart visualization.
- Closure elapsed hours (observed closed cohort): 90-day query context, table visualization.
- Daily billable volume estimate: 31-day query context, timechart visualization.

### Ingestion Health
- Daily billable ingestion by table: 8-day query context, table visualization.
- Expected AMA resource heartbeat: 1-day query context, table visualization.
- Windows ingestion latency: 1-day query context, table visualization.
- Connector health events where enabled: 7-day query context, table visualization.

### Identity Monitoring
- Interactive sign-in trend: 7-day query context, timechart visualization.
- Non-success sign-in result codes: 1-day query context, table visualization.
- VIP identity enrichment: 1-day query context, table visualization.
- Directory role and group changes: 7-day query context, table visualization.

### Firewall Monitoring
- Palo Alto traffic/action records: 1-day query context, table visualization.
- Expected Palo Alto device coverage: 1-day query context, table visualization.
- Monitored IP matches (source only): 1-day query context, table visualization.
- Azure Firewall network rules: 1-day query context, table visualization.

Workbook windows are fixed to simplify reproducibility; edit the query and workbook time context together for a different range. Limit query scope and review query cost/feature compatibility for Basic, Auxiliary and lake-only data. Use the Analytics workspace query experience for the supplied queries.
