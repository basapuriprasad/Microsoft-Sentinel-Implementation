# Operational runbook

## Triage sequence

| Condition | Initial evidence and action |
|---|---|
| Connector failure | Inspect latest SentinelHealth status, source credential/permission and connector configuration; check actual data arrival |
| Missing AMA | Validate inventory and maintenance, resource power/Arc state, AMA extension, DCR association, network and agent logs |
| Missing Palo Alto | Compare other devices and collector heartbeat; verify source-side log generation, forwarding profile, TCP 514 path, CEF parsing and DCR |
| Missing AWS | Check CloudTrail delivery to S3, SQS backlog/oldest age, IAM OIDC trust and connector |
| High latency | Compare source timestamp, ingestion_time, clock synchronization, queue backlog, agent and service metrics |
| DCR errors | Inspect DCRLogErrors in restricted context, stream/schema, transform and API response; correlate request IDs |
| Volume drop/spike | Verify baseline and source schedules; review configuration changes, duplicates, filtering and source activity |

## Proposed service targets

AMA expected heartbeat 15 minutes; continuously active CEF 30 minutes; continuously active AWS account 120 minutes; Windows p95 delay over 10 minutes with at least 20 recently ingested records. These are illustrative initial thresholds, not contractual SLAs. Tune with source owner, actual baseline, network delivery and business impact. The 2-day inventory queries report no rows in that window as unknown last-seen, not as a precise outage start.

CEF volume anomaly uses the last completed UTC hour after 30-minute grace, compares with the same hour on the preceding seven days, requires at least five observed historical nonzero buckets and median >=100 records, then flags below half or above twice the median. Missing historical buckets are not assumed zero. This simple deviation check is not ML or statistical proof. It measures ingestions among events generated within nine days; very old replayed events may be omitted. Evaluate cost of scanning nine days of CEF each hour; use an approved summary architecture at scale. Check weekday/holiday effects and configuration changes.

## Response

Record impacted source, last observed event/heartbeat, connector state, owner, incident ID, affected analytics rules and estimated coverage gap. Escalate according to detection criticality and approved incident policy. Use source-side evidence to determine whether events were actually generated; avoid restarting healthy shared collectors or purging queues. Coordinate remediation with source owner and platform team. Preserve evidence and check replay/retention availability. Verify recovery through a known authorized test event, sustained expected data and measured backlog; don't close solely because a notification resolved.

Monitor Azure Service Health, source-native metrics, independent synthetic checks and alert evaluation failures separately; these detect blind spots that workspace-local KQL cannot reliably detect. Review data quality and costs weekly and source inventory whenever onboarding/offboarding changes.
