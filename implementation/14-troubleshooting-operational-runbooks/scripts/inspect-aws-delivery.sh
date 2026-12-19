#!/usr/bin/env bash
# Read-only; dedicated single-account reference scope. No receive-message, purge or object reads.
set -euo pipefail
: "${EXPECTED_ACCOUNT:?Set approved AWS account}"
: "${AWS_REGION:?Set approved trail home region}"
: "${TRAIL_ARN:?Set approved trail ARN}"
: "${BUCKET:?Set approved S3 bucket name}"
: "${QUEUE_URL:?Set approved SQS URL}"
actual="$(aws sts get-caller-identity --query Account --output text --region "$AWS_REGION")"
[[ "$actual" == "$EXPECTED_ACCOUNT" && "$actual" =~ ^[0-9]{12}$ ]]
[[ "$TRAIL_ARN" == "arn:aws:cloudtrail:$AWS_REGION:$actual:trail/"* ]]
[[ "$QUEUE_URL" == "https://sqs.$AWS_REGION.amazonaws.com/$actual/"* ]]
aws cloudtrail get-trail-status --name "$TRAIL_ARN" --region "$AWS_REGION" --query '{IsLogging:IsLogging,LatestDeliveryTime:LatestDeliveryTime,LatestDeliveryError:LatestDeliveryError}' --output json
aws s3api get-bucket-notification-configuration --bucket "$BUCKET" --expected-bucket-owner "$actual" --region "$AWS_REGION" --output json
aws sqs get-queue-attributes --queue-url "$QUEUE_URL" --region "$AWS_REGION" --attribute-names QueueArn ApproximateNumberOfMessages ApproximateNumberOfMessagesNotVisible MessageRetentionPeriod --output json
echo "Review queue age in CloudWatch, IAM trust/policies and encryption independently. No changes made."
