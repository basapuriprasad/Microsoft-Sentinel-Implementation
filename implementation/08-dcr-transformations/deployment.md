# Deployment and DCR associations

## Prerequisites and permissions

Use a dedicated test workspace or approved pilot scope, a supported Linux AMA machine, Azure CLI, jq and an approved Logs Ingestion API client. Non-Azure Linux machines require Azure Arc; Azure VMs do not. Confirm workspace region, Analytics table support, identity permissions and connectivity.

| Principal | Access |
|---|---|
| DCR deployer | Scoped DCR write and workspace table write |
| Association operator | DCR read and DCRA write at pilot resource |
| API client | Monitoring Metrics Publisher on the Direct DCR |
| AMA | Supported machine identity and outbound Azure Monitor connectivity |
| Investigator | Approved workspace read/query rights |

## Deploy isolated DCRs

Both templates target an existing workspace in the deployment resource group. Use new DCR names and confirm TransformLab_CL is unused. No template creates a machine or modifies existing associations. For each template set TEMPLATE and DCR_NAME to the approved values.

```bash
az deployment group validate -g "$WORKSPACE_RG" --template-file "$TEMPLATE" \
  --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" dcrName="$DCR_NAME"
az deployment group what-if -g "$WORKSPACE_RG" --template-file "$TEMPLATE" \
  --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" dcrName="$DCR_NAME"
# After review and approval:
az deployment group create -g "$WORKSPACE_RG" --template-file "$TEMPLATE" \
  --parameters workspaceName="$WORKSPACE_NAME" location="$WORKSPACE_REGION" dcrName="$DCR_NAME"
```

Use templates/direct-dcr.json for API ingestion and templates/linux-syslog-dcr.json for the AMA lab. The Direct DCR exposes an ingestion endpoint; retrieve properties.immutableId and properties.endpoints.logsIngestion from the deployed DCR. Assign the API client's approved managed identity the scoped ingestion role. Adapt Project 07's client stream name/schema for this independent example.

## Direct API synthetic test

The source JSON uses fixed fictional timestamps for reproducibility. Before sending, replace timestamps with current UTC so time range and ingestion validation are meaningful. Use only synthetic values. From an approved Azure managed-identity environment, authenticate Azure CLI using its identity, then run the following after inspecting the DCR endpoint and confirming scope.

```bash
# Set INGEST_ENDPOINT and DCR_IMMUTABLE_ID from the approved Direct DCR.
jq --arg now "$(date -u +%Y-%m-%dT%H:%M:%SZ)" 'map(.TimeGenerated=$now)' samples/input.json > /tmp/transform-lab-input.json
az rest --method post \
  --url "${INGEST_ENDPOINT%/}/dataCollectionRules/$DCR_IMMUTABLE_ID/streams/Custom-TransformLabInput?api-version=2023-01-01" \
  --resource https://monitor.azure.com --headers Content-Type=application/json \
  --body @/tmp/transform-lab-input.json
```

Run verification queries after normal ingestion latency. Compare expected IDs and normalized values, not just total counts. The response indicates API acceptance, not guaranteed row visibility. A repeated test may duplicate retained rows.

## AMA association

Inspect current associations and DCRs first, including policy-managed rules. Confirm local5 is reserved for the pilot and no other DCR collects it. Review the approved DCR ID and machine ID; execute only during an exclusive change window.

```bash
az monitor data-collection rule association list-by-resource --resource "$PILOT_MACHINE_ID" -o json
# After approval; unique association name, correct Linux DCR:
az monitor data-collection rule association create --name "$ASSOCIATION_NAME" \
  --resource "$PILOT_MACHINE_ID" --rule-id "$LINUX_DCR_ID"
```

The supplied scripts/inspect-association.sh is read-only. On the authorized Linux pilot send exact markers with logger:

```bash
logger -p local5.info -t sentinel-transform-lab -- "LAB_HEALTH_OK"
logger -p local5.warning -t sentinel-transform-lab -- "LAB_HEALTH_OK"
logger -p local5.info -t sentinel-transform-lab -- "LAB_HEALTH_FAILED"
```

Check local records before querying the workspace. Actual SyslogMessage framing/whitespace and ProcessName depend on the daemon and AMA version. If the exact comparison does not match, inspect the actual record and adjust only after approval. The warning and failure markers must survive. Never filter generic authentication or firewall facilities using this lab policy.

## Workspace transformations

For diagnostic-settings sources targeting supported tables, inspect the workspace's existing transformation DCR and use the documented portal workflow. Only one WorkspaceTransforms DCR applies per workspace; preserve all existing dataFlows when changing it. Source-specific DCR streams use their own transformations. Do not deploy a new workspace transformation merely to overwrite existing logic.

## Rollback

Stop the synthetic sender, remove only the newly owned association after approval and restore the previously reviewed DCR version if changed. Preserve historical records and unrelated configuration. Ingestion-time discards are not recovered by rollback; replay only if source retention and authorization permit it. Validate detection coverage again.
