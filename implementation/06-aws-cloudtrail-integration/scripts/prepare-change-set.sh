#!/usr/bin/env bash
# Inspect by default; optional mode prepares an unexecuted CREATE change set.
set -euo pipefail
: "${AWS_REGION:?Set approved AWS region}"
: "${EXPECTED_ACCOUNT:?Set approved AWS account ID}"
: "${PARAMETERS_FILE:?Set path to reviewed local parameter JSON}"
: "${STACK_NAME:?Set a new approved stack name}"
MODE="${MODE:-inspect}"
cd "$(dirname "$0")/.."
actual="$(aws sts get-caller-identity --query Account --output text --region "$AWS_REGION")"
[[ "$actual" == "$EXPECTED_ACCOUNT" && "$actual" =~ ^[0-9]{12}$ && "$actual" != 000000000000 ]] || { echo "Wrong AWS account"; exit 1; }
jq -e --arg account "$actual" '
  type=="array" and
  ([.[]|select(.ParameterKey=="EnableLogging" and .ParameterValue=="false")]|length==1) and
  ([.[]|select(.ParameterKey=="WorkspaceId" and .ParameterValue!="00000000-0000-0000-0000-000000000006")]|length==1) and
  ([.[]|select(.ParameterKey=="OidcProviderArn" and (.ParameterValue|startswith("arn:aws:iam::"+$account+":oidc-provider/")))]|length==1)
' "$PARAMETERS_FILE" >/dev/null
aws cloudformation validate-template --template-body file://cloudformation.json --region "$AWS_REGION"
if [[ "$MODE" == inspect ]]; then echo "No changes made."; exit 0; fi
[[ "$MODE" == prepare && "${CHANGE_APPROVED:-}" == yes ]] || { echo "Explicit approval required"; exit 1; }
aws cloudformation create-change-set --stack-name "$STACK_NAME" --change-set-name "sentinel-cloudtrail-$(date -u +%Y%m%d%H%M%S)" --change-set-type CREATE --template-body file://cloudformation.json --parameters "file://$PARAMETERS_FILE" --capabilities CAPABILITY_NAMED_IAM --region "$AWS_REGION"
echo "Change set submitted for review only. This script never executes it."
