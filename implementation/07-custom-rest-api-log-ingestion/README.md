# 07 — Custom REST API Log Ingestion

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [Source API contract](api-contract.md) · [ARM template](azuredeploy.json) · [Python function](function/) · [KQL verification](verification.kql) · [Operations](operations.md) · [Validation](validation.md)

## Objective

Ingest security events from a cursor-based external REST API into a Sentinel-enabled Log Analytics workspace when a supported native connector is unavailable. An Azure Functions timer invokes a Python worker that reads paginated events, validates and normalizes the schema, submits them to the Azure Monitor Logs Ingestion API and persists the next unread cursor in Azure Blob Storage.

**Reference source:** ExampleSecurityAPI, a fictional read-only security feed with the explicit contract in api-contract.md. This is an adapter implementation, not a claim of integration with a particular vendor.

## Architecture

```mermaid
flowchart LR
 T[Timer trigger] --> F[Python Azure Function]
 K[Key Vault source token] -. App setting reference .-> F
 B[Blob checkpoint] -->|Resume cursor and ETag| F
 F -->|GET page| S[External REST API]
 S -->|Bounded JSON| F
 F --> N[Validate and normalize]
 N -->|Managed identity token| L[Logs Ingestion API]
 L --> D[Direct DCR]
 D --> W[ExampleSecurityAPI_CL]
 W --> H[Sentinel KQL and analytics]
 L -->|HTTP 204 acceptance| F
 F -->|Conditional checkpoint update| B
```

## Data flow

| Step | Control |
|---|---|
| Read | Fixed HTTPS endpoint, read-only credential, opaque cursor and page size 100 |
| Normalize | UTC timestamps, stable event IDs, five allowed fields; reject malformed page |
| Ingest | Direct DCR, managed identity, JSON payload capped at 500 KB |
| Retry | Three attempts for transient HTTP/network failures, bounded delay, no redirects |
| Checkpoint | Advance after successful acceptance; use Blob ETag conditional write |
| Monitor | Sanitized run status, duplicate candidates, ingestion freshness and volume |

The worker processes at most three pages per timer invocation. A failed upload leaves the checkpoint unchanged. If acceptance occurs but the response or checkpoint write is lost, records may replay. The design is at-least-once for a source with replayable, nonexpiring cursors and stable IDs; exactly-once delivery is not promised. A 204 response indicates API acceptance, not proof that every row is queryable. Validate actual table delivery.

## Authentication and deployment

The Function's system-assigned identity receives Monitoring Metrics Publisher on the DCR and Storage Blob Data Contributor on the dedicated checkpoint container. Use a Key Vault reference for the vendor read-only token. Configure identity-based host storage separately; the Function runtime may require broader roles on its dedicated host account. No workspace shared key is used for ingestion.

The ARM template deploys the custom table and DCR into an existing workspace resource group. Function App, storage, identity assignments and source credentials are configured through the deployment guide. The worker defaults to disabled unless INGEST_ENABLED=true.

The reference uses Azure public cloud direct ingestion and public service endpoints over TLS, not private-link networking. A production design must review private endpoints/DCE, API egress, source-specific authentication, retention and data residency.

## References

- [Logs Ingestion API](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview)
- [ARM template tutorial](https://learn.microsoft.com/en-us/azure/azure-monitor/logs/tutorial-logs-ingestion-api)
- [Azure Functions timer trigger](https://learn.microsoft.com/en-us/azure/azure-functions/functions-bindings-timer)
- [Identity-based connections](https://learn.microsoft.com/en-us/azure/azure-functions/manage-connections)
