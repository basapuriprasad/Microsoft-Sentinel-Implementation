# Initial triage and evidence

## 1. Establish impact

Capture incident/ticket ID, UTC onset, detection time, last known healthy time, workspace and tenant aliases, affected sources and dependent detections. Establish whether the report is a platform outage, a single connector failure, a data quality issue, a permission issue or a query/display problem. Compare a known healthy peer. Check source operating schedules and recent approved maintenance.

## 2. Establish evidence before changes

| Layer | Evidence |
|---|---|
| Source | Known generated event, source timestamp, approved event ID |
| Transport | Delivery status, queue metrics, agent state, network path |
| Processing | DCR association, stream, destination, diagnostic metrics/errors |
| Storage | Correct table, workspace, query context and time range |
| Consumer | Rule execution status, effective permissions and portal context |

Start with read-only inspection. Use an approved synthetic event if there is no natural positive control. Never create harmful traffic to test a detection. Distinguish event time from ingestion time. Queries must use an appropriate lookback and the actual source schema.

Review Azure Service Health for service incidents. Consult independent source-side monitoring if the destination workspace is unavailable. A blank query can reflect missing data, insufficient permissions, a wrong workspace, table-plan restrictions or no source events.

## 3. Isolate the first failed stage

Follow the source-specific runbook. Record observation, expected result, timestamp and hypothesis for each step. Change one variable at a time under approved change control; do not restart shared agents or disable security controls as a first response.

## 4. Recover and close

Prove a known event arrived with the correct source identity, fields and timestamp. Compare sustained volume and latency with baseline; assess gaps and replay feasibility. Review affected detections, not only collector status. Obtain source-owner confirmation, record residual risk and escalate unresolved coverage loss. Use the evidence and RCA templates.
