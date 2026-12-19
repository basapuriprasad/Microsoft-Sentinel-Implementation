# Validation

Reference rules, ARM templates and synthetic inventory authored. Static JSON parsing, rule-to-template query consistency and CSV fixture checks do not prove KQL or ARM execution. No live Azure resources, notification deliveries or Sentinel incidents were created.

| Acceptance item | Evidence required |
|---|---|
| Source monitoring prerequisites | Actual table records and supported health categories |
| Inventory | Unique approved keys, valid thresholds and enabled sources |
| Scheduled rules | Disabled defaults, ARM validate/what-if and live KQL result |
| Missing source | Positive control and approved simulated pause in isolated pilot |
| Latency | Known test records, timestamp comparison and threshold test |
| DCR errors | Controlled schema/validation failure in isolated test path |
| Volume anomaly | Expected-case review and replay/baseline verification |
| Notification | Action group test, actual approved firing and resolution |
| Recovery | Known source event, sustained coverage and backlog reconciliation |
| Independent coverage | Workspace outage and notification-path tests |

Use tests/expected-cases.csv as a test matrix, not recorded results. Record test time, source alias, change ID, expected and observed result, reviewer and sanitized evidence. Do not intentionally disrupt production ingestion or generate false incident notifications.
