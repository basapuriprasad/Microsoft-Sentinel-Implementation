# 14 — Microsoft Sentinel Troubleshooting and Operational Runbooks

[← Portfolio](../../README.md) · [Triage](runbooks/01-initial-triage.md) · [Scenario catalog](scenario-matrix.csv) · [Diagnostics](diagnostics.kql) · [Escalation](escalation.md) · [RCA](rca/) · [Validation](validation.md)

## Objective

Provide a repeatable operational method for restoring Sentinel telemetry and access without disrupting healthy sources or compromising audit evidence. Establish the affected scope, isolate the failing stage, obtain approval for the smallest corrective change, and prove recovery with source-to-workspace evidence.

## Fault isolation

```mermaid
flowchart TD
 A[Report or monitoring alert] --> B[Identify affected sources and time window]
 B --> C{Source events generated?}
 C -->|No or unknown| D[Source owner and native evidence]
 C -->|Yes| E{Delivery path healthy?}
 E -->|No| F[Network / agent / connector / queue]
 E -->|Yes| G{Processing and routing healthy?}
 G -->|No| H[DCR / schema / authorization]
 G -->|Yes| I{Correct workspace and query context?}
 I -->|No| J[RBAC / table plan / time range]
 I -->|Yes| K[Reconcile source and stored records]
 D --> L[Approved corrective change]
 F --> L
 H --> L
 J --> L
 K --> L
 L --> M[Positive test and sustained recovery]
 M --> N[Incident closure and RCA]
```

## Runbook index

| Runbook | Scope |
|---|---|
| [01 Initial triage](runbooks/01-initial-triage.md) | Source, destination, change timeline, business impact |
| [02 Native connectors](runbooks/02-native-connectors.md) | Azure Activity, Entra, Defender XDR, Defender for Cloud |
| [03 AMA and DCR](runbooks/03-ama-dcr.md) | Windows/Linux, Arc, associations, XPath and Syslog |
| [04 Palo Alto CEF](runbooks/04-palo-alto-cef.md) | Firewall configuration, network, forwarder, CEF parsing |
| [05 AWS CloudTrail](runbooks/05-aws-s3-sqs.md) | CloudTrail, S3, SQS, OIDC and scoped IAM |
| [06 REST API ingestion](runbooks/06-rest-api-ingestion.md) | HTTP, token scope, schema, cursor, retries and checkpoints |
| [07 RBAC and portal access](runbooks/07-rbac-access.md) | Azure RBAC, Entra PIM, Defender roles and table access |
| [08 Detection, automation and cost](runbooks/08-detection-automation-cost.md) | Rule execution, playbooks, volume and retention |

## Toolkit

- Four read-only diagnostic scripts for Azure control-plane inspection, AWS inventory and Linux collectors. The fifth script validates an offline synthetic triage scenario and prints a next investigation step.
- Eighteen standalone KQL diagnostic queries with explicit windows and interpretation notes.
- Sixteen enterprise troubleshooting scenarios, a structured escalation matrix, an incident evidence template and two worked fictional RCA examples.

Examples use fictitious names and documentation-only IP ranges. No customer evidence is included. Run diagnostics only against approved resources; some output contains internal resource identifiers and permissions. Never publish raw output.

## Operating boundaries

No automatic remediation, agent restart, queue purge, role assignment, connector recreation, diagnostic settings update or firewall changes are performed by the scripts. Preserve existing logging, evidence and healthy paths. A connector's connected state, an agent heartbeat or an API acceptance response alone does not prove complete ingestion.

## References

- [Connector health](https://learn.microsoft.com/en-us/azure/sentinel/monitor-data-connector-health)
- [CEF and Syslog troubleshooting](https://learn.microsoft.com/en-us/azure/sentinel/cef-syslog-ama-troubleshooting)
- [AWS S3 troubleshooting](https://learn.microsoft.com/en-us/azure/sentinel/aws-s3-troubleshoot)
- [DCR monitoring](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-monitor)
- [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)
- [Sentinel roles](https://learn.microsoft.com/en-us/azure/sentinel/roles)
- [Automation health](https://learn.microsoft.com/en-us/azure/sentinel/monitor-automation-health)
