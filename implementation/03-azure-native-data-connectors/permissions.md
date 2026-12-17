# Access and prerequisites

| Operation | Required access pattern |
|---|---|
| Install Sentinel solutions and configure connector content | Appropriate Sentinel Contributor / solution deployment rights in the target security resource group |
| Read diagnostic settings | Source-scope Microsoft.Insights/diagnosticSettings/read and category read rights |
| Create diagnostic settings | Source-scope Microsoft.Insights/diagnosticSettings/write plus required destination permissions |
| Azure Activity export | Subscription-scope diagnostic setting permissions; separate Azure Policy assignment/remediation roles if using policy |
| Entra diagnostic configuration | Security Administrator or documented equivalent, Entra diagnostic setting access and destination rights |
| Defender portal onboarding / XDR configuration | Documented Entra security role, Sentinel workspace permissions and eligible Defender licenses |
| Defender for Cloud standalone connector | Workspace read/write, subscription Contributor or Owner for connector setup per Microsoft; Security Admin for plan enablement; review bidirectional sync permissions separately |
| Workspace query | Approved Log Analytics query access and Sentinel/Defender RBAC appropriate to the portal and tables |
| Storage / Key Vault test activity | Separate scoped data-plane permission for the benign test operation |

Monitoring Contributor can be a starting point for source diagnostic configuration, but confirm effective actions and destination rights at the actual scope. Prefer narrowly scoped assignments. Cross-subscription and cross-tenant configurations require independent authorization and supported service paths. Do not grant Owner or data-plane secret access simply to configure logs.

Record principal, scope, role, approval, expiry and owner. Verify negative access tests and remove temporary deployment privileges after handover.

References:
- https://learn.microsoft.com/en-us/azure/azure-monitor/platform/diagnostic-settings
- https://learn.microsoft.com/en-us/azure/sentinel/connect-azure-active-directory
- https://learn.microsoft.com/en-us/azure/sentinel/connect-defender-for-cloud
- https://learn.microsoft.com/en-us/azure/sentinel/microsoft-sentinel-onboard
