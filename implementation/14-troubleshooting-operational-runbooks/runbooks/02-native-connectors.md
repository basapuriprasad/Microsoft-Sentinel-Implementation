# Native Azure and Microsoft connectors

## Symptoms

Connector disconnected, missing AzureActivity / SigninLogs / AuditLogs, or Defender XDR incidents not synchronized.

## Diagnostic sequence

1. Confirm target workspace and tenant, installed solution, connector type and permissions. Check health monitoring where supported and actual SentinelHealth records. Health monitoring must be enabled; no health rows do not prove success.
2. Azure Activity: verify source subscription and approved diagnostic settings destination or Azure Policy assignment/compliance. Compare source Activity Log with AzureActivity by correlation ID. Check policy ownership and whether the category is exported. Do not add a duplicate export.
3. Entra: verify tenant, licensing, diagnostic categories (interactive, noninteractive, managed identity or service principal as applicable), destination and actual log type. Compare a known approved sign-in/audit operation. Ensure the query identity has rights to that table.
4. Defender XDR: verify incident integration and selected event tables independently. Check tenant, workspace onboarding, connector status and licenses. Distinguish incident synchronization from raw event ingestion. Avoid overlapping legacy connectors or another workspace connection when unsupported.
5. Defender for Cloud: verify source subscription coverage, plan/alert generation and chosen standalone or XDR-integrated alert route. Recommendations are not the same as security alerts. Confirm the expected table and actual alert identifier.
6. Inspect recent connector, policy and diagnostic-setting changes using AzureActivity and applicable audit records. Read-only inventory: scripts/inspect-azure-source.sh.

## Correction and verification

Request the smallest approved fix: correct destination/category, renew authorized source consent, restore policy or select the supported connector. Do not reconnect every healthy source. Compare a known event across source and workspace, verify scope and latency, and check duplicate records. Escalate to the appropriate tenant/source owner or Microsoft if service-side delivery remains unexplained.

Reference: https://learn.microsoft.com/en-us/azure/sentinel/monitor-data-connector-health
