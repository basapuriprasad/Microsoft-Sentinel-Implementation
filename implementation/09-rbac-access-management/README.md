# 09 — Microsoft Sentinel RBAC and Access Management

[← Portfolio](../../README.md) · [Access matrix](access-matrix.csv) · [PIM](pim-governance.md) · [Defender unified RBAC](defender-unified-rbac.md) · [Deployment](deployment.md) · [Managed identities](managed-identities.md) · [Audit queries](verification.kql) · [Validation](validation.md)

## Objective

Design least-privilege access for a Sentinel-enabled security platform. Separate human investigation and response, privileged platform administration, machine identities and independent access governance.

**Reference environment:** one approved security resource group containing a Sentinel workspace and solution, a separate playbook resource group, and a dedicated ingestion DCR. Entra groups, identities and resource names are illustrative.

## Architecture

```mermaid
flowchart LR
 U[Security personnel] --> G[Entra security groups]
 G --> R[Standing reader / analyst access]
 G --> P[PIM eligible membership or Azure resource role]
 P --> A[MFA / justification / approval]
 A --> J[Time-limited elevated access]
 R --> Z[Azure RBAC: SIEM and resource plane]
 J --> Z
 G --> D[Defender unified RBAC: activated workloads]
 Z --> W[Sentinel workspace and solution]
 D --> F[Defender portal security operations]
 W --> F
 I[Ingestion managed identity] -->|DCR-scoped publish| C[Data collection rule]
 C --> W
 S[Sentinel automation service] -->|Automation Contributor| L[Playbook resource group]
 M[Logic App managed identity] -->|Scoped action permissions| W
 M --> X[Approved downstream API]
 Z --> Q[Audit and access reviews]
 P --> Q
 D --> Q
```

## Design principles

- Use Entra security groups for human permissions, with distinct analyst, responder, engineer and governance groups.
- Grant Azure RBAC on the smallest suitable scope. Microsoft recommends the Sentinel resource group for standard Sentinel roles; when using workspace-level scope, account for the associated SecurityInsights solution.
- Evaluate Defender unified RBAC activation and the actual Sentinel experience before choosing the portal permission model. Do not assume Azure and Defender permission changes are interchangeable.
- Use PIM for time-bound privilege rather than permanent platform-wide Contributor or Owner.
- Separate the Sentinel automation execution grant from each Logic App's own identity and downstream permissions.
- Custom roles are additive grants, not deny policies. Check inherited assignments, group membership, resource-context access and all applicable portal permissions.
- Audit access changes and test actual positive and negative authorization results.

## Included implementation

| Artifact | Purpose |
|---|---|
| Custom role definitions ARM | Two restricted read-only roles: Telemetry Reader and DCR Inspector |
| DCR identity assignment ARM | Optional grant of Monitoring Metrics Publisher to one workload identity on one DCR; disabled by default |
| CLI scripts | Read-only role inventory and guarded custom-role assignment |
| Access matrix | Roles, scopes, eligible/active model and boundaries |
| PIM guide | Activation, approval, expiry, access reviews and emergency access |
| Defender guide | Permission model, activation impact and migration checks |
| Managed identity guide | Ingestion, enrichment and automation execution separation |
| KQL | Audit and privilege-change investigation |

The templates do not activate PIM or unified RBAC, provision Entra groups or grant broad subscription access. The custom roles are available only in the approved resource group; assign them to the relevant resource where feasible. Use a dedicated pilot identity before extending access.

## References

- [Sentinel roles and permissions](https://learn.microsoft.com/en-us/azure/sentinel/roles)
- [Log Analytics table-level access](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/manage-table-access)
- [Azure custom roles](https://learn.microsoft.com/en-us/azure/role-based-access-control/custom-roles)
- [Defender RBAC role mapping](https://learn.microsoft.com/en-us/defender-xdr/compare-rbac-roles)
- [PIM for Azure resources](https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-resource-roles-assign-roles)
