# IAM and OIDC authentication

## Commercial cloud configuration

| Setting | Value |
|---|---|
| Issuer | https://sts.windows.net/33e01921-4d64-4f8c-a055-5bdaffd5e33d/ |
| Audience | api://1462b192-27f7-4cb9-8523-0f4ecb54b47e |
| AWS role prefix | OIDC_ |
| STS action | sts:AssumeRoleWithWebIdentity |
| Role session name | MicrosoftSentinel_<workspace-customer-GUID> |

Use the actual provider ARN from AWS IAM. Microsoft's published commercial issuer is service-specific; do not substitute your organization's Entra tenant ID. Confirm the issuer, ARN path/trailing slash and audience in the current connector instructions. Reuse the existing provider if Defender for Cloud already uses it, adding the approved Sentinel audience without removing other audiences. AWS validates the provider TLS certificate according to its OIDC configuration; follow current vendor thumbprint guidance.

The trust policy in cloudformation.json requires both audience and the exact workspace-specific session name, following Microsoft's documented pattern. This is not the legacy cross-account role/external ID pattern. Do not remove these conditions to resolve authorization failures.

## Permission separation

| Principal | Approved permissions |
|---|---|
| AWS deployment operator | Scoped CloudFormation change set and execution rights, IAM role/policy creation, S3 bucket/policy/notification, SQS queue/policy and CloudTrail configuration |
| OIDC administrator | Read and approved create/update of the specific identity provider and client ID list |
| CloudTrail service | GetBucketAcl and PutObject to its designated bucket/prefix; restricted by trail ARN |
| S3 service | SendMessage to the designated SQS queue; restricted by source bucket and account |
| Sentinel role | GetObject in CloudTrail path, GetBucketLocation, scoped ListBucket, ReceiveMessage/DeleteMessage/ChangeMessageVisibility/GetQueueAttributes/GetQueueUrl on one queue |
| Azure deployment operator | Sentinel workspace write and solution installation rights |
| SOC investigator | Scoped workspace read/query and Sentinel RBAC |

The role policy is a deliberately narrow example for the template's dedicated SSE-S3/SSE-SQS resources. Compare with Microsoft's connector-specific policy and confirm supported operations in the pilot. Do not grant blanket S3, SQS, IAM or CloudTrail administrative rights to the runtime role. Queue deletion of processed messages is distinct from deleting the queue or source log objects.

If using customer-managed KMS keys, configure the approved key policy and narrowly scoped decrypt permission for the connector; encrypted SQS destinations also require the appropriate S3 service key permissions. Do not disable encryption to bypass access problems.

For least-privilege deployment, use an approved AWS identity with temporary credentials and a separately reviewed CloudFormation execution role. Review role trust, SCPs, permission boundaries and resource policies. No real account or workspace IDs belong in the public repo.

References:
- https://learn.microsoft.com/en-us/azure/sentinel/connect-aws-configure-environment
- https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_create_oidc.html
- https://docs.aws.amazon.com/AmazonS3/latest/userguide/grant-destinations-permissions-to-s3.html
