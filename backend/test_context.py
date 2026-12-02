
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
