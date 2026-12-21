# Operational handover

## Operations package

Provide approved as-built architecture/configuration, source inventory, connector and DCR ownership, rule catalog, playbook permissions, watchlist owners, access model, retention/FinOps policy, incident escalation and restricted evidence location. Deliver the actual deployed configuration/version separately from these reference designs.

| Cadence (proposed) | Activity | Owner |
|---|---|---|
| Each shift | Review critical ingestion gaps, health alerts, active incidents and failed automation | SOC shift lead |
| Daily | Source coverage, latency, connector/agent errors, queue age and usage anomalies | SIEM operations |
| Weekly | Rule tuning, watchlist freshness, backlog and cost trends | Detection / SIEM / FinOps |
| Monthly | Access review, retention review, drift and source inventory reconciliation | IAM / platform / compliance |
| After changes | Known-event verification, rule dependency checks and recovery evidence | Change/source owner |

Cadence and escalation must reflect approved operating hours and service agreements. Independent monitoring is required for critical workspace outage scenarios.

## Knowledge transfer

Walk through workspace/Defender navigation, connector ownership, AMA/DCR diagnostics, CEF and AWS delivery path, API checkpoint recovery, RBAC/PIM, cost/retention, dashboards and alert response. Demonstrate in an approved environment, then have the receiving operator perform a controlled troubleshooting exercise. Record trainer, participants, date, evidence and outstanding training items.

## Acceptance

Confirm receiving team has tested access, on-call contacts, support routes, configuration/version ownership, change process and known limitations. Use [Project 13 health monitoring](../13-log-ingestion-health-monitoring/README.md) and [Project 14 runbooks](../14-troubleshooting-operational-runbooks/README.md). Complete signoff/operations-acceptance.md only after actual evidence. Do not close implementation while critical ownership remains unassigned.
