
"""Tests for PersonaAI's Slack notification function."""

import json
from unittest.mock import MagicMock
from urllib.error import URLError

import pytest
import slack_client


def test_successful_slack_notification(monkeypatch):
    """Verify a successful Slack response returns True."""

    monkeypatch.setenv(
        "SLACK_WEBHOOK_URL",
        "https://hooks.slack.com/services/test/fake/webhook"
    )

    # Simulate Slack returning HTTP 200 with body "ok".
    fake_response = MagicMock()
    fake_response.status = 200
    fake_response.read.return_value = b"ok"

    fake_connection = MagicMock()
    fake_connection.__enter__.return_value = fake_response

    fake_urlopen = MagicMock(return_value=fake_connection)
    monkeypatch.setattr(slack_client, "urlopen", fake_urlopen)

    result = slack_client.send_slack_notification(
        question="Is Emmanuel available for an interview?",
        reason="Availability is not in the knowledge base."
    )

    assert result is True

    # Verify the question was included in the HTTP request.
    request = fake_urlopen.call_args.args[0]
    payload = json.loads(request.data.decode("utf-8"))

    assert "Is Emmanuel available" in payload["text"]


def test_slack_network_failure(monkeypatch):
    """Verify network errors don't report successful delivery."""

    monkeypatch.setenv(
        "SLACK_WEBHOOK_URL",
        "https://hooks.slack.com/services/test/fake/webhook"
    )

    fake_urlopen = MagicMock(
        side_effect=URLError("Network unavailable")
    )
    monkeypatch.setattr(slack_client, "urlopen", fake_urlopen)

    result = slack_client.send_slack_notification(
        question="Can Emmanuel attend an interview?",
        reason="Availability is unknown."
    )

    assert result is False


def test_empty_question_rejected():
    """Verify empty questions cannot trigger notifications."""

    with pytest.raises(ValueError):
        slack_client.send_slack_notification(
            question="",
            reason="Information unavailable."
        )
