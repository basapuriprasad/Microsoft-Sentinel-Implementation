#!/usr/bin/env bash
# Read-only: existing machine, associations, selected DCR and diagnostic settings.
set -euo pipefail
: "${EXPECTED_TENANT:?Set approved tenant ID}"
: "${EXPECTED_SUBSCRIPTION:?Set approved subscription ID}"
: "${MACHINE_ID:?Set approved Azure VM or Arc machine ARM ID}"
: "${DCR_ID:?Set approved DCR ARM ID}"
[[ "$(az account show --query tenantId -o tsv)" == "$EXPECTED_TENANT" ]]
[[ "$(az account show --query id -o tsv)" == "$EXPECTED_SUBSCRIPTION" ]]
prefix="/subscriptions/${EXPECTED_SUBSCRIPTION,,}/"
[[ "${MACHINE_ID,,}" == "$prefix"* && "${DCR_ID,,}" == "$prefix"* ]] || { echo "Resource outside approved subscription; inspect cross-subscription cases separately"; exit 1; }
az resource show --ids "$MACHINE_ID" --query '{id:id,type:type,location:location,identity:identity.type}' -o json
az monitor data-collection rule association list-by-resource --resource "$MACHINE_ID" -o json
az resource show --ids "$DCR_ID" --query '{id:id,kind:kind,location:location,sources:properties.dataSources,flows:properties.dataFlows,destinations:properties.destinations}' -o json
az monitor diagnostic-settings categories list --resource "$DCR_ID" -o json
az monitor diagnostic-settings list --resource "$DCR_ID" -o json
echo "Verify association, stream and destination; review extension health separately. No changes made."
