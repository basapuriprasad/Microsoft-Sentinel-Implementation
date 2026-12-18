#!/usr/bin/env bash
# Read-only Azure control-plane inventory. Output may contain sensitive identity identifiers.
set -euo pipefail
: "${SCOPE:?Set the approved ARM resource scope}"
az account show --query '{tenant:tenantId,subscription:id}' -o json
az role assignment list --scope "$SCOPE" --include-inherited --all --fill-principal-name false \
  --query '[].{id:id,principalId:principalId,principalType:principalType,role:roleDefinitionName,scope:scope,condition:condition}' -o json
echo "Review group membership, PIM eligibility/schedules, deny assignments and Defender roles separately."
