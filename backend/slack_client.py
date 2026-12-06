
"""Send PersonaAI notifications to Slack."""

import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv


load_dotenv(Path(__file__).with_name(".env"))


def send_slack_notification(question: str, reason: str) -> bool:
    """Send an unanswered professional enquiry to Slack."""

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Reason must be a non-empty string")

    webhook_url = os.getenv("SLACK_WEBHOOK_URL")

    if not webhook_url:
        raise RuntimeError("SLACK_WEBHOOK_URL is not configured")

    if not webhook_url.startswith("https://hooks.slack.com/services/"):
        raise ValueError("Invalid Slack webhook URL")

    payload = {
        "text": (
            "*PersonaAI — Unanswered Professional Enquiry*\n\n"
            f"*Question:* {question}\n"
            f"*Reason:* {reason}"
        )
    }

    request = Request(
        url=webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=5) as response:
            return (
                response.status == 200
                and response.read().decode("utf-8").strip() == "ok"
            )

    except (HTTPError, URLError, TimeoutError):
        return False
