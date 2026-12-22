# Operational visibility and cost reconciliation

## Ingestion volume and cost

The cost-usage dashboard and report stage query Usage for the previous seven completed UTC days, grouping recorded billable volume by day and DataType. Quantity is converted using the documented MB-to-GB divisor of 1000. Review data freshness, table coverage and billing configuration. Missing usage rows are not proof of zero ingestion.

The report returns aggregate GB, the configured currency and an optional illustrative ingestion-cost estimate. For example, 20 observed GB multiplied by an approved hypothetical INR 100/GB is INR 2,000. This is only a linear model, not an Azure price quote, monthly forecast or invoice. Leave cost_rate_per_gb null if unknown. Free data allowances, commitment tiers, discounts, table-specific pricing, data lake, retention, search, processing, logic apps, taxes and other services can change actual charges. Compare with Azure Cost Management exports, workspace usage and pricing configuration. No budget, spending cap, automatic cost remediation or Azure cost API is deployed by this stage.

## Health acceptance

Review actual connector state, native telemetry, positive-control events, source identity and volume. A quiet error table may be healthy or unpopulated; corroborate diagnostics configuration. Verify selected workbook panels, aliases, access scope and update cadence. Confirm each health-rule KQL, expected result, scheduling and incident behavior in an isolated pilot before separately enabling it. The same workspace cannot independently prove its own availability.

Review the existing [Project 13 runbook](../../13-log-ingestion-health-monitoring/operations.md) and [notification guidance](../../13-log-ingestion-health-monitoring/notifications.md). If required, separately deploy an approved Action Group integration and independently monitored source checks. Test notifications and escalation. Do not automatically suppress failures, reduce retention, disable connectors or change DCRs based on an estimate.

## Recovery

Disable only affected owned health rules if unexpected incidents occur. Preserve query evidence and source data, check maintenance state and assess dependency impact before any watchlist or workbook change. The create-only runner has no deletion, update or rollback command; existing resources require a separate reviewed change. Never delete a watchlist with active dependent analytics or incident enrichment queries.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/platform/usage-estimated-costs
- https://learn.microsoft.com/en-us/azure/sentinel/billing-monitor-costs
