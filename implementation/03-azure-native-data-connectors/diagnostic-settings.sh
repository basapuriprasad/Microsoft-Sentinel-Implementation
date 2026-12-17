#!/usr/bin/env bash
# Run with Azure CLI and jq installed. Inspect mode is default; apply requires explicit approval.
# Scope: one resource diagnostic setting. Subscription/Entra/Defender setup is in configuration.md.
set -euo pipefail
: "${RESOURCE_ID:?Set the approved firewall, vault, or storage-service resource ID}"
: "${WORKSPACE_ID:?Set the full destination workspace resource ID}"
: "${SETTING_NAME:?Set a new dedicated diagnostic setting name}"
: "${CATEGORIES_JSON:?Set a JSON array of supported category names}"
MODE="${MODE:-inspect}"

az account show --query '{tenant:tenantId,subscription:id}' -o json
available="$(az monitor diagnostic-settings categories list --resource "$RESOURCE_ID" -o json)"
existing="$(az monitor diagnostic-settings list --resource "$RESOURCE_ID" -o json)"
printf '%s\n' "$available" | jq .
printf '%s\n' "$existing" | jq .
# Verify destination exists and caller can read it.
az resource show --ids "$WORKSPACE_ID" --query '{id:id,type:type}' -o json
jq -e 'type=="array" and length>0 and all(.[];type=="string" and length>0) and (length==(unique|length))' <<< "$CATEGORIES_JSON" >/dev/null
# CLI outputs can vary; stop if the category response is not recognized.
jq -e --argjson selected "$CATEGORIES_JSON" '
  (if type=="array" then . else .value end) as $items
  | ($items | type=="array") and
    ([$items[] | select((.categoryType // .properties.categoryType // "")=="Logs") | .name] as $allowed
     | all($selected[]; . as $category | $allowed | index($category)!=null))
' <<< "$available" >/dev/null
logs="$(jq -c 'map({category:.,enabled:true})' <<< "$CATEGORIES_JSON")"
if [[ "$MODE" == "inspect" ]]; then
  printf 'Proposed logs: %s\nNo changes made.\n' "$logs"
  exit 0
fi
[[ "$MODE" == "apply" && "${CHANGE_APPROVED:-}" == "yes" ]] || { echo "Explicit change approval required"; exit 1; }
# Conservative: never overwrite a setting or add a second export to this workspace.
jq -e --arg name "$SETTING_NAME" --arg ws "$WORKSPACE_ID" '
 (if type=="array" then . else .value end) as $items
 | ($items | type=="array") and
   (all($items[]; .name != $name and ((.workspaceId // .properties.workspaceId // "") | ascii_downcase) != ($ws | ascii_downcase)))
' <<< "$existing" >/dev/null || { echo "Existing destination or name; reconcile manually"; exit 1; }

# Exclusive change window required: list and create are not an atomic operation.
az monitor diagnostic-settings create --name "$SETTING_NAME" --resource "$RESOURCE_ID" \
  --workspace "$WORKSPACE_ID" --export-to-resource-specific true --logs "$logs" -o json
az monitor diagnostic-settings list --resource "$RESOURCE_ID" -o json
# Confirm actual table ingestion separately. No automatic rollback or resource creation.

# Examples (set variables, then run bash diagnostic-settings.sh; inspect first):
# Firewall: CATEGORIES_JSON='["AZFWNetworkRule","AZFWApplicationRule"]'
# Key Vault: CATEGORIES_JSON='["AuditEvent"]'
# Storage blob service: append /blobServices/default to storage resource ID
# CATEGORIES_JSON='["StorageRead","StorageWrite","StorageDelete"]'
