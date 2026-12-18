# 08 — Data Collection Rules and Transformations

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [Transformation examples](transformations.kql) · [Test queries](test-transformations.kql) · [Cost model](cost-model.md) · [Verification](verification.kql) · [Validation](validation.md)

## Objective

Apply controlled ingestion-time transformations to normalize security telemetry, exclude explicitly approved low-value records and minimize unnecessary sensitive fields before storage in a Sentinel-enabled Log Analytics workspace. Separate collection settings from transformation logic and validate detection coverage before rollout.

**Platform:** Microsoft Sentinel, Azure Monitor, Azure Monitor Agent (AMA), Azure Arc where applicable, Logs Ingestion API and ARM.

## Architecture

```mermaid
flowchart LR
 A[External API client] -->|JSON and Entra token| D[Direct DCR]
 D --> T[Normalize fields and drop approved routine health records]
 T --> P[Project allowed columns]
 P --> C[TransformLab_CL]
 L[Dedicated Linux pilot] --> M[AMA]
 R[Linux DCR association] -. Configures .-> M
 M --> S[Syslog stream local5]
 S --> F[Exact lab marker filter]
 F --> Y[Syslog]
 C --> W[Sentinel workspace]
 Y --> W
 W --> K[KQL verification and analytics]
```

These are two independent pilot paths. The direct DCR defines an API input stream and destination table; it does not require a machine association. The Linux DCR is associated with a specific AMA-enabled machine. A workspace transformation DCR is a third pattern for supported tables populated without a source-specific DCR; it is not deployed here.

## Included transformations

| Example | Input | Action | Output |
|---|---|---|---|
| Direct API normalization | Custom-TransformLabInput | Normalize casing, drop only successful informational healthcheck records, project approved fields | TransformLab_CL |
| Linux Syslog | Microsoft-Syslog, dedicated local5 facility | Drop one exact synthetic routine-health marker; preserve other records in scope | Syslog |

The custom transformation retains failed health checks, successful and failed logins, unknown events and blank severity/result records. It deliberately excludes RawPayload and AuthorizationHeader from the output schema. This is an allowlist of structured columns, not a general-purpose redaction engine. Remove secrets at the source whenever possible; input still reaches Azure Monitor before standard ingestion-time transformation. Other retained fields can contain sensitive data; govern them independently.

## DCR types and boundaries

| DCR kind | Typical use |
|---|---|
| Direct | Logs Ingestion API with custom stream declarations |
| Linux / Windows | AMA collection, associated to approved machines |
| WorkspaceTransforms | One workspace-level transformation DCR for supported non-DCR ingestion paths |

Standard data-flow transformations start with source and process one record at a time. Use supported operators such as where, extend and project. Output schema and types must match the target table, including TimeGenerated. Cross-record summarize, join and deduplication are not standard ingestion-time operations; use query-time analytics or a separately evaluated supported processing architecture.

## Implementation sequence

1. Inventory data sources, existing DCRs, table schemas, rule dependencies and required audit evidence.
2. Establish a baseline of billable volume, source counts and detection coverage.
3. Test transformations on synthetic data using the supplied KQL harness.
4. Deploy new isolated DCRs after validation and change review; associate only an approved pilot machine.
5. Send controlled samples, compare expected retained/excluded events and verify column types.
6. Measure actual bytes, processing errors, latency and detection impact.
7. Obtain security, source and compliance owner approval before extending scope.

No existing Project 04 or 05 DCR is modified. Filtering is irreversible for discarded records unless an authorized source retains them for replay. Do not discard authentication, privileged actions, threats, audit changes or failed operations based on severity alone.

## References

- [Azure Monitor transformations](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations)
- [Supported transformation KQL](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations-kql)
- [DCR samples](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-rule-samples)
- [Create and test transformations](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/data-collection-transformations-create)
- [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)
