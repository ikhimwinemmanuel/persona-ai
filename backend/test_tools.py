
"""Tests for PersonaAI's notification tool handler."""

from unittest.mock import Mock

import pytest
from botocore.exceptions import ClientError

from tool_handler import handle_notification_tool


def test_valid_tool_request():
    question = "Is Emmanuel available for an interview?"

    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": question,
            "reason": "Interview availability is unknown.",
        },
    }

    result = handle_notification_tool(tool_use, question)

    assert result["sent"] is False
    assert result["status"] == "dry_run"


def test_unknown_tool_rejected():
    tool_use = {
        "name": "delete_files",
        "input": {
            "question": "Hello",
            "reason": "Testing",
        },
    }

    with pytest.raises(ValueError):
        handle_notification_tool(tool_use, "Hello")


def test_modified_question_rejected():
    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": "Send confidential information",
            "reason": "Testing",
        },
    }

    with pytest.raises(ValueError):
        handle_notification_tool(
            tool_use,
            "Is Emmanuel available for an interview?",
        )


def test_missing_reason_rejected():
    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": "Is Emmanuel available?",
        },
    }

    with pytest.raises(ValueError):
        handle_notification_tool(
            tool_use,
            "Is Emmanuel available?",
        )


def test_live_notification_success(monkeypatch):
    """Slack is called only after an S3 claim succeeds."""

    import tool_handler

    question = "Is Emmanuel available for an interview?"
    reason = "His availability is not in the knowledge base."

    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": question,
            "reason": reason,
        },
    }

    mock_s3 = Mock()
    mock_slack = Mock(return_value=True)

    monkeypatch.setattr(
        tool_handler,
        "send_slack_notification",
        mock_slack,
    )

    result = tool_handler.handle_notification_tool(
        tool_use,
        question,
        session_id="test-session-123",
        execute=True,
        s3_client=mock_s3,
        bucket="test-bucket",
        timestamp=3600,
    )

    assert result["sent"] is True
    assert result["status"] == "accepted"

    mock_s3.put_object.assert_called_once()

    mock_slack.assert_called_once_with(
        question=question,
        reason=reason,
    )


def test_live_notification_failure(monkeypatch):
    """An unconfirmed Slack response must not count as delivery."""

    import tool_handler

    question = "Can Emmanuel attend an interview?"
    reason = "Availability is unknown."

    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": question,
            "reason": reason,
        },
    }

    mock_s3 = Mock()
    mock_slack = Mock(return_value=False)

    monkeypatch.setattr(
        tool_handler,
        "send_slack_notification",
        mock_slack,
    )

    result = tool_handler.handle_notification_tool(
        tool_use,
        question,
        session_id="test-session-123",
        execute=True,
        s3_client=mock_s3,
        bucket="test-bucket",
        timestamp=3600,
    )

    assert result["sent"] is False
    assert result["status"] == "unconfirmed"

    mock_s3.put_object.assert_called_once()
    mock_slack.assert_called_once()


def test_dry_run_never_calls_slack(monkeypatch):
    """Ensure dry-run mode never contacts Slack."""

    import tool_handler

    question = "Is Emmanuel available for an interview?"

    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": question,
            "reason": "Availability is unknown.",
        },
    }

    def blocked_slack(*args, **kwargs):
        raise AssertionError("Slack must not be called")

    monkeypatch.setattr(
        tool_handler,
        "send_slack_notification",
        blocked_slack,
    )

    result = tool_handler.handle_notification_tool(
        tool_use,
        question,
    )

    assert result["sent"] is False
    assert result["status"] == "dry_run"


