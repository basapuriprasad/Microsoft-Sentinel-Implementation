# Enterprise cost modelling

All rates are illustrative currency units (CU), not Azure list prices or measured customer costs. Supply current regional/contract rates and actual daily chargeable Analytics volume, accounting for eligible benefits and billing meters. Simplified Sentinel Analytics billing combines the applicable ingestion charges; do not add Log Analytics ingestion twice.

## Scenario A — Daily commitment

Example: 30 days at 140 GB/day, pay-as-you-go 2.5 CU/GB, 100 GB/day commitment with effective 2 CU/GB.

| Option | Monthly ingestion estimate |
|---|---:|
| Pay as you go | 10,500 CU |
| Commitment: fixed 200 CU/day + 40 GB/day overage at 2 CU | 8,400 CU |
| Illustrative difference | 2,100 CU (20%) |

## Scenario B — Bursty workloads

15 days at 40 GB/day and 15 at 160 GB/day (average 100 GB). Same rates as above. PAYG = 7,500 CU. Commitment = 7,800 CU: unused daily capacity cannot offset overage on other days. Average alone would wrongly imply 6,000 CU.

Commitment tiers charge the daily committed allocation plus daily overage at the effective tier rate; lowering the tier is generally restricted to a 31-day interval. Compare available tier quotes and sustained workload distribution before committing.

## Scenario C — Telemetry placement

Illustrative 200 GB/day: retain 120 GB/day detection-critical telemetry in Analytics; evaluate 80 GB/day verbose data with no approved active rule dependencies for an eligible lower-cost placement. At 2.5 and 0.5 CU/GB respectively, illustrative ingestion cost moves from 15,000 to 10,200 CU per 30 days. Difference 4,800 CU before query, storage, jobs, benefits and commitment effects. If search costs exceed that difference or detections depend on the data, reconsider.

## Scenario D — Retention

At constant 20 GB/day and 365 total days, with 90 days analytics retention, a simplified steady-state long-term footprint is 5,500 GB before compression or billing adjustments. Changing total retention to 730 days implies 12,800 GB in the long-term portion. Do not use steady-state assumptions for a newly deployed or changing workspace. Evaluate actual daily storage age cohorts and applicable lake compression/meter rules.

## Operational savings workflow

Find the largest billable tables, identify duplicates or approved low-value events, evaluate filtering at source or DCR (Project 08), then review retention and placement. Included data and licensing grants may not generate incremental ingestion savings. Cost alerts are notifications, not hard caps. Avoid capping security ingestion without explicit risk acceptance.

Reconcile with actual Cost Management usage by service, meter, region, resource, day and currency. Include search jobs, lake storage/compute, retention, Functions, Logic Apps, storage, export and applicable egress. Use the provided offline calculator for the Analytics ingestion component only.
