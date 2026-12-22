#!/usr/bin/env bash
# Azure CLI-authenticated local operator workflow. Never run from untrusted code.
set -euo pipefail
umask 077
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mode="${1:?Usage: bash deploy.sh plan|apply /private/prepared-directory [approved-sha256]}"
out="$(cd "${2:?Prepared directory required}" && pwd)"
[[ "$out" != "$root" && "$out" != "$root/"* ]]
[[ "$mode" == plan || "$mode" == apply ]]
vars="$out/customer.tfvars.json"
backend="$out/backend.hcl"
plan="$out/approved.tfplan"
readarray -t scope < <(python -c 'import json,sys; c=json.load(open(sys.argv[1])); print(c["tenant_id"]); print(c["subscription_id"])' "$vars")
[[ "${#scope[@]}" == 2 ]]
[[ "$(az account show --query tenantId -o tsv)" == "${scope[0]}" ]]
[[ "$(az account show --query id -o tsv)" == "${scope[1]}" ]]
# Use a clean CLI-authenticated session, not an inherited CI/service-principal setup.
for name in ARM_CLIENT_ID ARM_CLIENT_SECRET ARM_CLIENT_CERTIFICATE_PATH ARM_USE_OIDC ARM_USE_MSI ARM_ACCESS_KEY ARM_SAS_TOKEN TF_CLI_ARGS TF_CLI_ARGS_plan TF_CLI_ARGS_apply TF_WORKSPACE; do
  [[ -z "${!name:-}" ]] || { echo "Unset $name before using this local runner"; exit 1; }
done
export ARM_TENANT_ID="${scope[0]}" ARM_SUBSCRIPTION_ID="${scope[1]}" ARM_USE_AZUREAD=true
export TF_DATA_DIR="$out/terraform-data"
export TF_IN_AUTOMATION=1
for provider in Microsoft.OperationalInsights Microsoft.SecurityInsights Microsoft.Insights; do
  [[ "$(az provider show --namespace "$provider" --subscription "${scope[1]}" --query registrationState -o tsv)" == Registered ]] || { echo "Provider not registered: $provider"; exit 1; }
done
if [[ "$mode" == plan ]]; then
  terraform -chdir="$root" init -input=false -reconfigure -backend-config="$backend"
  terraform -chdir="$root" validate
  terraform -chdir="$root" plan -input=false -var-file="$vars" -out="$plan"
else
  : "${CHANGE_APPROVAL_REFERENCE:?Set an actual reviewed change reference}"
  [[ "${3:-}" =~ ^[0-9a-f]{64}$ ]]
  [[ "$(sha256sum "$plan" | awk '{print $1}')" == "$3" ]]
fi
# Stream plan JSON without persisting another sensitive artifact.
terraform -chdir="$root" show -json "$plan" | PYTHONPATH="$root" python -c 'import json,sys; from prepare import reject_destructive; reject_destructive(json.load(sys.stdin))'
if [[ "$mode" == plan ]]; then
  echo 'Review the entire plan and dependency lock file before approving this digest:'
  sha256sum "$plan"
else
  terraform -chdir="$root" apply -input=false "$plan"
  echo 'Apply submitted; complete ingestion and handoff verification separately.'
fi
