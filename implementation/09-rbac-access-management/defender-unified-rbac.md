# Microsoft Defender unified RBAC

## Permission model

Determine the deployed experience before changing roles. Sentinel onboarded to the Defender portal can use existing Azure RBAC in supported configurations. With unified RBAC activated for Sentinel, manage the supported Sentinel portal permissions in Defender unified RBAC rather than making conflicting Azure changes. ISOC transition has its own role migration steps: do not assume existing Azure role assignments automatically become Defender unified RBAC assignments.

Keep Azure management-plane permissions, ARM deployments, Logic Apps permissions, workspace access outside the Defender experience and data lake access under their respective documented controls. Azure roles such as Microsoft Sentinel Playbook Operator, Automation Contributor and Workbook Contributor are not direct unified RBAC role equivalents.

## Reference personas

| Persona | Proposed Defender permission intent |
|---|---|
| Investigator | Security data read and applicable scoped investigation visibility |
| Responder | Investigation read plus authorized alert/incident management actions |
| Detection engineer | Approved security settings and detection management permissions |
| RBAC administrator | Dedicated authorization-management permissions, separated from SOC response |
| Data lake analyst | Explicit approved data operations permissions and workspace scope where applicable |

These are design intents, not exact selectable permission strings. Use Microsoft's current permission mapping and the actual tenant's feature availability. Restrict data sources and groups; verify that scope controls behave as intended for each workload.

## Controlled activation / migration

1. Export current Azure and Defender role assignments, group membership and effective persona capabilities.
2. Confirm licenses, workspace onboarding, current ISOC/URBAC state, administrator permissions and supported workloads.
3. In Defender portal permissions settings, create or map custom roles using the current Microsoft mapping. Assign a pilot group with the smallest supported data-source scope.
4. Before activating a workload, obtain owner approval and review activation prerequisites, change impact and recovery guidance. Do not activate globally solely for this sample.
5. Test read, response, advanced hunting, incident, rule management, workbook, automation and data lake scenarios independently as applicable.
6. Record which operations remain governed by Azure RBAC. Review overlapping grants and remove stale privileges only through approved changes.
7. Monitor role synchronization and access failures. If activation changes effective access, follow Microsoft's supported recovery path rather than blindly restoring old Azure assignments.

References:
- https://learn.microsoft.com/en-us/defender-xdr/compare-rbac-roles
- https://learn.microsoft.com/en-us/defender-xdr/create-custom-rbac-roles
- https://learn.microsoft.com/en-us/defender-xdr/activate-defender-rbac
- https://learn.microsoft.com/en-us/azure/sentinel/transition-existing-sentinel-deployment
- https://learn.microsoft.com/en-us/azure/sentinel/roles
