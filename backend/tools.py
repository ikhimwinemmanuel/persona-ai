
"""Tool definitions for PersonaAI."""

NOTIFY_OWNER_TOOL = {
    "toolSpec": {
        "name": "notify_owner",
        "description": (
            "Notify Emmanuel when a visitor asks a relevant "
            "professional question that cannot be answered "
            "using the available knowledge. "
            "Do not use for unrelated questions."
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
