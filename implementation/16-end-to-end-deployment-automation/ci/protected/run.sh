#!/usr/bin/env bash
# Protected GitHub-hosted runner only. Never enable shell tracing.
set -euo pipefail
umask 077
ci="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(cd "$ci/../.." && pwd)"
mode="${1:?plan, apply or drift required}"
[[ "$mode" == plan || "$mode" == apply || "$mode" == drift ]]
[[ "${PROTECTION_READY:-}" == true && -n "${CHANGE_REFERENCE:-}" ]]
[[ "$REPO_PRIVATE" == true && "$GITHUB_REF" == refs/heads/main && "$GITHUB_RUN_ATTEMPT" == 1 ]]
[[ "$(git -C "$root" rev-parse HEAD)" == "$GITHUB_SHA" ]]
git -C "$root" diff HEAD --quiet --
lock="$root/.terraform.lock.hcl"
git -C "$root" ls-files --error-unmatch -- .terraform.lock.hcl >/dev/null
[[ -s "$lock" ]]
base="$RUNNER_TEMP/sentinel-ci"
mkdir -m 700 "$base"
trap 'rm -rf -- "$base"' EXIT
artifact="$RUNNER_TEMP/sentinel-artifact"
export PYTHONPATH="$ci:$root" TF_DATA_DIR="$base/tfdata" TF_IN_AUTOMATION=1
export ARM_USE_OIDC=true ARM_USE_CLI=false ARM_USE_AZUREAD=true
# Credentials are supplied only through environment, never backend config.
python - "$base" <<'PY'
import json, os, subprocess, sys
from pathlib import Path
from guard import validate_scope
from prepare import render
c = json.loads(os.environ['CUSTOMER_CONFIG_JSON'])
account = json.loads(subprocess.check_output(['az', 'account', 'show', '-o', 'json'], text=True))
validate_scope(c, os.environ, account)
v, b, _ = render(c)
p = Path(sys.argv[1])
(p / 'customer.tfvars.json').write_text(json.dumps(v, sort_keys=True))
(p / 'backend.hcl').write_text(''.join(f'{k} = {json.dumps(b[k])}\n' for k in sorted(b)))
PY
unset CUSTOMER_CONFIG_JSON
for provider in Microsoft.OperationalInsights Microsoft.SecurityInsights Microsoft.Insights; do
  [[ "$(az provider show --namespace "$provider" --subscription "$ARM_SUBSCRIPTION_ID" --query registrationState -o tsv)" == Registered ]]
done
# Suppress sensitive Terraform output; failure summaries contain no plan values.
quiet() {
  local label="$1"; shift
  if ! "$@" >"$base/$label.log" 2>&1; then
    echo "Failed: $label. Reproduce only in an authorized restricted environment." >&2
    return 1
  fi
}
quiet init terraform -chdir="$root" init -input=false -lockfile=readonly -backend-config="$base/backend.hcl"
quiet validate terraform -chdir="$root" validate -no-color
if [[ "$mode" == drift ]]; then
  rc=0
  terraform -chdir="$root" plan -refresh-only -input=false -lock-timeout=5m -detailed-exitcode -var-file="$base/customer.tfvars.json" >"$base/drift.log" 2>&1 || rc=$?
  case "$rc" in
    0) echo 'Refresh-only plan: no detected drift.' >> "$GITHUB_STEP_SUMMARY";;
    2) echo 'Refresh-only plan: drift detected; investigate. No state apply performed.' >> "$GITHUB_STEP_SUMMARY"; exit 1;;
    *) echo 'Drift check failed; investigate in restricted environment.' >&2; exit 1;;
  esac
  exit 0
fi
printf '%s\n' "$PLAN_CERT_PEM" > "$base/cert.pem"
openssl x509 -in "$base/cert.pem" -noout -checkend 0 >/dev/null
if [[ "$mode" == plan ]]; then
  mkdir -m 700 "$artifact"
  quiet plan terraform -chdir="$root" plan -input=false -lock-timeout=5m -var-file="$base/customer.tfvars.json" -out="$base/approved.tfplan"
  terraform -chdir="$root" show -json "$base/approved.tfplan" 2>"$base/show.err" | python "$ci/guard.py" inspect >> "$GITHUB_STEP_SUMMARY"
  terraform -chdir="$root" show -no-color "$base/approved.tfplan" > "$base/review.txt" 2>"$base/review.err"
  plan_sha="$(python "$ci/guard.py" pack --directory "$base" --lock "$lock" --bundle "$base/plan.zip")"
  openssl cms -encrypt -aes-256-gcm -binary -in "$base/plan.zip" -outform DER -out "$artifact/plan.cms" "$base/cert.pem"
  cipher_sha="$(sha256sum "$artifact/plan.cms" | cut -d' ' -f1)"
  printf 'plan_sha=%s\ncipher_sha=%s\n' "$plan_sha" "$cipher_sha" >> "$GITHUB_OUTPUT"
  printf '\nPlan SHA-256: `%s`\n\nEncrypted bundle SHA-256: `%s`\n' "$plan_sha" "$cipher_sha" >> "$GITHUB_STEP_SUMMARY"
else
  [[ "$EXPECTED_CIPHER_SHA" =~ ^[a-f0-9]{64}$ && "$EXPECTED_PLAN_SHA" =~ ^[a-f0-9]{64}$ ]]
  [[ "$(sha256sum "$artifact/plan.cms" | cut -d' ' -f1)" == "$EXPECTED_CIPHER_SHA" ]]
  printf '%s\n' "$PLAN_KEY_PEM" > "$base/key.pem"
  unset PLAN_KEY_PEM
  openssl cms -decrypt -binary -inform DER -in "$artifact/plan.cms" -recip "$base/cert.pem" -inkey "$base/key.pem" -out "$base/plan.zip"
  python "$ci/guard.py" unpack --directory "$base" --lock "$lock" --bundle "$base/plan.zip" --expected-plan "$EXPECTED_PLAN_SHA"
  terraform -chdir="$root" show -json "$base/approved.tfplan" 2>"$base/show.err" | python "$ci/guard.py" inspect >> "$GITHUB_STEP_SUMMARY"
  quiet apply terraform -chdir="$root" apply -input=false -lock-timeout=5m "$base/approved.tfplan"
  echo 'Approved foundation plan submitted. Complete operational verification separately.' >> "$GITHUB_STEP_SUMMARY"
  quiet verify bash "$root/verify.sh" "$base"
  echo 'Foundation verification command exited successfully; source evidence and acceptance remain manual.' >> "$GITHUB_STEP_SUMMARY"
fi
