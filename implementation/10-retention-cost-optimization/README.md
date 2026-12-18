# 10 — Microsoft Sentinel Data Retention and Cost Optimization

[← Portfolio](../../README.md) · [Table plans](table-plans.md) · [Retention policy](retention-policy.csv) · [Cost scenarios](cost-scenarios.md) · [Deployment](deployment.md) · [KQL](cost-monitoring.kql) · [Validation](validation.md)

## Objective

Control Sentinel operating cost while preserving detection coverage, investigation capability and approved audit retention. Classify data by security value, required query features, age, regulatory obligations and actual usage before changing storage tiers.

## Architecture

```mermaid
flowchart LR
 A[Security telemetry] --> B[Approved DCR filtering]
 B --> C{Data classification}
 C -->|Detection and active investigation| D[Analytics tier]
 C -->|Eligible low-touch logs| E[Basic or Auxiliary table plan where supported]
 C -->|Eligible long-term data| F[Sentinel data lake tier]
 D --> G[Analytics rules and hunting]
 D -. Supported mirroring .-> F
 E --> H[Plan-specific search and query]
 F --> I[Historical investigation and lake jobs]
 G --> J[Cost and coverage review]
 H --> J
 I --> J
 K[Azure Cost Management and Usage] --> J
 J --> L[Approved policy and change control]
```

This diagram shows alternative placement options, not automatic routing of the same event to all tiers. Sentinel data lake onboarding changes applicable storage and billing behavior. Basic/Auxiliary are Log Analytics table plans; do not treat them as interchangeable with Sentinel data lake tiers.

## Implementation approach

1. Inventory all workspaces, tables, plans, retention, licensing benefits and current billing meters.
2. Measure at least 30 complete UTC days, including bursts, quiet days and seasonal changes.
3. Map analytic rules, hunting, workbooks and incident evidence to required tables and lookbacks.
4. Review DCR filtering, duplicate ingestion and unnecessary categories before moving a table.
5. Compare pay-as-you-go and eligible daily commitment tiers using daily volumes, not only monthly averages.
6. Evaluate eligible Basic/Auxiliary plans or data lake placement only after capability and cost review.
7. Apply approved changes through the supported management plane, with documented retention safeguards.
8. Reconcile invoice-level cost, query performance and detection coverage after rollout.

## Included artifacts

Two isolated Log Analytics custom table ARM examples (Analytics and Basic), retention matrix, read-only Azure CLI inventory, offline cost calculator with unit-test examples, KQL cost monitoring, and enterprise scenarios. Auxiliary and Sentinel data lake configuration is documented separately because eligibility, API and Defender portal requirements vary. No billing tier or existing retention settings are changed by this repository.

## References

- [Log Analytics table plans](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-platform-logs)
- [Data retention](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/data-retention-configure)
- [Sentinel table settings](https://learn.microsoft.com/en-us/azure/sentinel/manage-table-tiers-retention)
- [ISOC table settings](https://learn.microsoft.com/en-us/azure/sentinel/manage-table-tiers-retention-isoc)
- [Sentinel billing](https://learn.microsoft.com/en-us/azure/sentinel/billing)
- [Reduce Sentinel costs](https://learn.microsoft.com/en-us/azure/sentinel/billing-reduce-costs)
- [Analyze usage](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/analyze-usage)
