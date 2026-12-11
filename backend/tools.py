
"""Tool definitions for PersonaAI."""

NOTIFY_OWNER_TOOL = {
    "toolSpec": {
        "name": "notify_owner",
        "description": (
            "Notify Emmanuel about legitimate professional enquiries "
            "requiring his personal input, including interview scheduling, "
            "job opportunities, recruitment enquiries and start-date "
            "availability. Use this tool instead of redirecting visitors "
            "to his portfolio. Do not use for unrelated questions or "
            "confidential information requests."
        ),
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": "The visitor's unanswered question."
                    },
                    "reason": {
                        "type": "string",
                        "description": "Why the available knowledge cannot answer it."
                    }
                },
                "required": ["question", "reason"],
                "additionalProperties": False
            }
        }
    }
}
