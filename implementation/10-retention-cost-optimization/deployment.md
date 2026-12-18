# Configuration and deployment

## Scope and access

Use an isolated Azure Monitor workspace for the two ARM examples. They create new custom tables only; no ingestion, workspace creation, commitment tier update or data lake onboarding is included. Do not deploy these examples against existing production table names. For Sentinel-connected workspaces use supported Defender table creation and management flows appropriate to the actual experience.

Read inventory with Log Analytics Reader or equivalent workspace/table read rights. Changes require approved table/workspace write permissions; Defender unified RBAC Data (manage) and relevant workspace permissions apply in the appropriate portal experience. Billing analysis requires separate Cost Management access.

## Read-only inventory

Set RESOURCE_GROUP and WORKSPACE_NAME; execute scripts/inspect-retention.sh. Review scope, SKU, table plan, interactive and total retention, and archive/lake settings separately. Cost Management records remain authoritative for invoices.

## Isolated ARM table examples

Set TEMPLATE to templates/analytics-table.json or templates/basic-table.json. Verify the default table name is unused (or supply an approved new custom name ending _CL). Validate/what-if before creation.

```bash
az deployment group validate -g "$RESOURCE_GROUP" --template-file "$TEMPLATE" --parameters workspaceName="$WORKSPACE_NAME"
az deployment group what-if -g "$RESOURCE_GROUP" --template-file "$TEMPLATE" --parameters workspaceName="$WORKSPACE_NAME"
# Only after approval and confirmation the table is new:
az deployment group create -g "$RESOURCE_GROUP" --template-file "$TEMPLATE" --parameters workspaceName="$WORKSPACE_NAME"
```

The Analytics example sets 90 days analytics and 365 total. Basic specifies only total retention. Auxiliary requires a supported table API and DCR configuration; see Microsoft's current custom table guide. Neither example creates a DCR: adapt Project 07/08 for an eligible dedicated input stream, after reviewing table plan constraints.

## Production Sentinel settings

1. Confirm workspace connection to Defender, data lake onboarding and ISOC status.
2. Open supported table management in Defender (Configuration > Tables or current Data management > Tables). Review current plan, retention, table insights and eligibility.
3. Assess dependencies and obtain data owner, SOC, privacy/compliance and budget approval.
4. Select eligible tier/retention and review warnings before save. Document previous settings and observe ingestion and queries.
5. Separately review the workspace pricing plan in Sentinel settings or the current supported billing experience; confirm daily commitment rate and minimum term. Do not change billing via a generic Log Analytics SKU command on a Sentinel simplified-pricing workspace.

For a non-Sentinel Log Analytics Analytics table, an approved retention update may use az monitor log-analytics workspace table update with --retention-time and --total-retention-time; check command help/version and actual current plan first. Do not shorten retention as an automatic script operation. Azure Monitor documents a 30-day delay before deletion after shortening total retention; do not treat that as a universal restore guarantee or assume it applies to every Sentinel lake change.

## Rollback

Pause rollout if detection coverage or query access fails. Restore approved prior settings where supported, assess existing data availability, and involve the source owner for authorized replay if required. A rollback does not recreate expired or discarded records. Reverting a commitment tier is subject to its billing rules. Never delete a workspace or table as a cost optimization step.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/logs/create-custom-table-auxiliary
- https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-retention-configure
- https://learn.microsoft.com/en-us/azure/sentinel/manage-table-tiers-retention
