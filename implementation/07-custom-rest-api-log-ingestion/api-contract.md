# Source API contract

The included adapter expects a vendor API (or authorized test service) with the following semantics. Adapt fetch and normalization for the actual vendor; not all APIs have cursor semantics.

GET /events?cursor=<opaque-cursor>&limit=100

Authorization: read-only Bearer credential. TLS required. Do not use a token in the URL. The configured endpoint is fixed and redirects are rejected.

Example response (synthetic data):
```json
{"events":[{"id":"event-0001","timestamp":"2026-01-01T12:00:00Z","type":"login","severity":"low"}],"next_cursor":"opaque-next-position","has_more":true}
```

- events: array of at most 100 objects; id stable and unique within this single source; timestamp ISO 8601 with timezone; type and severity strings.
- next_cursor: nonempty opaque token up to 2,048 characters identifying the next unread position, including when has_more is false. Never interpret as a URL.
- has_more: boolean. An idle page may return the same cursor only with no events and has_more=false.
- Re-fetching a cursor must replay the same logical page; retention must cover expected downtime. Token expiration, snapshot pagination, changing page boundaries or mutable IDs require different handling.
- The source owner supplies an approved initial cursor. Missing or invalid checkpoints stop ingestion; there is no automatic reset to earliest/latest.
- Unknown fields are discarded. Malformed required fields stop the entire page; resolve through approved source correction or documented quarantine procedure, not silent skipping.

A vendor returning next links, offset pages, date windows or OAuth refresh tokens needs a dedicated adapter. Do not send credentials to a URL taken from a response.
