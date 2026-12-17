# Azure Lighthouse deployment

## Prerequisites

Each monitored tenant must have an approved subscription, Sentinel-enabled workspace and a resource group with the intended delegated resources. Register Microsoft.ManagedServices as required. The managed-tenant onboarding operator needs subscription-scoped role assignment read/write/delete permissions, such as Owner. This is an onboarding requirement, not a role to delegate to the SOC.

## Deployment procedure

1. In the managing tenant, create separate Entra security groups for each customer and permission level. Record group object IDs and managing tenant ID.
2. Review every resource in the target resource group. Use dedicated security resource groups; Lighthouse delegates at subscription or resource-group scope, not just a single workspace.
3. Obtain customer approval of scope and role definition IDs. Start with Sentinel Reader; add other supported built-in roles only for approved responsibilities.
4. Use Microsoft's official resource-group onboarding ARM template from the [Lighthouse samples](https://learn.microsoft.com/en-us/azure/lighthouse/samples/). The included lighthouse.parameters.example.json illustrates the authorization structure; merge it into the matching official resource-group parameter file, supplying the required target resource-group parameter(s) from that template. It is not a standalone deployment or a complete parameter set. Replace all fictional GUIDs.
5. Sign into the managed tenant, select the approved subscription and deploy the official template at its documented deployment scope. Review deployment validation and obtain change approval before execution. Repeat for each approved resource group independently.
6. Verify registration definitions and assignments in the managed tenant. In the managing tenant, inspect My customers and subscription filters, then test access to the delegated workspace.
7. Use a separate group and explicit approval for Tenant A's restricted resource group. Do not reuse the general SOC reader authorization.
8. Record delegation owner, scope, assigned groups, review date and revocation contact.

## Verification

Read-only CLI examples (run with an authorized account in the intended subscription):

```bash
az account show --query "{tenant:tenantId, subscription:id}" -o json
az managedservices definition list -o table
az managedservices assignment list -o table
```

Check registration assignment scope in Azure and verify positive and negative permissions. A successful registration alone does not prove data access. Test Log Analytics queries and incident read access in the actual delegated context.

## Access removal

The managed tenant retains control of delegation. An authorized managed-tenant administrator removes the intended registration assignment through Azure Lighthouse service provider management after verifying scope. Remove related B2B/Defender permissions separately, review group membership and test loss of access. Removing Lighthouse does not delete the workspace or historical logs.

Lighthouse supports eligible built-in Azure roles but not Owner or built-in roles containing DataActions. Confirm the role definition and restrictions before changing authorizations. Do not use broad Contributor or User Access Administrator merely to simplify onboarding.

References:
- https://learn.microsoft.com/en-us/azure/lighthouse/how-to/onboard-customer
- https://learn.microsoft.com/en-us/azure/lighthouse/concepts/tenants-users-roles
- https://learn.microsoft.com/en-us/azure/lighthouse/how-to/manage-sentinel-workspaces
