# Managed identities and automation permissions

## Separate service identities

1. Ingestion Function: enable system-assigned identity (or approved user-assigned identity); grant Monitoring Metrics Publisher only on the required DCR. A separate container-scoped storage role supports checkpoints if needed. Key Vault access is scoped to approved credentials, and Function host storage requirements are separately configured.
2. Sentinel automation service: authorize the Microsoft Sentinel service to execute playbooks on the dedicated playbook resource group using the documented Manage playbook permissions workflow. This grants Microsoft Sentinel Automation Contributor to the service account, not to the Logic App identity.
3. Logic App: enable its own managed identity and configure the supported Sentinel connector connection to use it. Assign read access for enrichment or the documented responder permission if the workflow updates incidents. Grant only required downstream API permissions.
4. Downstream response: Microsoft Graph application permissions, Defender API app roles, Azure resource RBAC and connector authorizations are distinct. Review each operation, target and tenant; managed identity is authentication, not automatic authorization.

For ingestion, the included ARM assignment template targets a single existing DCR. Monitoring Metrics Publisher includes telemetry-write and other built-in actions; inspect the current definition and consider a separately reviewed custom telemetry-write data action for more restrictive production use. The template uses the identity's service principal object ID, not its application/client ID.

Do not give runtime identities Owner, User Access Administrator or broad Contributor merely to fix a failed call. Keep read-only enrichment separate from containment or account modification. Use approval and allowlists for high-impact response, as in the SOAR repository.

## Lifecycle

System-assigned identities are tied to their resource; recreation can change the principal ID. User-assigned identities have independent lifecycle and can be shared, increasing blast radius. Review assignment drift, orphaned principals, access scope, role changes and credentialless authentication. On decommission, remove only the confirmed assignments and revoke downstream application permissions separately.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/automation/authenticate-playbooks-to-sentinel
- https://learn.microsoft.com/en-us/azure/sentinel/automation/run-playbooks
- https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview
