#!/usr/bin/env bash
# Inspect by default; optional standing read-only grant to one approved group and workspace.
set -euo pipefail
: "${EXPECTED_TENANT:?Set approved tenant ID}"
: "${EXPECTED_SUBSCRIPTION:?Set approved subscription ID}"
: "${WORKSPACE_ID:?Set approved workspace ARM ID}"
: "${GROUP_OBJECT_ID:?Set approved Entra security group object ID}"
: "${ROLE_GUID:?Set approved Telemetry Reader custom role GUID}"
MODE="${MODE:-inspect}"
guid='^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
[[ "$GROUP_OBJECT_ID" =~ $guid && "$ROLE_GUID" =~ $guid ]]
[[ "$(az account show --query tenantId -o tsv)" == "$EXPECTED_TENANT" ]]
[[ "$(az account show --query id -o tsv)" == "$EXPECTED_SUBSCRIPTION" ]]
ws="$(az resource show --ids "$WORKSPACE_ID" -o json)"
[[ "$(jq -r '.type|ascii_downcase' <<< "$ws")" == microsoft.operationalinsights/workspaces ]]
rg="$(jq -er '.resourceGroup' <<< "$ws")"
[[ "${WORKSPACE_ID,,}" == "/subscriptions/${EXPECTED_SUBSCRIPTION,,}/resourcegroups/${rg,,}/providers/microsoft.operationalinsights/workspaces/"* ]]
scope="/subscriptions/$EXPECTED_SUBSCRIPTION/resourceGroups/$rg"
role="$(az role definition list --name "$ROLE_GUID" --scope "$scope" -o json)"
jq -e --arg scope "$scope" '
 length==1 and .[0].roleType=="CustomRole" and
 (.[0].assignableScopes|map(ascii_downcase))==[($scope|ascii_downcase)] and
 (.[0].permissions|length)==1 and
 (.[0].permissions[0] as $p |
 ($p.actions|map(ascii_downcase)|sort)==(["Microsoft.OperationalInsights/workspaces/read","Microsoft.OperationalInsights/workspaces/query/read","Microsoft.OperationalInsights/workspaces/query/Heartbeat/read","Microsoft.OperationalInsights/workspaces/query/AzureActivity/read"]|map(ascii_downcase)|sort) and
 ($p.notActions|length)==0 and ($p.dataActions|length)==0 and ($p.notDataActions|length)==0)
' <<< "$role" >/dev/null
az role assignment list --scope "$WORKSPACE_ID" --include-inherited --all --fill-principal-name false -o json
echo "Verify group identity, membership and effective privileges before grant."
if [[ "$MODE" == inspect ]]; then exit 0; fi
[[ "$MODE" == apply && "${CHANGE_APPROVED:-}" == yes && "${GROUP_REVIEWED:-}" == yes ]] || { echo "Explicit approval and group review required"; exit 1; }
az role assignment create --assignee-object-id "$GROUP_OBJECT_ID" --assignee-principal-type Group --role "$ROLE_GUID" --scope "$WORKSPACE_ID"
echo "Verify exact role assignment and effective access; this is not a PIM eligible assignment."
