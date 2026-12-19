# Worked example: REST ingestion checkpoint conflict

**Fictional scenario for training, not an observed production incident.**

Two deployment slots accidentally run against the same checkpoint. Both fetch the same cursor and submit overlapping records. One succeeds in updating the checkpoint; the other receives a Blob ETag conflict and stops. Event IDs show repeat candidates.

## Hypothetical cause and evidence

Concurrent writers were enabled during a deployment. The evidence would include slot configuration, invocation correlation IDs, conditional-write failure and duplicate event IDs. An ETag conflict protects the checkpoint from silent overwrite but cannot prevent duplicate uploads that already succeeded.

## Example remediation

Pause the duplicate worker through approved change control, preserve checkpoint history and reconcile the last accepted page against source records. Do not reset the cursor or delete duplicates from audit storage automatically. Resume one approved writer and verify stable progression, backlog and known events.

| Preventive action | Owner | Acceptance |
|---|---|---|
| Isolate slot settings and checkpoint paths | Application owner | Only one active writer per source |
| Review deployment gate | DevOps owner | Preflight confirms worker ownership |
| Monitor ETag conflicts and duplicate IDs | SIEM engineer | Alert and investigation workflow validated |
| Document replay behavior | Source owner | Stable IDs and retention verified |

Actual duplicate volume and any data loss would require source-to-destination reconciliation.
