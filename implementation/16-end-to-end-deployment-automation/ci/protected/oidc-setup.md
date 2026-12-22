# Protected environments and OIDC

Configure four environment-bound workload identities, not a shared client secret.

| Environment | Azure role approach | State container |
|---|---|---|
| sentinel-dev-plan | Scoped resource reads and required plan/query permissions | tfstate-dev |
| sentinel-dev-apply | Approved deployment writes and verification reads | tfstate-dev |
| sentinel-prod-plan | Scoped resource reads and required plan/query permissions | tfstate-prod |
| sentinel-prod-apply | Approved deployment writes and verification reads | tfstate-prod |

Use separate state accounts/subscriptions for environments where policy requires. Plan identities also need Storage Blob Data Contributor on their exact state container to read state and acquire/release its blob lease; this is not pure data-plane read-only access. Limit this capability to the approved container and monitor state access. Apply identities need the same container access and only required resource operations, including subscription-scoped bootstrap rights if creating a new RG, diagnostic setting writes if selected, and separately approved role-assignment permissions if selected. Avoid standing Owner and broad role-assignment rights; use approved bootstrap or conditional scoped delegation. Verify resource providers are registered first. The runner will not register providers.

In Entra ID, create separate application/service principals or user-assigned managed identities and federated credentials for the exact customer repository and environment. Example trust claims:

```json
{
  "issuer": "https://token.actions.githubusercontent.com",
  "subject": "repo:customer-org/private-sentinel:environment:sentinel-dev-plan",
  "audiences": ["api://AzureADTokenExchange"]
}
```

Repeat with the exact case-sensitive subject for each environment. No wildcard subject and no federated credential for pull requests. Confirm actual customized subject claims if organizational OIDC templates are in use. Grant only appropriate roles after independently verifying the principal object ID. The Azure Login action uses short-lived OIDC tokens for CLI; AzureRM provider and backend use OIDC via environment variables, with no credential material embedded in backend settings. Test token renewal and saved-plan apply under separate identities in dev.

## GitHub protection

Configure required reviewers independently for both plan and apply environments; prevent self-review, restrict deployments to protected main, disable bypass where supported and require code review on workflow/module changes. For private repositories native reviewer availability depends on GitHub plan (for example, Enterprise is needed where private required reviewers are not available). If the customer's plan does not support required protection, do not enable this template unless an equivalent independently enforced deployment approval mechanism is integrated and tested. The runner cannot inspect or certify protection rules. PROTECTION_READY=true is an administrator assertion only; set it after protection setup, not as a substitute for approval. Environment names may be created without rules by GitHub, so pre-create them deliberately.

Each environment requires AZURE_CLIENT_ID, AZURE_TENANT_ID, AZURE_SUBSCRIPTION_ID and CUSTOMER_CONFIG_JSON secrets. The client/tenant/subscription IDs identify the authorized environment; they are not client secrets. CUSTOMER_CONFIG_JSON contains the existing Project 16 customer schema, not the unified orchestrator file. Keep matching customer values in plan and apply for the same target. Set container_name to tfstate-dev or tfstate-prod and the matching isolated backend key. Store PLAN_CERT_PEM in both matching environments and PLAN_KEY_PEM only in apply. Never use real customer values in the public repository. Do not enable debug tracing or expose tokens to PR jobs. Plan/apply jobs are manual and never invoked by pull_request_target.
