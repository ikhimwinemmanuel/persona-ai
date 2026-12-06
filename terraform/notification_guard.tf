
# Automatically clean up notification deduplication records.
resource "aws_s3_bucket_lifecycle_configuration" "notification_guard" {
  bucket = aws_s3_bucket.memory.id

  rule {
    id     = "expire-notification-claims"
    status = "Enabled"

    # Only affect notification claims, not conversation history.
    filter {
      prefix = "notification-dedupe/"
    }

    expiration {
      days = 2
    }
  }
}
