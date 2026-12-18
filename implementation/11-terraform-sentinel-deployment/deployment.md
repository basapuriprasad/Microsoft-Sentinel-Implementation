# Deployment

## Prerequisites

Approved Azure subscription, Terraform CLI 1.10+, Azure CLI, Entra-authenticated deployment identity, existing remote state container, and registered Microsoft.OperationalInsights, Microsoft.SecurityInsights, Microsoft.Insights and relevant source providers. The provider does not register namespaces automatically. Confirm workspace availability, naming, data residency and costs. Sentinel onboarding permissions may require subscription-scope contributor access as documented; use separately approved bootstrap privileges and narrower ongoing access. RBAC assignments require separate authorized role-assignment write permissions. Avoid permanent Owner.

## Local preparation

From this project directory:

```bash
cp environments/dev.tfvars.example environments/dev.tfvars
cp environments/dev.backend.hcl.example environments/dev.backend.hcl
# Edit both copies. Use approved names, region and state account.
az login
az account set --subscription "$APPROVED_SUBSCRIPTION"
export TF_VAR_subscription_id="$APPROVED_SUBSCRIPTION"
export ARM_SUBSCRIPTION_ID="$APPROVED_SUBSCRIPTION"
export ARM_USE_AZUREAD=true
terraform fmt -recursive
terraform init -backend=false
terraform validate
# Review and commit .terraform.lock.hcl separately through change control.
terraform init -reconfigure -backend-config=environments/dev.backend.hcl
terraform plan -var-file=environments/dev.tfvars -out=dev.tfplan
```

Verify account, state container/key, workspace name, all proposed creations and no replacements/deletions. Apply the exact approved plan from the same authenticated environment with terraform apply dev.tfplan. Treat saved plans as sensitive and never commit them. Before selecting prod, use a separate checkout/working directory, reviewed prod variables, distinct identity and backend. Do not migrate dev state into prod.

## Staged rollout

1. Deploy the foundation with optional settings disabled. Review Defender portal onboarding and Content Hub solution installation separately.
2. Review existing subscription diagnostic exports, policy assignments and destination. Enable enable_activity_export only if the setting is independently owned and required. This module exports all standard activity categories to the workspace. Verify AzureActivity and expected subscription.
3. Review existing Linux AMA agents, network, identity and DCRs. Populate linux_machine_ids only with approved existing machine IDs; this creates associations, not agents. Install and validate agents per Project 04. Avoid overlapping auth/authpriv collection.
4. Review group object IDs, effective inherited rights and PIM governance. Populate reader_group_ids only for approved standing read groups; eligible assignments are managed separately.
5. Validate both KQL queries and event availability in the workspace. If AzureActivity is absent in a new workspace, stage analytics resource deployment after data arrives (e.g. use a reviewed configuration with the analytics module omitted initially). The two rules are disabled by default. Enable only after controlled test evidence and owner approval. Review grouping, entity mapping, noise and latency before production use.

## Drift and recovery

Use terraform plan to inspect drift; do not import or overwrite portal-created resources automatically. Obtain approval for imports, preserve state backups and use stable resource addresses. Do not use -target as ordinary deployment orchestration. prevent_destroy is not a substitute for resource locks, policy or backups; removing configuration can remove the lifecycle protection. Do not run destroy against an operational SIEM. Roll back an owned change with reviewed configuration and plan, preserving retained logs and unrelated settings.
