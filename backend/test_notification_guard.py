
import pytest

from notification_guard import notification_dedupe_key


def test_identical_questions_share_key():
    first = notification_dedupe_key(
        "session-123",
        "Is Emmanuel available?",
        3600,
    )

    second = notification_dedupe_key(
        "session-123",
        "  is   EMMANUEL available? ",
        3600,
    )

    assert first == second


def test_different_sessions_have_different_keys():
    first = notification_dedupe_key(
        "session-123", "Interview availability?", 3600
    )

    second = notification_dedupe_key(
        "session-456", "Interview availability?", 3600
    )

    assert first != second


def test_new_hour_creates_new_key():
    first = notification_dedupe_key(
        "session-123", "Interview availability?", 3600
    )

    second = notification_dedupe_key(
        "session-123", "Interview availability?", 7200
    )

    assert first != second


def test_empty_question_is_rejected():
    with pytest.raises(ValueError):
        notification_dedupe_key("session-123", "  ", 3600)


from unittest.mock import Mock
from botocore.exceptions import ClientError

from notification_guard import claim_notification


def test_first_notification_claim_succeeds():
    mock_s3 = Mock()

    result = claim_notification(
        mock_s3,
        "test-bucket",
        "session-123",
        "Is Emmanuel available?",
        3600,
    )

    assert result is True
    mock_s3.put_object.assert_called_once()


def test_duplicate_notification_is_rejected():
    mock_s3 = Mock()

    mock_s3.put_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "PreconditionFailed",
                "Message": "Object already exists",
            }
        },
        "PutObject",
    )

    result = claim_notification(
        mock_s3,
        "test-bucket",
        "session-123",
        "Is Emmanuel available?",
        3600,
    )

    assert result is False


def test_s3_permission_error_is_not_ignored():
    mock_s3 = Mock()

    mock_s3.put_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access denied",
            }
        },
        "PutObject",
    )

    with pytest.raises(ClientError):
        claim_notification(
            mock_s3,
            "test-bucket",
            "session-123",
            "Is Emmanuel available?",
            3600,
        )


def test_s3_concurrency_conflict_is_not_a_duplicate():
    mock_s3 = Mock()

    mock_s3.put_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "ConditionalRequestConflict",
                "Message": "Concurrent write conflict",
            }
        },
        "PutObject",
    )

    with pytest.raises(ClientError):
        claim_notification(
            mock_s3,
            "test-bucket",
            "session-123",
            "Is Emmanuel available?",
            3600,
        )


from notification_guard import deliver_notification_once


def test_claimed_notification_calls_slack():
    mock_s3 = Mock()
    mock_sender = Mock(return_value=True)

    result = deliver_notification_once(
        mock_s3,
        "test-bucket",
        "session-123",
        "Is Emmanuel available?",
        "Availability unknown.",
        3600,
        mock_sender,
    )

    assert result == {
        "sent": True,
        "status": "accepted",
    }
    mock_sender.assert_called_once()


def test_duplicate_never_calls_slack():
    mock_s3 = Mock()
    mock_s3.put_object.side_effect = ClientError(
        {"Error": {"Code": "PreconditionFailed"}},
        "PutObject",
    )

    mock_sender = Mock(return_value=True)

    result = deliver_notification_once(
        mock_s3,
        "test-bucket",
        "session-123",
        "Is Emmanuel available?",
        "Availability unknown.",
        3600,
        mock_sender,
    )

    assert result["status"] == "duplicate"
    mock_sender.assert_not_called()


def test_slack_timeout_retains_claim():
    mock_s3 = Mock()
    mock_sender = Mock(side_effect=TimeoutError("Timeout"))

    result = deliver_notification_once(
        mock_s3,
        "test-bucket",
        "session-123",
        "Is Emmanuel available?",
        "Availability unknown.",
        3600,
        mock_sender,
    )

    assert result["sent"] is False
    assert result["status"] == "unconfirmed"
    mock_s3.delete_object.assert_not_called()


def test_unconfirmed_slack_result():
    mock_s3 = Mock()
    mock_sender = Mock(return_value=False)

    result = deliver_notification_once(
        mock_s3,
        "test-bucket",
        "session-123",
        "Is Emmanuel available?",
        "Availability unknown.",
        3600,
        mock_sender,
    )

    assert result["sent"] is False
    assert result["status"] == "unconfirmed"
