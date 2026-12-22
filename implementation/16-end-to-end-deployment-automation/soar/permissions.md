# Identity, connection and access prerequisites

Keep deployment, Sentinel execution and workflow runtime identities separate. Use time-bound approved access, not standing Owner.

| Identity | Required access to review |
|---|---|
| Deployment operator | Logic App Contributor or equivalent deployment permissions on dedicated playbook RG; required ARM deployment writes; Sentinel Contributor or equivalent on target workspace scope for automation rules |
| Azure Security Insights enterprise application | Microsoft Sentinel Automation Contributor on dedicated playbook resource group |
| Native incident parent system-assigned identity | Sentinel Reader for read operations; Sentinel Responder or applicable scoped role for incident updates according to actual actions |
| Enrichment worker system-assigned identity | Log Analytics Reader at target workspace; approved Microsoft Graph application permissions for the exact user read and hunting operations |
| Teams and Outlook connection identities | Authorized internal destination/channel/mailbox, permitted connector operations only |

Microsoft Sentinel's execution role grants access to playbooks in the entire assigned RG. Isolate the playbooks and independently verify the Azure Security Insights enterprise application object ID in the customer's tenant. Do not substitute an application/client ID or grant the role to the worker instead. An authorized role-assignment administrator can review the following explicit commands in the approved shell:

```bash
# Values obtained privately from the approved tenant and resource scopes.
az role assignment list --scope "$PLAYBOOK_RG_ID" --include-inherited --all
az role assignment create --assignee-object-id "$SENTINEL_SERVICE_PRINCIPAL_OBJECT_ID" --assignee-principal-type ServicePrincipal --role f4c81013-99ee-4d62-a7ee-b3f1f648599a --scope "$PLAYBOOK_RG_ID"
az role assignment create --assignee-object-id "$ENRICHMENT_PRINCIPAL_OBJECT_ID" --assignee-principal-type ServicePrincipal --role "Log Analytics Reader" --scope "$WORKSPACE_RESOURCE_ID"
```

These are separate reviewed RBAC procedures, not actions issued by soar.py. Verify identity, role scope, inherited rights and approval before each grant. Apply only if necessary. For parent incident modifications, grant only the role needed for the actual actions at the approved workspace scope. Verify access via a real pilot execution. Do not automatically grant Graph application roles, which can have tenant-wide reach; obtain authorization from the Entra/API owner. The enrichment worker documentation describes the required read operations and permissions. Graph consent is not interchangeable with Azure RBAC.

Create and authorize Teams and Office 365 Outlook API connections in the dedicated RG and approved region before the notification worker stage. Verify the service identity, connector status and actual destination authorization. The runner checks resource type and region but cannot prove OAuth consent or mailbox/channel access. Use managed identity for the supported Sentinel parent connector, as well as the enrichment worker API calls. Protect connection objects and run history. Do not publish callback URLs, API tokens, passwords, connection credentials or incident payloads. Require authenticated parent-to-worker invocation and authorized target binding before enabling either worker. No shared callback URL in source code.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/automation/run-playbooks
- https://learn.microsoft.com/en-us/azure/sentinel/automation/authenticate-playbooks-to-sentinel
- https://learn.microsoft.com/en-us/azure/logic-apps/authenticate-with-managed-identity
- https://github.com/basapuriprasad/Microsoft-Sentinel-SOAR-Automation/tree/653dd61ac487e6a2a8919418d493e10f0340a528/playbooks/07-automated-incident-enrichment
