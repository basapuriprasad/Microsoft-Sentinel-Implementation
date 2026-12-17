# 06 — AWS CloudTrail Integration

[← Portfolio](../../README.md) · [Deployment](deployment.md) · [IAM and OIDC](iam-oidc.md) · [CloudFormation](cloudformation.json) · [Operations](troubleshooting.md) · [KQL](verification.kql) · [Validation](validation.md)

## Objective

Collect AWS management-plane audit activity into Microsoft Sentinel using the Amazon Web Services S3 connector. CloudTrail delivers compressed JSON files to Amazon S3. Object notifications enter a dedicated standard SQS queue; the Sentinel connector retrieves the corresponding files through an assumed AWS IAM role.

**Reference design:** commercial AWS, one account per deployment, multi-region management trail, one destination workspace. Repeat independently for a second account. An organization trail or centralized cross-account bucket requires a separate policy and prefix review.

## Architecture

```mermaid
flowchart LR
 A[AWS API activity] --> T[Multi-region CloudTrail]
 T -->|JSON GZIP| B[Private S3 bucket]
 B -->|ObjectCreated notification| Q[Standard SQS queue]
 E[Microsoft Entra service identity] -->|OIDC token| ST[AWS STS]
 ST -->|Temporary role credentials| C[Sentinel AWS S3 connector]
 C -->|Poll and acknowledge| Q
 C -->|Read selected objects| B
 C --> W[AWSCloudTrail table]
 W --> D[Sentinel analytics and Defender portal]
```

SQS contains object notifications, not the full CloudTrail events. Sentinel pulls log files; no Azure Monitor Agent, Azure Arc, CloudWatch export or DCR is needed for this native path. S3 and SQS are in the same AWS region, while the trail covers AWS regions. The queue is dedicated to one log type and one S3 path.

## Deployment components

| Component | Purpose |
|---|---|
| CloudTrail | Record management events; multi-region and log-file validation |
| S3 | Private encrypted audit storage |
| SQS | Standard queue for new-object notifications |
| IAM OIDC provider | Federate the documented Microsoft service issuer |
| IAM role | Workspace-bound trust and scoped S3/SQS access |
| Sentinel AWS S3 connector | Poll notifications and retrieve files |
| AWSCloudTrail | Workspace destination table |

The template uses SSE-S3 and SQS-managed encryption, no long-lived access keys, no public bucket, no object deletion rights for the connector. It creates a new trail with logging off by default; it must not replace an existing audit trail. The existing OIDC provider must be approved and configured separately. For KMS or organization trails, adapt policies with the appropriate owners.

## Implementation sequence

1. Approve source inventory, existing trail strategy, data residency, cost and workspace.
2. Install Amazon Web Services solution and open the AWS S3 connector.
3. Review the existing AWS OIDC provider and configure the Sentinel audience.
4. Prefer Microsoft's official connector setup script for supported environments, or review the included single-account CloudFormation example.
5. Configure the connector with IAM role ARN, SQS URL and CloudTrail destination.
6. Start the newly approved trail if appropriate, verify delivery and match an authorized read-only API event in Sentinel.
7. Measure delay, coverage, duplicates and cost before scaling.

Do not run the legacy CloudTrail LookupEvents connector against overlapping scope without a migration plan. Review queue ownership before connecting other consumers, including Defender for Cloud.

## References

- [AWS S3 connector](https://learn.microsoft.com/en-us/azure/sentinel/connect-aws?tabs=s3)
- [AWS OIDC environment setup](https://learn.microsoft.com/en-us/azure/sentinel/connect-aws-configure-environment)
- [AWSCloudTrail schema](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/awscloudtrail)
- [CloudTrail bucket policy](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/create-s3-bucket-policy-for-cloudtrail.html)
- [S3 destination permissions](https://docs.aws.amazon.com/AmazonS3/latest/userguide/grant-destinations-permissions-to-s3.html)
