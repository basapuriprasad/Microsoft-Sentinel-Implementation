# 11 — Terraform-Based Microsoft Sentinel Deployment

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [Remote state and CI/CD](remote-state-ci.md) · [Validation](validation.md) · [KQL checks](verification.kql)

## Objective

Deploy a reusable Sentinel foundation with Terraform, separate infrastructure from collection, diagnostic settings, RBAC and detection content, and keep changes reviewable through remote state and an approved delivery pipeline.

## Architecture

```mermaid
flowchart LR
 A[Reviewed Terraform configuration] --> B[Plan and validation]
 B --> C[Approved deployment identity]
 C --> D[Foundation module]
 C --> E[Collection module]
 C --> F[Diagnostics module]
 C --> G[Access module]
 C --> H[Analytics module]
 D --> W[Log Analytics and Sentinel]
 E --> W
 F --> W
 G --> W
 H --> W
 C --> S[Entra-authenticated Blob remote state]
 W --> P[Defender portal]
```

## Modules

| Module | Resources |
|---|---|
| foundation | Resource group, Log Analytics workspace, Sentinel onboarding |
| collection | Linux Syslog DCR, optional existing VM/Arc associations |
| diagnostics | Optional subscription Azure Activity diagnostic export |
| access | Optional Sentinel Reader assignments to reviewed groups |
| analytics | Two scheduled Azure Activity detections, disabled by default |

Environment examples use separate dev/prod backend containers and keys. Terraform manages a new workspace, not an existing one by default. Import existing resources only through approved state onboarding. The example is pinned to AzureRM 4.39.0 and Terraform 1.10+ for a reproducible reference; review upgrades and generate a provider lock file before deployment.

No VMs, Arc registration, AMA installation, Defender portal onboarding, content hub installation or data lake activation is automated. The Linux associations require existing healthy AMA machines. Azure Activity export must not duplicate policy-managed exports. The workspace has local authentication disabled, workspace-context access and no daily ingestion cap. Review compatibility and actual cost before deployment.

## Safe defaults

- Optional export and analytics enabled flags are false.
- No machine associations or human role assignments until supplied.
- Workspace and Sentinel onboarding have prevent_destroy lifecycle guards.
- No embedded access keys or client secrets.
- CI workflow example validates without Azure credentials; promotion is separately reviewed.

## References

- https://registry.terraform.io/providers/hashicorp/azurerm/4.39.0/docs/resources/sentinel_log_analytics_workspace_onboarding
- https://registry.terraform.io/providers/hashicorp/azurerm/4.39.0/docs/resources/sentinel_alert_rule_scheduled
- https://registry.terraform.io/providers/hashicorp/azurerm/4.39.0/docs/resources/monitor_data_collection_rule
- https://developer.hashicorp.com/terraform/language/backend/azurerm
- https://learn.microsoft.com/en-us/azure/sentinel/quickstart-onboard
