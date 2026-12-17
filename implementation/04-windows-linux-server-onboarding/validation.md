# Acceptance and validation

Execution record: no live Azure deployment or KQL execution. The following checks define expected outcomes.

| Scenario | Evidence |
|---|---|
| Windows DCR | Validated ARM resource, Microsoft-SecurityEvent stream and intended XPath |
| Linux DCR | Validated ARM resource, Microsoft-Syslog stream and approved facilities |
| Azure VM identity | Existing system-assigned identity verified |
| Arc registration | Correct connected resource and agent status |
| Inspect mode | Reads only, no extension or association changes |
| Apply authorization | Explicit approval required |
| Existing association | Script stops without overwriting |
| Existing AMA | Preserve extension and review before association |
| Windows security event | Known authorized event in SecurityEvent with expected host and ID |
| Linux marker | Known harmless marker in Syslog |
| Missing host | Inventory comparison identifies missing heartbeat |
| Data quality | Source event, ingestion delay and duplicates assessed |
| Access | Scoped permitted and denied operations verified |
| Rollback | Remove only owned association without disrupting other workloads |

Record source alias, resource type, agent version, DCR version, event time, observed ingestion time, expected and actual result, reviewer and change ID. Confirm the event selection satisfies approved detection and audit requirements before scaling. Never publish actual host or account identifiers.
