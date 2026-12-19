# Escalation and handoff

The following response targets are proposed internal examples, not Microsoft or customer SLAs. Adapt to business impact, contractual support and on-call coverage.

| Priority | Example impact | Initial acknowledgement | Escalation |
|---|---|---|---|
| P1 | Broad critical telemetry outage or confirmed material detection blind spot | 15 minutes | Incident manager, SOC lead, source/platform owner; vendor support as required |
| P2 | Multiple critical sources degraded or sustained backlog | 30 minutes | SIEM lead and responsible technical owners |
| P3 | Isolated noncritical source, limited impact or routine access issue | 4 business hours | Source or access owner |
| P4 | Improvement, tuning or documentation request | Next business day | Backlog owner |

Escalate immediately if a security incident is active during a telemetry loss, recovery risks audit evidence, or a proposed change affects shared infrastructure. Do not reduce priority solely because an agent heartbeat is healthy.

## Handoff package

Use [incident-evidence.md](incident-evidence.md). Provide UTC onset and last known good time, affected source/workspace aliases, scope and business impact, redacted error and correlation IDs, tested hypotheses and results, recent approved changes, current owner, requested action and next update. Share restricted logs only through approved secure support channels. Do not put tokens, raw events, internal addresses or identity exports in a public ticket.

## Closure

Incident manager and source owner confirm recovery, remaining gaps, detection impact and follow-up actions. Separate the incident resolution from RCA completion; assign corrective/preventive actions to named organizational roles and agreed dates. If replay is unavailable, document the confirmed or uncertain loss window and risk acceptance.
