
from unittest.mock import MagicMock

import server


def test_bedrock_receives_retrieved_context(monkeypatch):
    """Verify that retrieved evidence reaches Bedrock."""

    fake_chunks = [
        {
            "source": "summary.txt",
            "chunk_id": "summary.txt:0",
            "text": "Emmanuel built an AI analytics agent at BILLINI.",
            "score": 0.0328,
        }
    ]

    # Replace real retrieval with predictable test data

    fake_retrieval = MagicMock(return_value=fake_chunks)

    monkeypatch.setattr(
        server,
        "retrieve_context", 
        fake_retrieval,
        
    )
    

    # Replace the system prompt
    monkeypatch.setattr(
        server,
        "rag_system_prompt",
        lambda: "Answer using retrieved evidence only.",
    )

    # Simulate Amazon Bedrock
    fake_bedrock = MagicMock()

    fake_bedrock.converse.return_value = {
        "output": {
            "message": {
                "content": [
                    {"text": "Emmanuel built an AI analytics agent."}
                ]
            }
        }
    }

    monkeypatch.setattr(
        server,
        "bedrock_client",
        fake_bedrock,
    )

    question = "What did Emmanuel build at BILLINI?"

    response = server.call_bedrock([], question)
    fake_retrieval.assert_called_once_with(question, top_k=5)

    # Verify the answer
    assert "AI analytics agent" in response

    # Inspect what our backend sent to Bedrock
    call_args = fake_bedrock.converse.call_args.kwargs

    assert call_args["system"][0]["text"] == (
        "Answer using retrieved evidence only."
    )

    sent_message = call_args["messages"][-1]["content"][0]["text"]

    assert question in sent_message
    assert "summary.txt:0" in sent_message
    assert "Emmanuel built an AI analytics agent at BILLINI" in sent_message
