
"""Utilities for preventing duplicate notifications."""
from botocore.exceptions import ClientError
import hashlib


def notification_dedupe_key(
    session_id: str,
    question: str,
    timestamp: int,
) -> str:
    """Generate a stable notification key for a one-hour window."""

    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("Invalid session ID")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Invalid question")

    # Treat equivalent spacing and letter casing as the same question.
    normalized_question = " ".join(question.casefold().split())

    # Group notifications into one-hour windows.
    hour_window = timestamp // 3600

    # Hash identifiers rather than storing visitor questions in S3 keys.
    value = f"{session_id.strip()}\0{normalized_question}"
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()

    return f"notification-dedupe/{hour_window}/{digest}"


def claim_notification(
    s3_client,
    bucket: str,
    session_id: str,
    question: str,
    timestamp: int,
) -> bool:
    """Atomically claim a notification key in S3."""

    if not isinstance(bucket, str) or not bucket.strip():
        raise ValueError("Invalid S3 bucket")

    key = notification_dedupe_key(
        session_id=session_id,
        question=question,
        timestamp=timestamp,
    )

    try:
        s3_client.put_object(
            Bucket=bucket,
            Key=key,
            Body=b"claimed",
            ContentType="text/plain",
            IfNoneMatch="*",
        )

        # This request successfully created the claim.
        return True

    except ClientError as error:
        error_code = error.response["Error"]["Code"]

        if error_code in ("PreconditionFailed", "412"):
            # An existing claim means this is a duplicate.
            return False

        # Other AWS failures must not be mistaken for duplicates.
        raise


def deliver_notification_once(
    s3_client,
    bucket: str,
    session_id: str,
    question: str,
    reason: str,
    timestamp: int,
    send_notification,
) -> dict:
    """Claim a notification before attempting Slack delivery."""

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid notification reason")

    # 1. Attempt an atomic S3 claim.
    claimed = claim_notification(
        s3_client=s3_client,
        bucket=bucket,
        session_id=session_id,
        question=question,
        timestamp=timestamp,
    )

    # 2. Do not send a notification if the claim already exists.
    if not claimed:
        return {
            "sent": False,
            "status": "duplicate",
        }

    # 3. Only the successful claimant can attempt Slack delivery.
    try:
        accepted = send_notification(
            question=question.strip(),
            reason=reason.strip(),
        )
    except Exception:
        # The delivery outcome may be uncertain.
        # Retain the S3 claim to avoid an automatic duplicate.
        return {
            "sent": False,
            "status": "unconfirmed",
        }

    if accepted is True:
        return {
            "sent": True,
            "status": "accepted",
        }

    return {
        "sent": False,
        "status": "unconfirmed",
    }
