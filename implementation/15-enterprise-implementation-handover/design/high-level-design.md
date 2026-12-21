# High-level design (HLD)

Version: 0.1 proposed. Owner and approval: to be assigned.

## Context and design decisions

Use a centralized Sentinel-enabled Log Analytics workspace in an approved region for the single-tenant baseline. Separate workspaces only for documented residency, ownership, isolation or operational needs. Defender portal is the target security operations experience; confirm actual onboarding, ISOC/unified RBAC state and applicable permissions.

```mermaid
flowchart LR
 AZ[15 Azure subscriptions] --> N[Native exports/connectors]
 EN[Entra and Defender] --> N
 W[500 hybrid servers] --> A[AMA / Arc if non-Azure]
 PA[4 Palo Alto devices] --> F[Dedicated Linux CEF forwarders]
 F --> A
 AWS[2 AWS accounts] --> Q[S3 and dedicated SQS queues]
 APP[Approved application API] --> API[Function and Logs Ingestion API]
 A --> D[DCR collection]
 API --> D
 N --> LAW[Sentinel-enabled workspace]
 Q --> LAW
 D --> LAW
 LAW --> S[Analytics and investigation]
 S --> P[Defender portal]
 S --> SOAR[Approved Logic Apps and ITSM]
 LAW --> H[Health workbooks and cost monitoring]
```

Native connectors are not automatically DCR-based. AWS connector assumes an approved scoped IAM role. Azure VMs use AMA directly; non-Azure machines use Arc where required. CEF forwarders use restricted source routes; approved failover must be tested rather than assumed.

## Nonfunctional requirements

- Security: least-privilege group-based access, PIM for human elevation, separate service identities, approved source credentials and TLS.
- Availability: source-specific health, forwarder capacity/failure design, independent service monitoring and tested escalation.
- Data quality: stable source/event identifiers, timestamps, expected fields, measured freshness and duplicate checks.
- Governance: approved data residency, table retention, evidence access and change control.
- Cost: initial illustrative Project 01 assumption of 70 GB/day (2,100 GB per 30 days), with 25% planning margin to 87.5 GB/day; not a measured usage or billing forecast. Measure actual source volume and rates before approval.
- Recovery: preserve native audit logging, source buffers and checkpoint history; document replay limits and residual blind spots.

Reference designs: [01 architecture](../../01-enterprise-sentinel-architecture/README.md), [02 alternate architecture](../../02-multi-tenant-multi-workspace/README.md), [10 cost](../../10-retention-cost-optimization/README.md). The HLD is a proposed design, not an as-built record.
