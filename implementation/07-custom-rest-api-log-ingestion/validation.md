# Validation

Seven Python standard-library unit tests were executed locally against the pure ingestion.py core and passed. The tests use in-memory synthetic pages and mocked I/O. Azure Function adapters, dependency installation, ARM deployment, actual identity permissions and live KQL were not executed. No real source API was contacted.

| Local test | Result |
|---|---|
| Page upload/checkpoint order | Passed |
| Upload failure leaves checkpoint unchanged | Passed |
| Repeated cursor rejected | Passed |
| Idle page accepted without upload | Passed |
| Malformed event rejected | Passed |
| Invocation page limit | Passed |
| Checkpoint failure stops processing | Passed |

Reproduce: from function/ run python -m unittest -v. These tests do not prove Azure API acceptance or delivery.

## Deployment acceptance

- Validate ARM and what-if; verify custom table and DCR schema.
- Verify managed identity positive and negative access at approved scopes.
- Verify timer disabled by default, single active worker and approved source authentication.
- Test source pagination, HTTP 429 Retry-After, nonretryable 400/403, timeouts and cursor expiration in a controlled integration environment.
- Simulate upload accepted but response lost; check replay and stable event ID behavior.
- Test checkpoint conditional update with competing ETag and verify no silent overwrite.
- Verify actual table delivery, timestamps, source coverage, duplicate candidates and cost.
- Test recovery using approved checkpoint history and document retention/backlog limits.
- Review telemetry redaction and ensure no source tokens or cursor values are exposed.

Record actual observations and sanitized evidence before production acceptance. Do not publish real source logs, identifiers, checkpoint tokens or credentials.
