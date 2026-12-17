# Connector configuration

## Foundation

Use a Sentinel-enabled Log Analytics workspace onboarded to the Defender portal. Confirm tenant and subscription context, destination resource ID, approved data residency, workspace/table access, license entitlement and required resource provider registrations. Install relevant Content Hub solutions before connector configuration. Record the existing settings, owners, destinations and source scope.

## 01 Azure Activity

- Open the Azure Activity connector and review the Azure Policy-based onboarding path. For one subscription, use the subscription Activity Log export diagnostic setting as an alternative.
- Route approved categories (Administrative, Security, Policy and other required operational categories) to the selected workspace. Review policy compliance and remediation scope for existing subscriptions.
- Do not create another equivalent export if policy already manages the destination.
- Verify AzureActivity against a known authorized management operation and the expected SubscriptionId. Activity logs are collected in Azure independently of workspace export.

## 02 Microsoft Entra ID

- Install the Microsoft Entra ID solution, open the connector, and configure approved tenant diagnostic categories. Alternatively inspect the Entra admin center under Monitoring & health > Diagnostic settings.
- Select AuditLogs, SignInLogs and, where required and supported, NonInteractiveUserSignInLogs, ServicePrincipalSignInLogs and ManagedIdentitySignInLogs.
- Use Security Administrator or approved equivalent for the documented diagnostic configuration; verify destination rights. Entra ID P1/P2 is required for sign-in log ingestion into Sentinel. Check licensing for other categories separately.
- Verify the correct tenant and data category. Interactive, noninteractive, service principal and managed identity sign-ins are distinct tables. Do not count all records as unique authentication attempts.

## 03 Defender XDR

- Verify supported Defender licenses, workload onboarding, same-tenant association and the primary Sentinel workspace in Defender.
- Review unified incidents/alerts integration before enabling any legacy standalone incident-creation rules or duplicate connector paths.
- Select only the advanced hunting event tables required in Sentinel, for example DeviceEvents and EmailEvents if entitled and available. Native Defender hunting access does not by itself prove that raw events are streamed into the workspace.
- Confirm a known authorized Defender alert/incident and selected raw event in the intended destination. Use the incident experience as well as workspace queries where applicable. Review raw event ingestion charges separately from synchronized alerts/incidents.

## 04 Defender for Cloud

- Confirm the desired Defender workload protection plans are enabled in each approved subscription. Enabling a plan can incur charges; do not enable all plans merely for connector onboarding.
- In a Defender XDR-integrated primary workspace, check existing Defender for Cloud alert ingestion through XDR. Install the Defender for Cloud solution for its content. The tenant-based connector may not be displayed in this integrated portal experience.
- In a supported standalone connector scenario, open the connector page and select authorized subscriptions or the supported tenant-based option. Check current availability, preview status, role requirements and SecurityInsights provider registration. Do not rely on Lighthouse to synchronize alerts from another tenant.
- Review incident creation and bidirectional status synchronization independently; closing an incident can affect source alerts when configured. Require approval for changes to that behavior.
- Verify SecurityAlert and Defender incident context using a known supported sample alert or authorized test workflow. The legacy product label Azure Security Center is useful for matching some workspace records; inspect actual provider/product values rather than assuming every integrated alert uses the same label.
- Recommendations, secure score and regulatory compliance are distinct from threat alerts. Evaluate Defender for Cloud continuous export separately.

## 05 Azure Firewall

- Open each firewall resource > Diagnostic settings and review the available categories for its SKU/features.
- Choose resource-specific destination mode with the approved workspace. Enable required AZFWNetworkRule, AZFWApplicationRule and AZFWNatRule categories as supported. Add threat intelligence, DNS or IDPS categories only where applicable to the design.
- A NAT table is populated only when corresponding DNAT traffic occurs. IDPS requires applicable capabilities and activity. Legacy AzureDiagnostics uses different category names and schema.
- Generate a benign, approved network request through the intended firewall and verify action, rule, resource and timestamp. Check effective routing and rule processing.

## 06 Key Vault

- Open the vault's Diagnostic settings and enable AuditEvent to the approved workspace in resource-specific mode where supported.
- Verify AZKVAuditLogs. Existing legacy settings may send events to AzureDiagnostics instead; review the current destination mode before changing it.
- Perform a benign metadata operation on an authorized test vault, using an identity already granted the appropriate data-plane access. Compare operation and result with source evidence. Do not retrieve or expose secrets for verification.
- Management-plane role assignments and vault configuration changes should be investigated separately in AzureActivity.

## 07 Storage Account

- Identify the actual used services: Blob, File, Queue and Table. Configure diagnostic settings on each supported service subresource, for example blobServices/default, not only on the parent storage account.
- Select StorageRead, StorageWrite and StorageDelete according to approved monitoring scope. Route to the workspace. Check service availability and supported categories for the account kind.
- Verify StorageBlobLogs, StorageFileLogs, StorageQueueLogs or StorageTableLogs for the service configured. Use harmless test objects and authorized operations. A parent-level activity export does not provide object access logs.
- Review high-volume read telemetry, sensitive URI/object metadata, retention and table plan compatibility with detections. Do not disable essential audit evidence merely to reduce cost.

## Rollout

Extend by approved source batch. Record exact source resource ID, setting name, destination, categories, configuration owner and acceptance evidence. Reconcile existing policy-managed settings rather than replacing them manually. If rollback is required, remove only a newly created, independently owned setting after authorization; never delete unrelated diagnostic settings or historical tables.
