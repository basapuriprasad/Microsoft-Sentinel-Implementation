# Operations and failure handling

| Symptom | Action |
|---|---|
| Source 401/403 | Check approved credential, scope and Key Vault resolution; no automatic credential escalation |
| Source 429 / transient errors | Bounded retries with Retry-After when valid; longer delays defer to later invocation |
| Azure Monitor 400 | Review table and stream schema, timestamps, size; do not advance cursor |
| Azure Monitor 403 | Verify managed identity and DCR-scoped role, audience and propagation |
| Azure Monitor 429/5xx | Bounded retry; review service limits and ingestion capacity |
| Missing/invalid checkpoint | Stop; restore approved version or source-owner-approved position |
| ETag conflict | Stop; investigate another writer; never overwrite without reconciliation |
| 204 but no table records | Inspect DCR routing, transformation, time range, table and ingestion errors |
| Repeated event IDs | Reconcile replay, ambiguous acceptance or overlapping source exports |
| Growing backlog | Measure source lag and page capacity; adjust schedule/page limits after testing |
| Invalid page or expired cursor | Stop and engage source owner; never silently skip or reset |

Retry only transient HTTP statuses (408, 429, 500, 502, 503, 504) and selected network errors. Maximum three attempts per request; jittered delay and valid Retry-After capped at 15 seconds. Longer or invalid retry values defer/fail the run. A POST timeout can be ambiguous; replay is expected. The Function runtime timeout is a final boundary, not a guarantee that streaming requests have a total wall-clock deadline.

Blob ETag compare-and-swap protects checkpoint state, not exactly-once uploads. Use one active worker per checkpoint. Timer monitoring/host locking helps within one app; separate apps or slots may overlap. Do not enable duplicate instances. For production, consider stronger lease coordination and durable quarantine with explicit replay controls.

KQL duplicate candidates should be reviewed by SourceSystem/EventId. For a stable unique event identity, use arg_max on ingestion time in investigations; do not treat query-time deduplication as reduced ingestion billing. Monitor function failures, ingestion volume, last event time and source cursor lag. Cursor tokens and raw records must not be written to logs; review platform-generated dependency URLs and telemetry redaction, including source query strings.

Pause via INGEST_ENABLED=false or the approved function disable setting before changing schema, credentials or checkpoints. Preserve source logs and checkpoint history; document any deliberate replay and review duplicate consequences.
