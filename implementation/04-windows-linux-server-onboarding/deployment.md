# Deployment and permissions

## Prerequisites

An approved Sentinel-enabled Log Analytics workspace, supported Windows/Linux operating systems, Azure CLI with connectedmachine and monitor-control-service commands available, jq, an approved security resource group, source inventory, change window and outbound service connectivity. Register Microsoft.Insights and relevant Microsoft.Compute or Microsoft.HybridCompute providers through an authorized administrator. For Arc also review Microsoft.GuestConfiguration registration.

| Operation | Access pattern |
|---|---|
| Arc onboarding | Azure Connected Machine Onboarding at target resource group; local admin/root |
| Arc extension | Azure Connected Machine Resource Administrator or equivalent scoped permissions |
| Azure VM extension | VM extension write and VM read permissions, e.g. scoped Virtual Machine Contributor |
| DCR deployment | Monitoring Contributor or equivalent scoped DCR permissions and destination access |
| DCR association | Association write at monitored resource and DCR read |
| Workspace verification | Approved Log Analytics query permissions |

Do not use subscription Owner for routine deployment. The script expects a preconfigured system-assigned identity for Azure VMs; it does not change identities. Arc uses its connected machine identity. Review existing user-assigned AMA settings before any extension changes.

## Create DCRs

Use an approved resource group and the destination workspace region. Review the example XPath and facility selection with detection owners. Install required Content Hub solutions and validate ARM before deployment. Use new unique DCR names to avoid overwriting existing configuration.

```bash
az deployment group validate -g "$DCR_RG" --template-file windows-dcr.json \
  --parameters location="$WORKSPACE_REGION" workspaceResourceId="$WORKSPACE_ID" dcrName="$WINDOWS_DCR_NAME"
az deployment group what-if -g "$DCR_RG" --template-file windows-dcr.json \
  --parameters location="$WORKSPACE_REGION" workspaceResourceId="$WORKSPACE_ID" dcrName="$WINDOWS_DCR_NAME"
# After approval:
az deployment group create -g "$DCR_RG" --template-file windows-dcr.json \
  --parameters location="$WORKSPACE_REGION" workspaceResourceId="$WORKSPACE_ID" dcrName="$WINDOWS_DCR_NAME"
```

Repeat with linux-dcr.json and the approved Linux DCR name. The output provides dcrResourceId. These examples assume public Azure service connectivity; for private connectivity configure supported DCE/AMPLS and Arc private link requirements separately.

## Azure Arc registration

For non-Azure servers, generate the official Windows/Linux onboarding script in Azure Arc > Machines > Add. Review the download, tenant, subscription, resource group, region and any SQL discovery implications before running as local admin/root. Use interactive authentication for one pilot server or an approved onboarding identity for scale. Never publish secrets or enrollment logs.

After installing the Connected Machine agent using the official script, if registration is not already completed, the documented interactive command is:

```bash
azcmagent connect --subscription-id "$SUBSCRIPTION_ID" --tenant-id "$TENANT_ID" \
  --resource-group "$ARC_RG" --location "$ARC_REGION" --use-device-code
azcmagent show
```

On Windows run the equivalent command in elevated PowerShell using the installed azcmagent.exe and actual approved parameters. Do not run connect on a machine already registered elsewhere. Verify Connected status, correct resource and identity before AMA deployment. Azure native VMs skip this step.

## AMA and association

Set RESOURCE_ID to the full VM or Arc machine ARM ID, DCR_ID to the correct OS-specific rule ID, and ASSOCIATION_NAME to an approved new association name. Run the script in inspection mode first:

```bash
MODE=inspect bash onboard-ama.sh
# After reviewing all current associations and extension ownership:
MODE=apply CHANGE_APPROVED=yes bash onboard-ama.sh
```

The script installs the OS-specific extension only if it does not already exist, then creates an association only when none exists. It stops if other associations exist rather than guessing whether they overlap. Review policy-managed deployments separately. It does not migrate an existing legacy agent.

## Safe verification

Windows: use Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4624; StartTime=(Get-Date).AddMinutes(-30)} on an authorized pilot host after a normal approved test login. Compare timestamps and event ID in SecurityEvent. Check effective audit policy using auditpol /get /category:*; changes require a separate approved policy update. Do not clear the event log, lock accounts or simulate compromise merely to test ingestion.

Linux: create a harmless synthetic marker using logger -p authpriv.notice -t sentinel-lab "AMA onboarding verification"; confirm locally using journalctl or the configured Syslog file, then run the Syslog marker query. Do not include credentials or sensitive information.

Verify the source resource ID, correct table, matching event time and ingestion delay. Monitor cost and duplicate collection before scaling.

## Rollback

Document newly created extension and DCRA ownership. Remove only the new association if authorized, then verify remaining monitoring. Do not uninstall AMA or disconnect Arc if other monitoring or management depends on them. Remove a newly created unused DCR only after checking all associations. Historical data is governed by retention, not agent removal.
