# Sentinel deployment evidence

Development-environment Azure portal screenshots from the December 2026 implementation exercise. Organization-specific identifiers and account details have been masked. These screenshots document initial infrastructure provisioning, not end-to-end operational acceptance.

## Resource groups

Dedicated security and Terraform-state resource groups in Central India.

![Resource groups](01-resource-group.png)

## Terraform remote state

The development state container contains the `dev.tfstate` blob. Microsoft Entra user authentication is shown. The actual state contents are intentionally excluded.

![Terraform remote state](02-terraform-backend.png)

## Log Analytics workspace

A development workspace is present in Central India.

![Log Analytics workspace](03-log-analytics-workspace.png)

## Sentinel infrastructure

The security resource group contains the Log Analytics workspace and SecurityInsights solution, with development and Terraform management tags. This confirms the solution resource is present, not Defender portal onboarding or successful telemetry ingestion.

![Sentinel infrastructure](04-sentinel-infrastructure.png)

## Storage account

Dedicated storage infrastructure is present for the Terraform backend.

![Storage account](05-storage-account-overview.png)

## Troubleshooting and validation boundary

See [deployment troubleshooting](troubleshooting.md) for the observed diagnostic-setting conflict and Entra permission error. Full deployment recovery, connector ingestion, analytics, SOAR, monitoring and CI/CD execution are not established by these screenshots. Retain original evidence privately, and publish only approved redacted copies.
