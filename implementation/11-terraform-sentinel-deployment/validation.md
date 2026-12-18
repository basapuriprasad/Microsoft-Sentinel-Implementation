# Validation and acceptance

The Terraform configuration is authored as a reference. Terraform CLI and provider validation, remote backend initialization, GitHub Actions execution, Azure deployment and live KQL were not performed. The workflow is supplied as an inactive example. Generate and review the dependency lock file in a trusted environment.

| Check | Expected evidence |
|---|---|
| Terraform fmt/init/validate | Successful local and CI validation with reviewed provider lock |
| Plan review | New intended resources only; no unrelated changes |
| Backend | Separate dev/prod containers and keys; Entra auth and state lock |
| Foundation | Workspace and Sentinel correctly onboarded |
| DCR | Correct source, stream, destination and approved association |
| Diagnostics | Known AzureActivity event; no duplicate export |
| RBAC | Approved group access; unrelated principals denied |
| Detection | Disabled default; KQL validated before enabling |
| CI/CD | No untrusted PR access to state or credentials; protected OIDC apply |
| Recovery | State restore/drift procedure reviewed; logs preserved |

Record actual outputs, resource aliases, change approval and reviewer. Never publish state, plan files, real identifiers, credentials or customer evidence.
