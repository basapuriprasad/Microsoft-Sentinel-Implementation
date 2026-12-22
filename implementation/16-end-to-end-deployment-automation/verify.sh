#!/usr/bin/env bash
# Read-only checks; a nonzero row count is not proof of complete ingestion.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
out="$(cd "${1:?Prepared directory required}" && pwd)"
vars="$out/customer.tfvars.json"
readarray -t cfg < <(python -c 'import json,sys; c=json.load(open(sys.argv[1])); print(c["tenant_id"]); print(c["subscription_id"]); print(c["name_prefix"]+"-"+c["environment"]); print(str(c["activity_export"]).lower()); print(str(bool(c["linux_machine_ids"])).lower())' "$vars")
[[ "${#cfg[@]}" == 5 ]]
[[ "$(az account show --query tenantId -o tsv)" == "${cfg[0]}" ]]
[[ "$(az account show --query id -o tsv)" == "${cfg[1]}" ]]
workspace="/subscriptions/${cfg[1]}/resourceGroups/rg-${cfg[2]}-security/providers/Microsoft.OperationalInsights/workspaces/law-${cfg[2]}-security"
guid="$(az resource show --ids "$workspace" --subscription "${cfg[1]}" --query properties.customerId -o tsv)"
[[ -n "$guid" ]]
az rest --method get --subscription "${cfg[1]}" --url "https://management.azure.com$workspace/providers/Microsoft.SecurityInsights/onboardingStates/default?api-version=2024-03-01" -o json
for table in AzureActivity Syslog; do
  if [[ "$table" == AzureActivity && "${cfg[3]}" != true ]]; then continue; fi
  if [[ "$table" == Syslog && "${cfg[4]}" != true ]]; then continue; fi
  echo "Checking $table (last 24 hours)"
  az monitor log-analytics query --workspace "$guid" --analytics-query "$table | where TimeGenerated > ago(24h) | summarize Records=count(), Latest=max(TimeGenerated)" -o json
 done
 echo 'Review expected sources and actual test events; complete handoffs.json separately.'
