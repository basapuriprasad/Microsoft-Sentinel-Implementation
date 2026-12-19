# AWS CloudTrail S3/SQS connector

## Delivery path

CloudTrail writes compressed JSON objects to S3. S3 sends object-created notifications to a dedicated standard SQS queue. Sentinel assumes the configured IAM role via OIDC and retrieves the referenced objects. The queue contains notifications, not complete CloudTrail records.

## Diagnostic sequence

1. Confirm trail logging state, scope, delivery status and latest S3 delivery. Use approved read-only identity. Compare a known authorized API event with source evidence.
2. Confirm actual object prefix and suffix, S3 notification filter, same-region standard queue and queue resource policy. Verify source bucket/account conditions and KMS permissions if applicable.
3. Review CloudWatch ApproximateNumberOfMessagesVisible, ApproximateNumberOfMessagesNotVisible and ApproximateAgeOfOldestMessage. A queue with no visible messages may be healthy, empty, or missing notifications. Metrics are approximate.
4. Inspect connector status and SentinelHealth. Check exact queue URL, role ARN, correct log type, workspace, OIDC provider and documented audience/session-name conditions. Verify applicable SCPs, role policy, resource policy and KMS key policy. Do not weaken trust conditions.
5. Inspect permitted object prefix and queue actions; SQS receive/delete/visibility operations are needed for normal connector consumption. Use read-only inspection script; do not call receive-message on a live connector queue.
6. Confirm AWSCloudTrail table and actual RecipientAccountId, event ID and AWSRegion. Check duplicate delivery, overlap with another trail or legacy connector, timestamp and backlog.

## Correction and recovery

Have AWS owner correct the precise policy/filter or delivery issue, or Sentinel owner correct connector configuration. Preserve existing audit logging and objects. Never purge SQS, delete audit files or rotate shared credentials without approval. Confirm known event delivery and declining backlog; assess source retention and replay options for missing notifications. Historical S3 objects are not necessarily backfilled by reconnecting.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/aws-s3-troubleshoot
- https://learn.microsoft.com/en-us/azure/sentinel/connect-aws-configure-environment
