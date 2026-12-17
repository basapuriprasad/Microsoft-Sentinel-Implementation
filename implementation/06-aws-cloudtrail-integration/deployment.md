# Deployment

## Prerequisites

Authorized commercial AWS account, approved new bucket/queue/trail names, an existing approved OIDC provider with the Sentinel audience, AWS CLI with temporary credentials, Sentinel-enabled workspace and approved workspace write access. Install the Amazon Web Services solution in Content Hub. Review existing trail delivery, retention, encryption, log types, region, licensing and expected charges. Avoid creating an unnecessary second management trail.

## Recommended supported route

Use Microsoft's official AWS S3 setup script from the connector page. Review its source, requested resources, AWS identity and output before running. Choose the CloudTrail log type and intended path. Preserve existing resources and never reuse a queue consumed by a separate integration. The official setup and the following template are alternatives, not cumulative deployment steps.

## Reference CloudFormation route

The template is restricted to a new single-account commercial deployment. Set the parameters in a local copy of parameters.example.json; replace all fictional values. Never commit actual identifiers or credentials. CloudFormation creates a private, versioned bucket with SSE-S3, a dedicated standard queue with SQS-managed encryption, restricted service policies, a new multi-region trail and a named OIDC role. No logging begins until EnableLogging is explicitly changed. CloudFormation stack creation can still incur charges.

Run scripts/prepare-change-set.sh in inspect mode first. It checks AWS account, region and template syntax; apply mode creates an unexecuted CREATE change set only, never executes it. Review the change set and ensure all names are new. Named IAM creation requires CAPABILITY_NAMED_IAM. Obtain approval before executing the change set using the AWS console or CLI. If the template requires adjustments in your account, review them rather than weakening controls.

Check stack outputs for RoleArn and QueueUrl. In Sentinel > Data connectors > Amazon Web Services S3, enter the role ARN and queue URL and select the CloudTrail destination. Verify that the configured workspace GUID matches the trust policy. After the connector and source owner are ready, use a separately approved stack update with EnableLogging=true. Never stop an existing audit trail as part of connector testing.

## Verify

Run a harmless authorized AWS read operation such as aws ec2 describe-regions --region "$AWS_REGION" with an identity already permitted. Record its timestamp and account; wait for ordinary CloudTrail delivery. Confirm a matching object under AWSLogs/<account>/CloudTrail/, queue metrics and matching AWSCloudTrail event. Do not manually receive/delete from the live connector queue just to test it.

## Existing trail / organization design

For existing resources, follow the vendor's manual or automatic path instead of this new-resource stack. Review bucket notification configuration as a whole; S3 notification updates replace the configuration. Preserve existing destinations and avoid overlapping filters. Organization trails have different paths and service policies. Configure separate queues and approved role resource scopes per path. Confirm data residency and cross-account key access.

## Rollback

Disconnect only the newly added Sentinel connector after approved review. Preserve source audit logging and retained S3 objects. Stack deletion can remove IAM or resource policies even when bucket, queue and trail resources are retained; it is not a safe automatic rollback for an active trail. Plan ownership transfer and policy preservation first. Never purge a queue or delete audit logs as routine troubleshooting.
