#!/usr/bin/env bash
# Read-only inspection; no resources are changed.
set -euo pipefail
: "${PILOT_MACHINE_ID:?Set approved pilot machine ARM ID}"
: "${LINUX_DCR_ID:?Set approved Linux DCR ARM ID}"
az account show --query '{tenant:tenantId,subscription:id}' -o json
az resource show --ids "$PILOT_MACHINE_ID" --query '{id:id,type:type,location:location}' -o json
az resource show --ids "$LINUX_DCR_ID" --query '{id:id,kind:kind,flows:properties.dataFlows,sources:properties.dataSources,destinations:properties.destinations}' -o json
az monitor data-collection rule association list-by-resource --resource "$PILOT_MACHINE_ID" -o json
echo "Review existing rule ownership and overlapping facilities before any association."
