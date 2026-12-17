# 02 — Multi-Tenant and Multi-Workspace Architecture

[← Portfolio](../../README.md) · [Lighthouse deployment](lighthouse-deployment.md) · [Defender configuration](defender-multitenant.md) · [RBAC matrix](rbac-matrix.md) · [KQL](cross-workspace.kql) · [Validation](validation.md)

## Objective

Design centralized security operations across independent Microsoft Entra tenants while retaining local data ownership, residency, subscription billing and response authorization. Distinguish cross-tenant resource access from the unified incident experience.

**Reference scenario:** three monitored tenants, four Sentinel workspaces and a separate managing SOC tenant. Tenant A has primary and restricted secondary workspaces; Tenants B and C each have one primary workspace. All names and identifiers are illustrative.

## Logical architecture

```mermaid
flowchart TB
 subgraph SOC[Managing SOC tenant]
  GR[Entra security groups]
  LH[Azure Lighthouse delegated access]
  MTO[Defender multitenant management]
  Q[Approved cross-workspace KQL]
  GR --> LH
  GR --> MTO
  LH --> Q
 end
 subgraph A[Tenant A]
  A1[Primary Sentinel workspace]
  A2[Restricted secondary Sentinel workspace]
  AX[Defender XDR]
  AX --> A1
 end
 subgraph B[Tenant B]
  B1[Primary Sentinel workspace]
  BX[Defender XDR]
  BX --> B1
 end
 subgraph C[Tenant C]
  C1[Primary Sentinel workspace]
  CX[Defender XDR]
  CX --> C1
 end
 LH -. Delegated Azure RBAC .-> A1
 LH -. Separate restricted authorization .-> A2
 LH -. Delegated Azure RBAC .-> B1
 LH -. Delegated Azure RBAC .-> C1
 MTO -. B2B and tenant permissions .-> AX
 MTO -. B2B and tenant permissions .-> BX
 MTO -. B2B and tenant permissions .-> CX
 Q -. Authorized query .-> A1
 Q -. Explicit restricted access .-> A2
 Q -. Authorized query .-> B1
 Q -. Authorized query .-> C1
```

The arrows from the SOC represent access and query paths, not replication of raw telemetry. Tenant-local incident and data ownership remain intact. Each workspace has a defined security resource group; the restricted workspace is not delegated to the general SOC group by default.

## Workspace and tenant strategy

| Scope | Design decision |
|---|---|
| Tenant A | Primary for unified XDR integration; secondary for justified segregation |
| Tenant B | Single primary workspace |
| Tenant C | Single primary workspace |
| Managing SOC | Central operations and version-controlled content; no default customer-data copy |

Select workspace boundaries based on legal constraints, administrative segregation, billing ownership and retention requirements. Keep data local unless an approved design explicitly authorizes transfer. Cross-workspace access does not eliminate disclosure or processing obligations.

## Management layers

| Layer | Mechanism |
|---|---|
| Azure resource administration | Azure Lighthouse, delegated subscription or resource-group RBAC |
| Defender multitenant incident queue | Microsoft Defender multitenant management, supported tenant authentication and per-tenant roles |
| Sentinel cross-tenant queries | Azure Lighthouse plus authorized workspace access |
| Detection deployment | Version-controlled content deployed to each approved workspace |
| Response | Tenant-specific automation identities, approval and audit |

The reference uses Entra B2B for the Sentinel multitenant portal path. GDAP alone is not a substitute for Sentinel data permissions. Defender XDR access is governed independently.

## Cross-workspace detection strategy

Prefer local rules for local incidents. Use cross-workspace scheduled analytics only when the detection depends on cross-scope evidence and the customer agreements permit correlation. Cross-workspace rules require Sentinel on referenced workspaces; alerts and incidents are created in the rule's home workspace. Microsoft documents a ceiling of 20 workspaces per scheduled rule, with five or fewer recommended for performance; general Log Analytics cross-resource queries have a separate limit of 100 resources.

Use a designated authorized home workspace, explicit workspace resource IDs and source labels. Monitor rule health and cross-tenant access changes. Do not assume a rule survives removal of its creator's remote access.

## Implementation order

1. Confirm ownership, residency, tenant trust, workspace inventory and sharing policy.
2. Deploy Sentinel locally and onboard primary/secondary workspaces.
3. Configure approved Lighthouse delegations and independently configure Defender multitenant access.
4. Test read-only and denied access before responder permissions.
5. Validate cross-workspace query completeness, correlation scope and cost.
6. Deploy local detections and approved central correlation rules.
7. Configure tenant-specific response, monitoring and access-review procedures.

## References

- [Cross-workspace and tenant architecture](https://learn.microsoft.com/en-us/azure/sentinel/extend-sentinel-across-workspaces-tenants)
- [Multiple workspaces in Defender](https://learn.microsoft.com/en-us/azure/sentinel/workspaces-defender-portal)
- [Defender multitenant requirements](https://learn.microsoft.com/en-gb/unified-secops/mto-requirements)
- [Azure Lighthouse onboarding](https://learn.microsoft.com/en-us/azure/lighthouse/how-to/onboard-customer)
- [Cross-resource query limits](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/api/cross-workspace-queries)