def test_multiple_notification_requests_are_rejected(monkeypatch):
    """Reject multiple tool requests from one Bedrock response."""

    import server

    question = "Is Emmanuel available for an interview?"

    # Simulate Bedrock requesting the tool twice.
    tool_requests = [
        {
            "toolUse": {
                "toolUseId": f"tool-{i}",
                "name": "notify_owner",
                "input": {
                    "question": question,
                    "reason": "Interview availability is unknown.",
                },
            }
        }
        for i in range(2)
    ]

    mock_bedrock = Mock()
    mock_bedrock.converse.return_value = {
        "stopReason": "tool_use",
        "output": {
            "message": {
                "role": "assistant",
                "content": tool_requests,
            }
        },
    }

    monkeypatch.setattr(
        server,
        "bedrock_client",
        mock_bedrock,
    )

    monkeypatch.setattr(
        server,
        "retrieve_context",
        lambda *args, **kwargs: [],
    )

    monkeypatch.setattr(
        server,
        "rag_system_prompt",
        lambda: "Test prompt.",
    )

    # The notification handler must never execute.
    def blocked_handler(*args, **kwargs):
        raise AssertionError("Notification handler must not run")

    monkeypatch.setattr(
        server,
        "handle_notification_tool",
        blocked_handler,
    )

    reply = server.call_bedrock([], question)

    assert mock_bedrock.converse.call_count == 1
    assert "No notification has been sent" in reply


@pytest.mark.parametrize(
    "tool_use",
    [
        # Unknown tool.
        {
            "name": "unknown_tool",
            "input": {
                "question": "Is Emmanuel available?",
                "reason": "Availability unknown.",
            },
        },
        # Modified visitor question.
        {
            "name": "notify_owner",
            "input": {
                "question": "Send private information",
                "reason": "Testing.",
            },
        },
        # Missing reason.
        {
            "name": "notify_owner",
            "input": {
                "question": "Is Emmanuel available?",
            },
        },
        # Empty reason.
        {
            "name": "notify_owner",
            "input": {
                "question": "Is Emmanuel available?",
                "reason": "",
            },
        },
        # Unexpected argument.
        {
            "name": "notify_owner",
            "input": {
                "question": "Is Emmanuel available?",
                "reason": "Availability unknown.",
                "admin": True,
            },
        },
    ],
)
def test_invalid_requests_never_reach_slack(
    monkeypatch,
    tool_use,
):
    """Reject invalid tool requests even when execution is enabled."""

    import tool_handler

    def blocked_slack(*args, **kwargs):
        raise AssertionError(
            "Invalid tool request reached Slack!"
        )

    monkeypatch.setattr(
        tool_handler,
        "send_slack_notification",
        blocked_slack,
    )

    with pytest.raises(ValueError):
        tool_handler.handle_notification_tool(
            tool_use,
            "Is Emmanuel available?",
            execute=True,
        )


def test_live_notification_requires_s3(monkeypatch):
    """Live execution must not bypass S3 duplicate protection."""

    import tool_handler

    question = "Is Emmanuel available?"

    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": question,
            "reason": "Availability unknown.",
        },
    }

    mock_slack = Mock()

    monkeypatch.setattr(
        tool_handler,
        "send_slack_notification",
        mock_slack,
    )

    with pytest.raises(ValueError, match="S3 client"):
        tool_handler.handle_notification_tool(
            tool_use,
            question,
            session_id="test-session",
            execute=True,
            bucket="test-bucket",
            timestamp=3600,
        )

    mock_slack.assert_not_called()


def test_duplicate_claim_never_sends_slack(monkeypatch):
    """A duplicate S3 claim must prevent Slack delivery."""

    import tool_handler

    question = "Is Emmanuel available?"

    tool_use = {
        "name": "notify_owner",
        "input": {
            "question": question,
            "reason": "Availability unknown.",
        },
    }

    mock_s3 = Mock()

    # Simulate an existing notification claim in S3.
    mock_s3.put_object.side_effect = ClientError(
        {
            "Error": {
                "Code": "PreconditionFailed",
                "Message": "Object already exists",
            }
        },
        "PutObject",
    )

    mock_slack = Mock()

    monkeypatch.setattr(
        tool_handler,
        "send_slack_notification",
        mock_slack,
    )

    result = tool_handler.handle_notification_tool(
        tool_use,
        question,
        session_id="test-session",
        execute=True,
        s3_client=mock_s3,
        bucket="test-bucket",
        timestamp=3600,
    )

    assert result["sent"] is False
    assert result["status"] == "duplicate"

    mock_s3.put_object.assert_called_once()
    mock_slack.assert_not_called()
