# Architecture decisions

## ADR-01 — Workspace boundary

**Decision:** Start with one security workspace per reference tenant, in the approved region.

**Rationale:** Centralized querying, consistent detection deployment and fewer duplicated management operations. Evaluate separate workspaces for legal residency, tenant isolation, independent billing or administrative boundaries. Do not assume a workspace split automatically lowers ingestion cost.

**Review trigger:** New residency obligation, distinct tenant, significant data isolation requirement or demonstrable cost/scale constraint.

## ADR-02 — Collection methods

Use supported native connectors for Azure/Entra/XDR, AMA with DCRs for server and CEF/Syslog collection, the AWS S3/SQS connector for CloudTrail, and Logs Ingestion API for custom applications. A forwarder serves devices that cannot run AMA themselves. Azure Arc enables management and AMA deployment for supported non-Azure servers. Avoid routing every connector through a generic collector.

For Palo Alto, deploy two suitably sized Linux forwarders for resilience, with a source-side failover design validated against PAN-OS and the chosen transport. Dual sending can duplicate logs. Document forwarder failure behavior, queue capacity, clock synchronization, firewall routing and source IP preservation. Do not claim zero data loss without a measured recovery test.

## ADR-03 — Permissions

| Persona | Access pattern |
|---|---|
| Security platform engineer | Microsoft Sentinel Contributor scoped to the Sentinel resources; separately scoped Azure deployment permissions for workspace, DCR and agent changes |
| SOC analyst | Microsoft Sentinel Reader or Responder according to incident duties |
| Automation engineer | Logic App Contributor on designated playbook resources, plus approved connector-specific permissions |
| Sentinel automation service | Microsoft Sentinel Automation Contributor at playbook resource group for automation-rule execution |
| Source owner | Source-specific diagnostic, agent or AWS configuration access only |
| Auditor | Read-only scoped access to approved evidence |

These Azure roles do not replace Defender unified RBAC or data lake permissions. Validate portal-specific access, workspace access-control mode and table authorization. Use PIM for supported privileged Azure/Entra assignments and review service identities separately. Do not grant broad Owner permissions simply to deploy connectors.

## ADR-04 — Storage and retention

Choose Analytics-capable storage for data supporting scheduled detection and incident investigation. Evaluate supported lower-cost plans or Sentinel data lake tiers for suitable high-volume sources after confirming capabilities, licensing, search cost and retention requirements. Record per-table hot and total retention, legal hold requirements and the owner. Defender native hunting availability and workspace table retention are not interchangeable.

## ADR-05 — Configuration lifecycle

Store sanitized architecture, KQL, IaC and deployment parameters in version control. Use change review, nonproduction validation and an approved rollout window. Keep secrets outside the repository. Track connector versions, DCR associations and policy assignments. Do not enable automatic remediation merely because ingestion succeeds.

## ADR-06 — Recovery and continuity

Define source-side buffering and replay expectations, connector recovery procedures and escalation owners. Retain source logs where required independently of Sentinel. Monitor gaps and reconcile backfill where supported. A single workspace is not a cross-region disaster-recovery solution. Evaluate recovery requirements before adding a separate workspace or region; prevent duplicate ingestion and incident generation during failover.
