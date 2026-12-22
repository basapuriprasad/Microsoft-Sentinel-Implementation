# Native Microsoft log sources and scheduled analytics

This extension consumes the private Project 16 prepared customer.tfvars.json. It manages new native diagnostic exports and selected scheduled analytics through Azure CLI and documented ARM APIs. It is a separate change stage, not a second Terraform state owner for Azure Activity. Keep source inventory private.

| Source | Path | Destination |
|---|---|---|
| Azure Activity | Existing Project 16 Terraform diagnostics module | AzureActivity |
| Entra ID | Tenant-level Microsoft.AADIAM diagnostic settings | SigninLogs, AuditLogs |
| Azure Firewall | Resource-specific diagnostic settings | AZFWNetworkRule |
| Key Vault | Resource-specific AuditEvent | AZKVAuditLogs |
| Storage Blob | Diagnostic settings on blobServices/default | StorageBlobLogs |
| Defender XDR and supported Defender for Cloud alerts | Defender portal primary workspace integration, automatically connected for licensed customers on portal onboarding | SecurityIncident and SecurityAlert where applicable |
| Defender raw events | Select supported DeviceProcessEvents and EmailEvents streaming in the Defender XDR connector | DeviceProcessEvents, EmailEvents |

This code configures the native diagnostic data paths; it does not create every Content Hub solution or connector UI object. Install relevant solutions, confirm the workspace is onboarded to the Defender portal and select the required primary workspace through the supported procedure. XDR integration is automatic after eligible portal onboarding, not a REST PUT issued by this script. The defender_xdr flag records that portal review is required. xdr_tables identifies raw tables required for rule selection, not a streaming API. Do not deploy legacy standalone Defender alert connectors in parallel or recreate XDR-generated incidents with scheduled alert-to-incident rules.

## Prerequisites

Complete the foundation, review licenses (Entra P1/P2 for sign-in logs), tenant Security Administrator and diagnostic settings permissions, source resource diagnostic write rights, workspace rights, and Sentinel analytics rule write rights. Use the approved Azure CLI interactive account, commercial Azure and one subscription. Entra tenant diagnostics affect the tenant, not only this subscription. Review existing exports to every destination and costs before selecting it. Register relevant providers where needed and install the Azure CLI log-analytics query extension according to organizational policy. Confirm supported resource-specific categories; this tool does not discover availability or deploy source resources. An unsupported category will fail rather than fall back to legacy AzureDiagnostics.

## Configure privately

Copy native.example.json outside Git. Set entra true to export audit and interactive sign-in logs. Set defender_xdr true if required and complete the portal review; xdr_tables may be empty or contain DeviceProcessEvents and/or EmailEvents only after raw streaming is approved. Add full approved resource IDs for Azure Firewall, Key Vault and Storage Blob service, not storage account root IDs. Do not confuse Azure Firewall with Palo Alto CEF. Select desired rule keys from the catalog below. Leave enable_on_create false until tuning and approval. Keep the base analytics_create false if selecting activity-policy-delete, which overlaps the earlier module. The separate configuration file is intentional: it does not alter the existing customer config schema.

## Run in stages

From the native directory:

```bash
python -m unittest -v
python native.py /private/prepared-dev /private/native.json connect
# Review exact output, existing diagnostics, categories, cost and approval.
python native.py /private/prepared-dev /private/native.json connect --apply-digest "$CONNECT_SHA" --change-reference "$CHANGE_REFERENCE"
# Complete the Defender portal/XDR handoff and confirm actual source data.
python native.py /private/prepared-dev /private/native.json rules
python native.py /private/prepared-dev /private/native.json rules --apply-digest "$RULES_SHA" --change-reference "$CHANGE_REFERENCE"
```

Plan is read-only. Apply rebuilds the plan and compares its canonical SHA-256 and requires a change reference. This is not an approval-system authentication mechanism. Diagnostic settings are create-only by convention: a conflicting name or existing workspace destination blocks the plan; matching settings are skipped. Existing rule IDs or names block creation; no automatic overwrite or deletion. Lists with continuation links are rejected for manual review. These are non-atomic checks against PUT APIs; use an exclusive change window and reviewed credentials. A failure can leave partial changes; inspect actual state before planning again. The rules stage requires recent table data and a successful limited execution of each actual KQL query; it fails closed on any selected rule lacking evidence. Table-level counts do not prove every expected source is covered. Verify known events and source identities independently. Review the complete plan for duplicate detections under other names before applying.

Rules are created disabled by default. Enable_on_create is an explicit opt-in for a new rule only, after KQL backtesting, threshold review and owner approval. For existing disabled rules, enable them through the approved Sentinel rule update process; do not rerun the create-only script to change them. Validate analytics table support and licensing; the script does not test alert delivery or rule engine execution. Adjust query windows, entity mappings, incident grouping and severity to operational requirements.

## Starter detection catalog

| Key | Required table | Scenario |
|---|---|---|
| activity-policy-delete | AzureActivity | Successful diagnostic setting deletion |
| signin-failures | SigninLogs | Repeated failures per account/IP |
| entra-role-change | AuditLogs | Successful add-member-to-role operation |
| firewall-denies | AZFWNetworkRule | Repeated denies per source/destination |
| vault-denied | AZKVAuditLogs | Repeated forbidden access |
| blob-denied | StorageBlobLogs | Repeated forbidden blob access |
| endpoint-encoded | DeviceProcessEvents | Encoded PowerShell command observation |
| email-phish-delivered | EmailEvents | Delivered message with phishing verdict |

All queries are defined in native.py; the thresholds are examples, not proof of compromise. Do not enable a duplicate rule if equivalent coverage already exists. This catalog is independent of Content Hub template IDs and does not deploy every built-in analytics rule.

## References

- https://learn.microsoft.com/en-us/azure/sentinel/connect-azure-active-directory
- https://learn.microsoft.com/en-us/azure/templates/microsoft.aadiam/2017-04-01-preview/diagnosticsettings
- https://learn.microsoft.com/en-us/azure/azure-monitor/platform/diagnostic-settings
- https://learn.microsoft.com/en-us/defender-xdr/microsoft-365-defender-integration-with-azure-sentinel
- https://learn.microsoft.com/en-us/azure/sentinel/connect-microsoft-365-defender
- https://learn.microsoft.com/en-us/rest/api/securityinsights/alert-rules/create-or-update?view=rest-securityinsights-2025-09-01
