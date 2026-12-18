# Deployment

## Prerequisites

Approved dedicated security resource group, workspace and DCR, Azure CLI, jq, verified Entra group and managed identity object IDs, change approval, and an administrator with the required role-definition/role-assignment write permissions. Defining roles requires permissions at all assignable scopes. Role creation and assignment are separate from deploying a Sentinel workspace. No template provisions PIM or Defender unified RBAC.

## Custom role definitions

The subscription-level ARM template defines two roles with assignableScopes restricted to the named existing resource group. It makes no assignments. The Telemetry Reader uses Microsoft's legacy table-specific actions; it is not a full Sentinel portal role. The DCR Inspector reads DCR/DCE/association configuration only. Assignable scope controls where a role may be assigned, not which resources a principal can access without assignment.

Use a unique tenant-wide role name prefix. The role IDs are deterministic per resource group and role type. Review existing definitions before deployment: a repeated deployment can modify existing definitions and affect assigned principals.

```bash
az account show --query '{tenant:tenantId,subscription:id}' -o json
az role definition list --custom-role-only true -o table
az deployment sub validate --location "$DEPLOYMENT_REGION" --template-file templates/custom-roles.json \
  --parameters securityResourceGroup="$SECURITY_RG" roleNamePrefix="$ROLE_PREFIX"
az deployment sub what-if --location "$DEPLOYMENT_REGION" --template-file templates/custom-roles.json \
  --parameters securityResourceGroup="$SECURITY_RG" roleNamePrefix="$ROLE_PREFIX"
# After reviewing role IDs, names, existing assignments and change approval:
az deployment sub create --location "$DEPLOYMENT_REGION" --template-file templates/custom-roles.json \
  --parameters securityResourceGroup="$SECURITY_RG" roleNamePrefix="$ROLE_PREFIX"
```

For a standing read-only pilot grant, use scripts/assign-telemetry-reader.sh, which defaults to inspection and only permits the specific custom role on a workspace inside its approved assignable RG. Use a separately approved PIM workflow for eligible roles. For DCR Inspector, assign the reviewed definition to a specific DCR or dedicated RG when required. Association reads may require access at the associated machine scope.

For table restrictions review current granular RBAC/table IAM support. Microsoft's legacy table actions are used here as an explicit example; new deployments may prefer granular table/row permissions where supported. Avoid broader roles, wildcard read, inherited assignments and resource-context paths that bypass intended restrictions. NotActions is not a deny assignment. Test the actual user and query context; portal UX may require separate read permissions.

## DCR managed identity grant

The group deployment template assumes an existing DCR in that resource group. Supply the actual object ID of an approved managed identity and verify the identity resource separately. The template defaults enableAssignment=false; it does not grant access unless explicitly enabled.

```bash
az deployment group validate -g "$DCR_RG" --template-file templates/dcr-identity-assignment.json \
  --parameters dcrName="$DCR_NAME" managedIdentityObjectId="$MI_OBJECT_ID" enableAssignment=true
az deployment group what-if -g "$DCR_RG" --template-file templates/dcr-identity-assignment.json \
  --parameters dcrName="$DCR_NAME" managedIdentityObjectId="$MI_OBJECT_ID" enableAssignment=true
# After explicit approval and confirming no duplicate existing grant:
az deployment group create -g "$DCR_RG" --template-file templates/dcr-identity-assignment.json \
  --parameters dcrName="$DCR_NAME" managedIdentityObjectId="$MI_OBJECT_ID" enableAssignment=true
```

Deploy in incremental mode. Changing enableAssignment to false does not revoke an existing assignment. Remove a confirmed owned assignment by its exact assignment ID using an approved access removal change; never broadly delete a principal's assignments.

## Verification

Run scripts/inspect-access.sh at the intended scope, review Azure IAM Check access, PIM schedules, Entra group membership and Defender role settings. Test approved operations and expected denied operations on a nonproduction pilot. Do not run destructive writes to demonstrate a denial; prefer effective-permissions inspection and controlled harmless operations. Record actual evidence and allow for RBAC propagation.

References:
- https://learn.microsoft.com/en-us/azure/role-based-access-control/custom-roles-template
- https://learn.microsoft.com/en-us/azure/role-based-access-control/role-assignments-template
- https://learn.microsoft.com/en-us/azure/azure-monitor/logs/manage-table-access
