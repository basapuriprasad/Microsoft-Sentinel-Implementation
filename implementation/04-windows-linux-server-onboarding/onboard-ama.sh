#!/usr/bin/env bash
# One existing machine. Requires Azure CLI and jq. Default mode performs reads only.
set -euo pipefail
: "${RESOURCE_ID:?Set full Azure VM or Arc machine resource ID}"
: "${DCR_ID:?Set full approved OS-specific DCR ID}"
: "${ASSOCIATION_NAME:?Set approved association name}"
MODE="${MODE:-inspect}"
az account show --query '{tenant:tenantId,subscription:id}' -o json
machine="$(az resource show --ids "$RESOURCE_ID" -o json)"
rule="$(az resource show --ids "$DCR_ID" -o json)"
kind="$(jq -er '.type|ascii_downcase' <<< "$machine")"
os="$(jq -er '(.properties.storageProfile.osDisk.osType // .properties.osType)|ascii_downcase' <<< "$machine")"
name="$(jq -er '.name' <<< "$machine")"
rg="$(jq -er '.resourceGroup' <<< "$machine")"
region="$(jq -er '.location' <<< "$machine")"
sub="$(cut -d/ -f3 <<< "$RESOURCE_ID")"
[[ "$(jq -r '.type|ascii_downcase' <<< "$rule")" == "microsoft.insights/datacollectionrules" ]]
[[ "$(jq -r '.kind|ascii_downcase' <<< "$rule")" == "$os" ]]
case "$os" in
  windows) ext=AzureMonitorWindowsAgent; stream=Microsoft-SecurityEvent;;
  linux) ext=AzureMonitorLinuxAgent; stream=Microsoft-Syslog;;
  *) echo "Unsupported OS"; exit 1;;
esac
jq -e --arg stream "$stream" 'any(.properties.dataFlows[]; any(.streams[]; . == $stream))' <<< "$rule" >/dev/null
case "$kind" in
  microsoft.compute/virtualmachines)
    jq -e '(.identity.type // "")|contains("SystemAssigned")' <<< "$machine" >/dev/null
    exts="$(az vm extension list --resource-group "$rg" --vm-name "$name" --subscription "$sub" -o json)"
    ;;
  microsoft.hybridcompute/machines)
    [[ "$(jq -r '.properties.status' <<< "$machine")" == "Connected" ]]
    exts="$(az connectedmachine extension list --resource-group "$rg" --machine-name "$name" --subscription "$sub" -o json)"
    ;;
  *) echo "Unsupported resource type"; exit 1;;
esac
associations="$(az monitor data-collection rule association list-by-resource --resource "$RESOURCE_ID" -o json)"
jq . <<< "$associations"
jq . <<< "$exts"
printf 'Machine: %s; OS: %s; extension: %s; DCR: %s\n' "$name" "$os" "$ext" "$DCR_ID"
if [[ "$MODE" == inspect ]]; then exit 0; fi
[[ "$MODE" == apply && "${CHANGE_APPROVED:-}" == yes ]] || { echo "Explicit approval required"; exit 1; }
# Conservative: do not add to or modify existing association sets.
jq -e 'type=="array" and length==0' <<< "$associations" >/dev/null || { echo "Existing associations; review manually"; exit 1; }
# Extension names are customizable: check both name and extension type.
jq -e 'type=="array"' <<< "$exts" >/dev/null
if jq -e --arg e "$ext" 'any(.[]; .name == $e or .typePropertiesType == $e or .properties.type == $e)' <<< "$exts" >/dev/null; then
  echo "Existing AMA extension; preserve and review its status/settings before association."
  [[ "${EXISTING_AMA_REVIEWED:-}" == yes ]] || exit 1
else
  if [[ "$kind" == microsoft.compute/virtualmachines ]]; then
    az vm extension set --name "$ext" --publisher Microsoft.Azure.Monitor --ids "$RESOURCE_ID" --enable-auto-upgrade true
  else
    az connectedmachine extension create --name "$ext" --publisher Microsoft.Azure.Monitor --type "$ext" --machine-name "$name" --resource-group "$rg" --location "$region" --subscription "$sub" --enable-auto-upgrade true
  fi
fi
# Recheck in the approved exclusive change window. This is not an atomic lock.
az monitor data-collection rule association list-by-resource --resource "$RESOURCE_ID" -o json | jq -e 'type=="array" and length==0' >/dev/null
az monitor data-collection rule association create --name "$ASSOCIATION_NAME" --rule-id "$DCR_ID" --resource "$RESOURCE_ID"
az monitor data-collection rule association list-by-resource --resource "$RESOURCE_ID" -o json
echo "Configuration submitted. Verify extension health and actual ingestion separately."
