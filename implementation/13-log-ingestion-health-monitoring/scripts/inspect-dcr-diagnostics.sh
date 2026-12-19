#!/usr/bin/env bash
# Read-only inventory; no configuration changes.
set -euo pipefail
: "${DCR_ID:?Set approved DCR ARM resource ID}"
az account show --query '{tenant:tenantId,subscription:id}' -o json
az resource show --ids "$DCR_ID" --query '{id:id,kind:kind,location:location}' -o json
az monitor diagnostic-settings categories list --resource "$DCR_ID" -o json
az monitor diagnostic-settings list --resource "$DCR_ID" -o json
echo "Review category support, existing settings and policy ownership before enabling diagnostics."
