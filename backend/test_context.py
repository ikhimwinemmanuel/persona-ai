
from context import rag_system_prompt


def test_rag_system_prompt():
    instructions = rag_system_prompt()

    assert "PersonaAI" in instructions
    assert "COMMUNICATION GUIDELINES" in instructions
    assert "ANSWERING RULES" in instructions

    # The prompt must not contain the full knowledge documents.
    assert "PROFESSIONAL FACTS:" not in instructions
    assert "RESUME:" not in instructions
    assert "Do not make unnecessary claims about current events." in instructions

def test_rag_prompt_includes_response_quality_rules():
    """Verify that the improved communication rules reach Bedrock."""

    instructions = rag_system_prompt()

    # The assistant should answer directly and concisely.
    assert "Answer the visitor's specific question directly" in instructions
    assert "For straightforward questions, use 1-3 sentences" in instructions

    # The assistant should remember visitors without confusing identities.
    assert "Clearly distinguish the visitor from Emmanuel" in instructions

    # A simple introduction should not trigger a full biography.
    assert "Do not immediately provide Emmanuel's biography" in instructions

    # The assistant must not invent links.
    assert "Never invent a URL" in instructions

    # Unrelated questions should not trigger unrelated factual claims.
    assert "without discussing the unrelated topic" in instructions