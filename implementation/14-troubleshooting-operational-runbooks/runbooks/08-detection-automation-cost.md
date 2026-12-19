# Detection, automation and cost issues

## Analytics rule not producing incidents

Check source table delivery, supported plan, rule enabled state, schedule and lookback, ingestion delay, KQL, threshold, entity mapping, event grouping, suppression and incident creation setting. Run the query independently over the actual evaluation window. Query results alone do not establish rule execution. Review SentinelHealth and rule run diagnostics where available. Avoid enabling noisy rules or weakening criteria simply to generate a test alert.

## Playbook not running

Check automation rule scope, trigger and order, playbook enabled state, Sentinel Automation Contributor service authorization at the playbook resource group, and workflow connection/identity. Inspect restricted run history and action status. Distinguish invocation failure from downstream failure. For containment, preserve approval gates and allowlists; do not manually repeat an uncertain high-impact operation without checking its actual outcome.

## Sudden ingestion cost increase

Compare full UTC daily Usage by table and actual Cost Management meters. Investigate source activity, duplicates, new diagnostic categories, overlapping DCRs, retry/replay, rule changes and retention/tier changes. Usage is not invoice cost. Identify the exact owner and scope before filtering. Do not cap or drop security telemetry solely for budget reasons. Assess detection and evidence obligations before retention changes (Project 10).

## Recovery

Validate the known source event, rule evaluation, approved notification/test workflow and expected billable volume over a representative period. Record detection gaps, downstream status and cost impact. Escalate if service-side health or billing discrepancies remain unresolved.

Reference: https://learn.microsoft.com/en-us/azure/sentinel/monitor-automation-health
