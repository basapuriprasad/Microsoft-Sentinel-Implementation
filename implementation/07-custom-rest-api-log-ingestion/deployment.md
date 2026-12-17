# Deployment and permissions

## Prerequisites

Existing Sentinel-enabled Log Analytics workspace, approved new custom table/DCR names, Linux Azure Functions v4 app with Python 3.11 or another supported runtime, a dedicated host storage account, a dedicated checkpoint container, Key Vault, an approved source API, Azure CLI and Functions Core Tools. Review hosting plan timeout, network access, source rate limits and costs. The reference uses one app and one timer per source/checkpoint; no parallel deployment slots or second writers.

| Principal | Access |
|---|---|
| Platform deployer | Workspace table write, DCR deployment and Function App deployment at approved scope |
| Function identity | Monitoring Metrics Publisher on the single DCR |
| Function identity | Storage Blob Data Contributor on the checkpoint container |
| Function identity | Key Vault Secrets User on approved source secret scope, or equivalent access |
| Function host identity | Storage Blob Data Owner for timer host storage; plan-specific extra roles as required |
| Source token | Read-only events feed |
| SOC analyst | Approved workspace query rights |

## Table and DCR

Run in the existing workspace resource group and region. Confirm that ExampleSecurityAPI_CL and the DCR name are unused, or obtain explicit approval for schema changes. Use ARM validate and what-if before create.

```bash
az deployment group validate -g "$WORKSPACE_RG" --template-file azuredeploy.json \
  --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" dcrName="$DCR_NAME"
az deployment group what-if -g "$WORKSPACE_RG" --template-file azuredeploy.json \
  --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" dcrName="$DCR_NAME"
# After approval:
az deployment group create -g "$WORKSPACE_RG" --template-file azuredeploy.json \
  --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" dcrName="$DCR_NAME"
az resource show --ids "$DCR_ID" --query '{immutableId:properties.immutableId,endpoint:properties.endpoints.logsIngestion}' -o json
```

Set DCR_ID from the deployment output; it is an ARM ID, distinct from the immutable ID used in API requests. The direct DCR declares the incoming stream and routes to Custom-ExampleSecurityAPI_CL with identity transformation. The table uses Analytics plan for investigation/detection; review retention separately.

## Function configuration

1. Provision the approved Linux Function App with system-assigned managed identity and a supported Python runtime. Configure identity-based AzureWebJobsStorage for the timer host according to the selected plan. Some plans require additional content/deployment storage configuration; follow the platform guidance, not just the timer settings.
2. Create a private checkpoint container in a dedicated account. Assign the Function identity the roles above. Keep this storage separate from the timer host account where practical. Initialize checkpoint.json with {"cursor":"<approved initial cursor>"} using authorized data-plane access. Enable versioning/recovery according to policy and restrict writer access.
3. Configure app settings in Azure, keeping INGEST_ENABLED=false. Do not commit populated local.settings.json, tokens or connection strings.

| Setting | Example / meaning |
|---|---|
| INGEST_ENABLED | false until approved |
| INGEST_SCHEDULE | 0 */5 * * * * (UTC every five minutes) |
| SOURCE_URL | https://example.invalid/events (replace with approved fixed endpoint) |
| SOURCE_BEARER_TOKEN | Key Vault app setting reference to approved read-only token |
| INGEST_ENDPOINT | Actual direct DCR logsIngestion endpoint |
| DCR_IMMUTABLE_ID | Actual dcr- immutable ID |
| CHECKPOINT_ACCOUNT_URL | Approved https://ACCOUNT.blob.core.windows.net origin |
| CHECKPOINT_CONTAINER | Dedicated container name |
| AzureWebJobsStorage__accountName | Dedicated host account if supported for the selected plan |

4. Review egress restrictions, identity RBAC propagation, Key Vault reference resolution, TLS trust and telemetry redaction. The code disables inherited proxy/netrc configuration; use an explicitly reviewed adapter if a proxy is required.
5. From function/ run python -m unittest -v with Python 3.11, then publish to the approved app using Functions Core Tools (func azure functionapp publish "$FUNCTION_APP"). Review requirements and dependency scanning; version ranges are not a resolved production lock file.
6. Verify function indexing, disabled ingestion behavior and access scope. Set INGEST_ENABLED=true only after approved test source and cursor are confirmed. Inspect actual accepted records and checkpoint progression. Configure alerts on failures and backlog.

For private networking, review DCE, Azure Monitor Private Link Scope, Function networking and storage private endpoints separately. The provided template does not deploy these components.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/logs/tutorial-logs-ingestion-api
- https://learn.microsoft.com/en-us/azure/azure-functions/manage-connections
- https://learn.microsoft.com/en-us/azure/app-service/app-service-key-vault-references
