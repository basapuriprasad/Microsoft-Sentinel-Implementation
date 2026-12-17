# Troubleshooting and operations

| Symptom | Check |
|---|---|
| No CloudTrail objects | Trail logging state, delivery status, bucket policy and trail ARN |
| Objects but no SQS notifications | Same region, standard queue, prefix/suffix, queue policy and encryption |
| Queue backlog | CloudWatch ApproximateNumberOfMessagesVisible and ApproximateAgeOfOldestMessage; connector status and throttling |
| STS access denied | Provider ARN, audience, role prefix, workspace session name, IAM/SCP restrictions |
| S3 access denied | Exact object prefix, bucket policy, ownership and KMS if applicable |
| Queue access denied | Runtime role and queue resource policy; distinguish queue URL from ARN |
| Connector connected but no data | Correct log type, JSON GZIP, object path, time range and table |
| Duplicate records | S3/SQS at-least-once delivery, overlapping trails or legacy connector |
| Missing AWS accounts | Trail scope, delivery path, dedicated queues and inventory coverage |
| Unexpected cost | Additional trails, S3 requests/storage, SQS, transfer, Azure ingestion/retention |

Read-only diagnostics with an approved operator:
```bash
aws cloudtrail get-trail-status --name "$TRAIL_ARN" --region "$AWS_REGION"
aws s3api get-bucket-notification-configuration --bucket "$BUCKET"
aws sqs get-queue-attributes --queue-url "$QUEUE_URL" --attribute-names ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible
aws iam get-role --role-name "$ROLE_NAME"
```

Check queue age using CloudWatch metrics. Do not manually consume or purge the queue. Do not grant wildcard access or remove trust conditions to solve a failed connection. A quiet account needs a known authorized test event; no rows does not establish absence of activity. Compare source event IDs with destination evidence and document any gaps. Do not assume notifications provide historical backfill.

Reference: https://learn.microsoft.com/en-us/azure/sentinel/aws-s3-troubleshoot
