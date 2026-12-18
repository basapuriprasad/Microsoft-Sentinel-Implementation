#!/usr/bin/env bash
# Read-only inventory. Output may contain sensitive resource information.
set -euo pipefail
: "${RESOURCE_GROUP:?Set approved resource group}"
: "${WORKSPACE_NAME:?Set approved workspace name}"
az account show --query '{tenant:tenantId,subscription:id}' -o json
az monitor log-analytics workspace show -g "$RESOURCE_GROUP" -n "$WORKSPACE_NAME" --query '{id:id,location:location,sku:sku,retentionInDays:retentionInDays}' -o json
az monitor log-analytics workspace table list -g "$RESOURCE_GROUP" --workspace-name "$WORKSPACE_NAME" --query '[].{name:name,plan:plan,retentionInDays:retentionInDays,totalRetentionInDays:totalRetentionInDays}' -o json
echo "Verify Sentinel billing meters, Defender-managed tiers, retention and data lake configuration separately."
