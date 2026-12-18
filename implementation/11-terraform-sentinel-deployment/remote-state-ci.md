# Remote state and delivery

## State bootstrap

A separate authorized administrator creates the state resource group, general-purpose v2 storage account and distinct private containers for dev/prod before initialization. Enable secure transfer, disable public blob access and shared-key access where compatible, enable blob versioning and soft delete, and use approved network access. Backend identity needs Storage Blob Data Contributor on its specific container. Storage account Reader is additionally needed when management-plane endpoint lookup is used. State access is separate from deployment RBAC. Blob leases provide state locking; do not force-unlock without confirming no active writer.

The example backend uses Entra ID data-plane authentication. Local users can use Azure CLI authentication; CI should use workload identity federation. Configure AzureRM provider and backend with ARM_USE_OIDC=true, ARM_USE_AZUREAD=true, ARM_CLIENT_ID, ARM_TENANT_ID and ARM_SUBSCRIPTION_ID; set TF_VAR_subscription_id consistently. Use the runner's OIDC token mechanism, not a stored client secret. Confirm the supported backend authentication mode and network path. Never pass secrets via backend-config.

## CI/CD

ci/terraform-validation.yml is a workflow example inside this project, not an active repository workflow. After repository-owner review, install it at .github/workflows/sentinel-terraform-validation.yml. It initializes without a remote backend and validates configuration without Azure credentials. It formats in the runner rather than enforcing repository formatting; use terraform fmt -check -recursive after the initial format baseline is committed. Pin reviewed action commit SHAs and commit the generated provider lock file before production use.

For deployment, create separate protected GitHub environments and federated Entra identities per environment. Bind the credential subject to the exact repo/environment, enable required reviewers and branch protections, and grant id-token: write only to protected deployment jobs. Do not expose Azure credentials or state to pull-request workflows, particularly untrusted forks. Do not use pull_request_target to run untrusted code.

Delivery gates:

1. Pull request: fmt, backend-free init, validate, dependency and IaC scanning.
2. Protected plan: checkout reviewed commit, authenticate with OIDC, initialize correct environment backend, run plan, reject unintended deletion/replacement and record change approval.
3. Protected apply: approval gate, same commit, lock file, variables, backend and exact approved plan; verify plan integrity and state freshness. Store plans only in access-controlled short-retention storage, not public artifacts.
4. Post-apply: verify resources, ingestion, permissions, detection status and cost. Schedule drift review independently.

No automatic production apply is supplied. Pipeline activation, federated identity provisioning and branch protection require explicit owner action.

References:
- https://developer.hashicorp.com/terraform/language/backend/azurerm
- https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect
