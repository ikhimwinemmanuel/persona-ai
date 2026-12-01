
# Private S3 bucket for Lambda deployment packages
resource "aws_s3_bucket" "deployment_artifacts" {
  bucket = "${local.name_prefix}-deployments-${data.aws_caller_identity.current.account_id}"

  tags = local.common_tags
}

# Prevent public access to deployment packages
resource "aws_s3_bucket_public_access_block" "deployment_artifacts" {
  bucket = aws_s3_bucket.deployment_artifacts.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}