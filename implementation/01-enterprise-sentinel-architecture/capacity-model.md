# Capacity and cost planning

## Example sizing inputs

These figures are illustrative measured-volume targets for planning a pilot, not actual observed ingestion or vendor price quotes. Replace them with measured billable GB/day before making a purchasing decision.

| Source | Example GB/day |
|---|---:|
| Azure Activity | 0.5 |
| Entra sign-in and audit | 3 |
| Windows Security Events | 20 |
| Linux Syslog | 8 |
| Palo Alto CEF | 30 |
| AWS CloudTrail | 2 |
| Selected Defender data | 5 |
| Custom logs | 1.5 |
| Total | 70 |

At 70 GB/day, a 30-day month contains 2,100 GB before billability adjustments. A 25% planning headroom implies 87.5 GB/day, or 2,625 GB per 30-day month. Do not treat raw source bytes as billable volume; measure the actual table billing fields and account for applicable included benefits.

## Estimation method

- Daily usage: sum billable ingestion by table and workspace.
- Monthly usage: daily observed GB × days in billing period, adjusted for growth and uneven traffic.
- Ingestion charge: apply actual regional pricing and eligible billing plan or commitment tier. Avoid summing separate Sentinel and Log Analytics meters when the selected billing model already combines them.
- Other charges: additional retention, query/search costs, supported data lake consumption, Logic Apps runs, forwarder infrastructure, AWS S3/SQS and data transfer where applicable.
- Compare pay-as-you-go and commitment options against a measured usage distribution, not a single peak.
- Set Azure Cost Management budgets and alerts. Budgets notify; they do not cap ingestion.

## Data quality before filtering

Tie each category to detection requirements. Measure which events and fields are used in investigations and compliance evidence. Review DCR changes with source and detection owners. Never discard essential audit evidence just to reduce ingestion costs. Verify the table supports the intended transformation and tier before deployment.

See [Sentinel pricing](https://azure.microsoft.com/en-us/pricing/details/microsoft-sentinel/) and [table tiers and retention](https://learn.microsoft.com/en-us/azure/sentinel/manage-table-tiers-retention) for current capabilities and pricing.
