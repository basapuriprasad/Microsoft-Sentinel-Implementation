#!/usr/bin/env bash
# Read-only Azure resource and diagnostic settings inventory.
set -euo pipefail
: "${EXPECTED_TENANT:?Set approved tenant ID}"
: "${EXPECTED_SUBSCRIPTION:?Set approved subscription ID}"
: "${SOURCE_RESOURCE_ID:?Set approved source ARM ID or subscription ARM ID}"
[[ "$(az account show --query tenantId -o tsv)" == "$EXPECTED_TENANT" ]]
[[ "$(az account show --query id -o tsv)" == "$EXPECTED_SUBSCRIPTION" ]]
scope="/subscriptions/$EXPECTED_SUBSCRIPTION"
[[ "${SOURCE_RESOURCE_ID,,}" == "${scope,,}" || "${SOURCE_RESOURCE_ID,,}" == "${scope,,}/"* ]] || { echo "Source outside approved subscription"; exit 1; }
az account show --query '{tenant:tenantId,subscription:id}' -o json
if [[ "${SOURCE_RESOURCE_ID,,}" != "${scope,,}" ]]; then
  az resource show --ids "$SOURCE_RESOURCE_ID" --query '{id:id,type:type,location:location}' -o json
fi
az monitor diagnostic-settings list --resource "$SOURCE_RESOURCE_ID" -o json
echo "Review expected categories, workspace destination and policy ownership. No changes made."
