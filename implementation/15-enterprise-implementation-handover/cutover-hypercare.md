# Cutover, rollback and hypercare

## Before cutover

Freeze conflicting configuration changes; capture current approved settings, source inventory, rule states and configuration backups. Confirm change window, source owners, on-call team, rollback owner and independent notifications. Keep existing audit logging active. For migration, retain existing monitoring until the approved coexistence and acceptance plan permits retirement; assess duplicate cost.

## During cutover

1. Verify destination, access and health.
2. Enable only approved source wave and verify known events plus counts.
3. Enable approved detections after data is present. Verify incident routing and notification.
4. Enable only approved automation; high-impact response remains separately gated.
5. Observe baseline, source freshness, errors and cost. Pause expansion at any failed gate.
6. Record actual UTC timestamps, evidence, deviations and owner decisions.

## Rollback triggers

Unexpected critical source loss, unauthorized permissions or response, material parsing/retention regression, sustained backlog beyond agreed limits, or failed mandatory verification. Stop newly enabled paths only when authorized; restore previous approved configuration and source monitoring. Do not delete workspace, purge queues, reset cursor or stop audit trails. Reconcile data gaps; replay only where retained and authorized.

## Hypercare

Proposed initial period: five business days after cutover, extend if instability remains. Daily review of expected-source coverage, latency, alert noise, automation status, service health, usage and unresolved defects. Use business-agreed thresholds rather than asserting universal SLAs. End only after operations owner accepts sustained evidence, incidents are triaged and residual risks have owners. Record formal handover separately.
