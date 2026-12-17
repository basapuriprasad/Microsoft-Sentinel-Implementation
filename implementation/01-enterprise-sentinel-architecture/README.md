# 01 — Enterprise Sentinel Architecture

[← Portfolio](../../README.md) · [Design decisions](design-decisions.md) · [Source inventory](source-inventory.csv) · [Deployment checklist](deployment-checklist.md) · [Capacity model](capacity-model.md) · [Health queries](health-checks.kql)

## Objective

Design a centralized security monitoring platform for a hybrid enterprise with Azure subscriptions, AWS accounts, on-premises Windows and Linux systems, Palo Alto firewalls, Microsoft Entra ID and Defender XDR.

The architecture separates collection, storage, detection, investigation and response. It establishes the workspace boundary, data ownership, ingestion paths and operational controls before connector rollout.

**Reference scenario:** one Microsoft Entra tenant, 15 Azure subscriptions, two AWS accounts, 500 hybrid servers and four Palo Alto firewalls. These are example design inputs, not an inventory of a deployed customer environment.

## Logical architecture

```mermaid
flowchart LR
 subgraph Sources
  AZ[Azure subscriptions]
  EN[Entra ID]
  DX[Defender XDR]
  AWS[AWS CloudTrail]
  W[Windows servers]
  L[Linux servers]
  PA[Palo Alto firewalls]
  APP[Custom applications]
 end
 subgraph Collection
  DIAG[Diagnostic settings and native connectors]
  S3[S3 and SQS]
  ARC[Azure Arc for non-Azure servers]
  AMA[Azure Monitor Agent]
  FWD[Linux CEF forwarders with AMA]
  API[Logs Ingestion API]
  DCR[Data collection rules]
 end
 AZ --> DIAG
 EN --> DIAG
 AWS --> S3
 W --> ARC
 L --> ARC
 ARC --> AMA
 PA --> FWD
 APP --> API
 AMA --> DCR
 FWD --> DCR
 API --> DCR
 subgraph SIEM
  LAW[Sentinel-enabled Log Analytics workspace]
  RULE[Analytics and hunting]
  INC[Incidents and investigation]
  WB[Workbooks and health monitoring]
 end
 DIAG --> LAW
 S3 --> LAW
 DCR --> LAW
 DX -->|Supported XDR integration and selected data| LAW
 LAW --> RULE
 LAW --> WB
 RULE --> INC
 INC --> PORTAL[Microsoft Defender portal]
 DX --> PORTAL
 INC --> SOAR[Logic Apps playbooks]
 SOAR --> ITSM[ITSM and notifications]
```

Azure Arc applies to non-Azure machines; native Azure VMs use AMA directly. The DCR controls supported collection and transformation paths; not every native connector uses a DCR. Native Defender XDR incidents are integrated through the supported Defender experience rather than recreated from every alert.

## Workspace design

Start with one Sentinel-enabled security workspace in an approved region. Centralize telemetry when residency, isolation, ownership and capacity permit. Split workspaces only where a documented requirement justifies the operational overhead. Onboard the selected workspace to the Microsoft Defender portal. Treat data lake or alternative tier adoption as a separate design decision based on entitlement, table support, query needs and retention.

## Collection matrix

| Source | Collection path | Primary destination |
|---|---|---|
| Azure subscription activity | Azure Activity connector / policy-managed export | AzureActivity |
| Microsoft Entra ID | Entra diagnostic settings / supported connector | SigninLogs, AuditLogs |
| Windows servers | AMA + Windows Security Events DCR | SecurityEvent |
| Linux servers | AMA + Syslog DCR | Syslog |
| Palo Alto firewalls | CEF over Syslog to Linux forwarders + AMA | CommonSecurityLog |
| AWS CloudTrail | S3 object delivery, SQS notifications, Sentinel connector | AWSCloudTrail |
| Defender XDR | Supported incident integration and selected hunting tables | Defender portal; configured workspace tables |
| Custom applications | Logs Ingestion API + DCR + custom table | ExampleApp_CL |

The [source inventory](source-inventory.csv) records ownership, dependency and acceptance requirements. Install the necessary Content Hub solutions and confirm exact connector/table availability before configuring each source.

## Implementation sequence

1. Confirm requirements, data residency, license entitlement, scope and expected event volumes.
2. Create the resource group and workspace; enable Sentinel and onboard to the Defender portal.
3. Establish platform RBAC, diagnostic logging, budget monitoring and configuration ownership.
4. Onboard a representative pilot for each source category.
5. Measure freshness, completeness, parsing and volume before expanding collection.
6. Deploy approved analytics, hunting, workbooks and incident response playbooks.
7. Validate incident generation, escalation, containment approval and recovery.
8. Complete handover, operational runbooks and ownership acceptance.

## Security and operations

- Use dedicated security resource ownership, Entra groups, least privilege and PIM where available.
- Restrict forwarder traffic to authorized source addresses. Use protected network paths and supported encrypted forwarding where required.
- Avoid duplicate collection from overlapping DCRs, parallel native connectors or legacy agents.
- Separate log ingestion health monitoring from threat detection. Monitor data delays, collection failures, connector permissions and source changes.
- Use approved retention per table and workload, not a universal retention setting.
- Keep response identities separate from read-only investigation identities.

## References

- [Workspace architecture](https://learn.microsoft.com/en-us/azure/sentinel/best-practices-workspace-architecture)
- [Connect data sources](https://learn.microsoft.com/en-us/azure/sentinel/connect-data-sources)
- [CEF and Syslog via AMA](https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-overview)
- [AWS connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-aws)
- [Defender portal onboarding](https://learn.microsoft.com/en-us/azure/sentinel/microsoft-sentinel-onboard)
- [Roles and permissions](https://learn.microsoft.com/en-us/azure/sentinel/roles)
