# Validation and acceptance

Execution record: design and examples authored; no live Azure connector deployment or KQL execution recorded here.

| Acceptance scenario | Required evidence |
|---|---|
| Azure Activity | Known event for each pilot subscription; correct subscription and destination |
| Entra ID | Known audit and approved sign-in events, correct categories and tenant |
| Defender XDR | Verified incident synchronization and selected streamed event |
| Defender for Cloud | Known supported alert in the integrated or approved standalone path |
| Azure Firewall | Expected rule decision on the intended firewall |
| Key Vault | Known authorized audit event without exposing secret data |
| Storage | Known operation on each approved service, not only parent activity |
| RBAC | Approved operator can configure; unauthorized principal cannot |
| Duplicate control | Existing exports reviewed; no unintended duplicate settings or incidents |
| CLI inspection | No resource changes in default mode |
| CLI apply | Only approved new setting; category and destination validated |
| Data quality | Source ID, event time, ingestion time and required schema confirmed |
| Cost | Measured daily billable volume compared to approved forecast |
| Rollback | Only independently owned setting removed after approval; existing settings preserved |

Run KQL sections independently after onboarding their respective sources. Confirm native hunting versus workspace table schemas. Record UTC time, source alias, change ID, expected result, observed result, reviewer and sanitized evidence. Do not publish tenant IDs, vault/secret names, storage object URIs, identity details or actual alert payloads.
