# RBAC, PIM and Defender portal access

## Symptoms

User cannot see Sentinel, query a table, manage an incident, access a workbook or invoke a playbook; workload identity receives authorization errors.

## Diagnostic sequence

1. Record user or workload identity alias, exact denied operation, target ARM resource/workspace, tenant, portal experience, error code and correlation ID. Verify subscription and directory context. A guest identity has separate object IDs across tenants.
2. Inspect effective Azure access including inherited assignments, group membership, role conditions and deny assignments. Use Azure IAM Check access and the Project 09 inventory script. Review resource-context vs workspace-context query permissions, table restrictions and data lake roles separately.
3. Review PIM eligibility, current activation scope, approval, expiry and session refresh. Eligibility is not active permission.
4. Check Defender unified RBAC activation and supported workload mapping. Azure ARM management permissions and Defender portal security operations access are separate where applicable. Confirm actual onboarding and ISOC state.
5. For automation, distinguish Sentinel service permission to invoke playbooks, operator access, Logic App managed identity and downstream API application roles/connector consent.
6. For ingestion, inspect managed identity principal object ID, token audience and exact DCR assignment. An application/client ID is not interchangeable with a principal object ID.
7. Compare a controlled permitted action and denied action with approved expected access. Review AzureActivity and Entra AuditLogs for recent permission changes; logs do not establish effective rights by themselves.

## Correction

Use the approved smallest role and scope, eligible PIM activation or correct group assignment. Do not grant Owner or broad Contributor to diagnose access. Never remove deny assignments or weaken Conditional Access as a workaround. Review propagation and use a fresh session if appropriate. Record approval, actual positive/negative test results and rollback plan.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/roles
- https://learn.microsoft.com/en-us/defender-xdr/compare-rbac-roles
