# Validation

Execution record: design, template, example parameters and script authored. No live AWS or Azure deployment or KQL execution recorded.

| Scenario | Acceptance evidence |
|---|---|
| Template | CloudFormation validation and approved change set |
| Default logging | Newly created trail remains disabled until approved |
| Bucket security | Public access blocked; encryption and service policy verified |
| Queue security | Standard queue, same region, dedicated path and restricted policy |
| OIDC | Exact issuer, audience, provider ARN and session condition |
| IAM | Approved object/queue access; denied unrelated resources and object deletion |
| CloudTrail delivery | Known event delivered to intended S3 path |
| SQS | Notifications and queue metrics match expected activity |
| Sentinel | Matching account, event ID and source event in AWSCloudTrail |
| Coverage | Each approved account and region tested |
| Delay and duplicates | Measured and reconciled using stable event identifiers |
| Recovery | Connector outage and queue retention limits evaluated |
| Cost and privacy | Measured volume, approved retention and sanitized evidence |
| Rollback | Source audit trail preserved; no audit object deletion |

Run KQL sections independently. Record UTC timestamp, source alias, approved change, observed vs expected results, reviewer and sanitized evidence. The template uses fictional placeholders and commercial cloud assumptions; it is not an organization-trail deployment.
