# Delegated RBAC and access matrix

| Persona | Azure role | Scope / control |
|---|---|---|
| SOC reader | Microsoft Sentinel Reader | Approved security RG; separate group per monitored tenant |
| Incident responder | Microsoft Sentinel Responder | Approved security RG; separate group from readers |
| Detection engineer | Microsoft Sentinel Contributor | Approved security RG; reviewed engineering group |
| Playbook operator | Microsoft Sentinel Playbook Operator | Approved playbook RG; only if needed |
| Logic App engineer | Logic App Contributor | Approved playbook RG; separate connector permissions |
| Automation service | Microsoft Sentinel Automation Contributor | Playbook RG in owning tenant; service-specific grant |
| Tenant onboarding admin | Role-assignment permissions, e.g. Owner | Managed subscription; temporary onboarding responsibility |
| Defender analyst | Appropriate Defender unified RBAC permissions | Managed tenant and authorized security data scope |

Azure Lighthouse delegation and Defender/Entra access are separate. Do not delegate Owner. For automation service identities, configure the documented tenant-local grant rather than assuming analyst delegation authorizes playbook execution. Custom role, data-plane and data lake access require separate review. Confirm built-in role eligibility for Lighthouse and workspace access-control mode.

## Role IDs used for review

| Built-in role | Definition ID |
|---|---|
| Microsoft Sentinel Reader | 8d289c81-5878-46d4-8554-54e1e3d8b5cb |
| Microsoft Sentinel Responder | 3e150937-b8fe-4cfb-8069-0eaf05ecd056 |
| Microsoft Sentinel Contributor | ab8e14d6-4a74-4a29-9ba8-549422addade |
| Microsoft Sentinel Playbook Operator | 51d6186e-6489-4900-b93f-92e23144cca5 |
| Microsoft Sentinel Automation Contributor | f4c81013-99ee-4d62-a7ee-b3f1f648599a |

The sample authorization grants only Sentinel Reader. Use dedicated groups, least privilege, time-bound privilege where supported, periodic access review and documented customer approvals. Verify effective permissions rather than relying on role names; overlapping assignments are additive.

Reference: https://learn.microsoft.com/en-us/azure/role-based-access-control/built-in-roles
