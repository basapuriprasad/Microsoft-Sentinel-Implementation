# Microsoft Sentinel | Implementation Engineering

**Prasad Basapuri · Security Engineering Portfolio**

Enterprise SIEM architecture, security telemetry onboarding, infrastructure deployment and operational engineering using Microsoft Sentinel and the Microsoft Defender portal.

## Implementation catalog

| Project | Scope |
|---|---|
| [01 — Enterprise Sentinel Architecture](implementation/01-enterprise-sentinel-architecture/README.md) | Reference architecture, source inventory, access, capacity, deployment and acceptance criteria |
| [02 — Multi-Tenant and Multi-Workspace Architecture](implementation/02-multi-tenant-multi-workspace/README.md) | Azure Lighthouse, Defender multitenant management, cross-workspace KQL and delegated access |
| [03 — Azure Native Data Connectors](implementation/03-azure-native-data-connectors/README.md) | Seven Azure and Microsoft security sources, diagnostic settings, connector permissions and KQL verification |
| [04 — Windows and Linux Server Onboarding](implementation/04-windows-linux-server-onboarding/README.md) | Azure Arc, AMA, Windows Security Events, Linux Syslog, DCR deployment and ingestion checks |
| [05 — Palo Alto Firewall Integration](implementation/05-palo-alto-firewall-integration/README.md) | CEF via AMA, Linux forwarder, PAN-OS configuration, resilience and KQL verification |
| [06 — AWS CloudTrail Integration](implementation/06-aws-cloudtrail-integration/README.md) | S3/SQS connector, OIDC federation, scoped IAM, CloudFormation and ingestion verification |
| [07 — Custom REST API Log Ingestion](implementation/07-custom-rest-api-log-ingestion/README.md) | Azure Functions, Python, direct DCR, managed identity, cursor checkpointing and retry handling |
| [08 — Data Collection Rules and Transformations](implementation/08-dcr-transformations/README.md) | Ingestion-time filtering, schema normalization, field minimization, DCR associations and cost modelling |
| [09 — RBAC and Access Management](implementation/09-rbac-access-management/README.md) | Entra ID, PIM, custom roles, managed identities, Defender unified RBAC and access auditing |
| [10 — Data Retention and Cost Optimization](implementation/10-retention-cost-optimization/README.md) | Table plans, Sentinel data lake, retention, commitment tiers, cost modelling and monitoring |
| [11 — Terraform-Based Sentinel Deployment](implementation/11-terraform-sentinel-deployment/README.md) | Modular AzureRM infrastructure, DCRs, diagnostics, RBAC, detections, remote state and CI/CD |
| [12 — Workbooks and Watchlists](implementation/12-workbooks-watchlists/README.md) | Five dashboards, KQL panels, reference CSVs, ARM deployment and governance |
| [13 — Log Ingestion Health Monitoring](implementation/13-log-ingestion-health-monitoring/README.md) | Connector and source health, latency, DCR errors, volume anomaly detection and notifications |
| [14 — Troubleshooting and Operational Runbooks](implementation/14-troubleshooting-operational-runbooks/README.md) | Source-specific fault isolation, read-only diagnostics, escalation, evidence and RCA |
| [15 — Enterprise Implementation Checklist and Handover](implementation/15-enterprise-implementation-handover/README.md) | Requirements, HLD/LLD, implementation milestones, RACI, UAT, release gates and operational acceptance |
| [16 — Sentinel Deployment Automation](implementation/16-end-to-end-deployment-automation/README.md) | Customer configuration, reusable Terraform modules, approval-gated plan/apply, verification and connector handoffs |

## Engineering approach

Design for reliable telemetry, controlled access, operational ownership and measurable acceptance criteria. Start with the business requirements, map the log sources and detection objectives, then select the collection methods and workspace boundaries. Validate data quality before enabling detection and response.

The repository contains reference designs and reusable implementation material. Example environments and capacity assumptions are illustrative.

## Related repositories

- [Microsoft Sentinel Detection Engineering](https://github.com/basapuriprasad/Microsoft-Sentinel-Detection-Engineering) — KQL detection use cases, investigation and tuning.
- [Microsoft Sentinel SOAR Automation](https://github.com/basapuriprasad/Microsoft-Sentinel-SOAR-Automation) — Logic Apps and incident response workflows.

No customer configurations, credentials or incident evidence are included.
