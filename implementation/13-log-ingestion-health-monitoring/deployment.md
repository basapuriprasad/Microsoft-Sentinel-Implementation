# Deployment

## Prerequisites

Use an existing Sentinel-enabled workspace, supported Analytics tables and the approved Defender portal experience. Confirm relevant connectors and source delivery (Projects 03–07). Enable Sentinel health and audit monitoring using the supported workspace settings; health telemetry is available only for supported resources. Enable DCR LogErrors diagnostic settings on each approved DCR to collect DCRLogErrors. Verify table existence and actual sample records before deploying dependent rules, even when disabled; ARM/service validation may require existing tables.

| Task | Access |
|---|---|
| Sentinel health configuration and analytics | Sentinel Contributor or approved equivalent, plus applicable Defender permissions |
| DCR diagnostic settings | Scoped diagnostic-setting write and destination access |
| Watchlist | Approved watchlist write |
| Monitor log alert and action group | Monitoring Contributor or narrower approved rights and query access |
| Investigation | Workspace query rights |

## Source inventory

Use inventory/expected-sources.csv. Import under alias health-expected-sources with SourceKey as SearchKey. The template is an alternative for synthetic import; do not deploy both. Replace fake rows with approved machine ARM IDs, actual CEF DeviceName values or AWS RecipientAccountId values. Set Enabled=true only for sources with a verified continuous reporting expectation. Maintain one row per normalized key across the list; investigate duplicate keys before activation. The rules ignore invalid thresholds and duplicates, so inventory validation is mandatory. Disable a row for an approved maintenance window and restore promptly; record the change and do not silence genuine faults. Use 10–1440 minutes for AMA, 15–1440 for CEF and 60–1440 for AWS.

## DCR diagnostics

Run scripts/inspect-dcr-diagnostics.sh with approved DCR_ID. Review categories and current destinations, including policy-managed settings. If LogErrors is supported and no overlapping export exists, create a new diagnostic setting only after approval:

```bash
az monitor diagnostic-settings create --name "$NEW_DIAGNOSTIC_NAME" --resource "$DCR_ID" --workspace "$HEALTH_WORKSPACE_ID" --logs '[{"category":"LogErrors","enabled":true}]'
```

Use the intended monitored workspace for the supplied rule, or adapt the rule to an independently approved monitoring workspace. Confirm that diagnostic categories and retention meet policy. Never overwrite an existing setting by name. Review DCR metrics for received/dropped rows, ingestion bytes and transformation errors independently.

## ARM deployment

From this project directory, set WORKSPACE_RG, WORKSPACE_NAME and WORKSPACE_REGION. First use ARM validate and what-if. Review resource names, rule GUIDs, dependencies, existing alert rules and potential notification cost.

```bash
az deployment group validate -g "$WORKSPACE_RG" --template-file templates/expected-sources-watchlist.json --parameters workspaceName="$WORKSPACE_NAME" createSyntheticInventory=true
az deployment group what-if -g "$WORKSPACE_RG" --template-file templates/expected-sources-watchlist.json --parameters workspaceName="$WORKSPACE_NAME" createSyntheticInventory=true
# After approval, only if alias does not already exist:
az deployment group create -g "$WORKSPACE_RG" --template-file templates/expected-sources-watchlist.json --parameters workspaceName="$WORKSPACE_NAME" createSyntheticInventory=true

az deployment group validate -g "$WORKSPACE_RG" --template-file templates/analytics-rules.json --parameters workspaceName="$WORKSPACE_NAME"
az deployment group what-if -g "$WORKSPACE_RG" --template-file templates/analytics-rules.json --parameters workspaceName="$WORKSPACE_NAME"
# After approval and confirming no collisions:
az deployment group create -g "$WORKSPACE_RG" --template-file templates/analytics-rules.json --parameters workspaceName="$WORKSPACE_NAME"
```

For environments lacking some source tables, deploy only applicable rules in a reviewed template copy. Run each standalone KQL first. Scheduled rules use stable IDs per workspace and deploymentLabel. A repeated deployment changes the managed rules; provide the entire approved enabledRuleKeys array on every update. Enable one rule at a time through change control, confirm query result grouping and monitor noise. Each rule aggregates its results into one alert per evaluation; incident grouping is deliberately off until an approved policy is defined. Avoid indiscriminate suppression. Scheduled Sentinel evaluation includes platform scheduling delay; monitor actual alert latency.

For notifications, follow notifications.md separately. Do not deploy the optional alert if SentinelHealth does not exist or the action group is unapproved.

## Rollback

Disable only owned rules and notification alert, preserve security telemetry and investigation history, and remove only independently owned DCR diagnostic settings/associations after dependency review. Changing a conditional ARM deployment parameter to false does not remove an existing resource in incremental mode. Do not delete the shared inventory while dependent queries are active.
