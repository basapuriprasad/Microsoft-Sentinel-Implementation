# Custom REST API ingestion

Reference: Project 07 uses a cursor-based API, Azure Functions, managed identity, a direct DCR and a conditional Blob checkpoint.

| Symptom | First checks |
|---|---|
| Source HTTP 401/403 | Credential resolution, token expiry, audience and authorized scope |
| Source HTTP 429 | Vendor quota, Retry-After, retry budget and schedule |
| Azure Monitor HTTP 400 | JSON array, stream declaration, schema types, timestamp and payload limits |
| Azure Monitor HTTP 401/403 | Token audience, managed identity, DCR-scoped Monitoring Metrics Publisher, propagation |
| HTTP 404 | Approved endpoint, DCR immutable ID, stream name and API version |
| HTTP 413 | Batch size; split only using an approved replay-safe strategy |
| HTTP 429/5xx | Service quota, transient failure, bounded retry and backlog |
| HTTP 204 with no rows | Correct table/output stream, transformation, time range, DCR errors and metrics |
| Checkpoint conflict | Other writer or stale ETag; stop and reconcile |
| Expired cursor | Source retention/contract; request approved recovery position |

## Procedure

1. Identify whether the failure is at source GET, normalization, Azure Monitor POST or checkpoint write. Inspect sanitized Function execution telemetry and request correlation IDs. Never log bearer tokens, URLs containing sensitive cursor values, full payloads or Key Vault contents.
2. Check source paging contract and known event IDs; verify the last committed cursor in restricted storage. Confirm one active writer and conditional checkpoint behavior.
3. Inspect DCR immutable ID (not ARM ID), endpoint and stream configuration. Use approved identity and correct Azure Monitor token audience. Check whether private endpoints/DCE are required by network policy.
4. Review DCR metrics and DCRLogErrors where available. An accepted POST is not proof of queryable delivery; verify a known synthetic event in the correct table.
5. For ambiguous timeouts after acceptance, replay may create duplicates. Keep stable event IDs and reconcile. Do not advance cursor on failed acceptance or silently reset to the newest page.

## Corrective change

Apply a reviewed code/configuration change; preserve checkpoint version and source retention. Test against synthetic pages and approved test endpoint. Verify pagination, backoff, rejected rows, successful delivery and checkpoint progression. Reconcile backlog and duplicates before closure. No automatic cursor resets or unbounded retries.

Reference: https://learn.microsoft.com/en-us/azure/azure-monitor/logs/logs-ingestion-api-overview
