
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

def test_bedrock_notification_tool_cycle(monkeypatch):
    """Test the complete Bedrock tool cycle without external calls."""

    from unittest.mock import Mock

    import server
    import slack_client

    question = "Is Emmanuel available for an AI Engineer interview?"
    tool_use_id = "test-tool-123"

    # Simulate Bedrock requesting the notification tool.
    first_response = {
        "stopReason": "tool_use",
        "output": {
            "message": {
                "role": "assistant",
                "content": [
                    {
                        "toolUse": {
                            "toolUseId": tool_use_id,
                            "name": "notify_owner",
                            "input": {
                                "question": question,
                                "reason": "Interview availability is unknown.",
                            },
                        }
                    }
                ],
            }
        },
    }

    # Simulate Bedrock responding after receiving the tool result.
    second_response = {
        "stopReason": "end_turn",
        "output": {
            "message": {
                "role": "assistant",
                "content": [
                    {"text": "No notification was sent."}
                ],
            }
        },
    }

    # Mock both Bedrock calls.
    mock_bedrock = Mock()
    mock_bedrock.converse.side_effect = [
        first_response,
        second_response,
    ]

    monkeypatch.setattr(
        server, "bedrock_client", mock_bedrock
    )

    # Avoid loading the real RAG knowledge base.
    monkeypatch.setattr(
        server,
        "retrieve_context",
        lambda *args, **kwargs: [],
    )

    monkeypatch.setattr(
        server,
        "rag_system_prompt",
        lambda: "Test system prompt.",
    )

    # Ensure Slack cannot make a real HTTP request.
    def block_slack(*args, **kwargs):
        raise AssertionError(
            "Slack must not be called during dry-run testing."
        )

    monkeypatch.setattr(
        slack_client, "urlopen", block_slack
    )

    # Execute the actual application function.
    reply = server.call_bedrock([], question)

    # Bedrock should have been called exactly twice.
    assert mock_bedrock.converse.call_count == 2

    second_call = mock_bedrock.converse.call_args_list[1]
    messages = second_call.kwargs["messages"]

    # Confirm that the original tool request was preserved.
    assert messages[-2] == first_response["output"]["message"]

    # Verify the tool result sent back to Bedrock.
    tool_result = messages[-1]["content"][0]["toolResult"]

    assert tool_result["toolUseId"] == tool_use_id
    assert tool_result["status"] == "success"

    result_data = tool_result["content"][0]["json"]

    assert result_data["sent"] is False
    assert result_data["status"] == "dry_run"

    # Visitor must not receive a false delivery confirmation.
    assert "No notification has been sent" in reply



def test_chat_passes_session_id_to_bedrock(monkeypatch):
    """Verify that /chat forwards the correct session ID."""

    import asyncio
    from unittest.mock import Mock
    import server

    session_id = "test-session-123"
    question = "Is Emmanuel available for an interview?"

    # Simulate an empty conversation.
    monkeypatch.setattr(
        server,
        "load_conversation",
        lambda session_id: [],
    )

    # Prevent real conversation storage.
    mock_save = Mock()
    monkeypatch.setattr(
        server,
        "save_conversation",
        mock_save,
    )

    # Capture arguments when call_bedrock is called,
    # before /chat modifies the conversation list.
    captured = {}

    def fake_bedrock(conversation, user_message, session_id=None):
        captured["conversation"] = list(conversation)
        captured["user_message"] = user_message
        captured["session_id"] = session_id

        return "This is a test reply."

    mock_bedrock = Mock(side_effect=fake_bedrock)

    monkeypatch.setattr(
        server,
        "call_bedrock",
        mock_bedrock,
    )

    # Execute the real chat endpoint.
    response = asyncio.run(
        server.chat(
            server.ChatRequest(
                message=question,
                session_id=session_id,
            )
        )
    )

    # Verify Bedrock was called exactly once.
    mock_bedrock.assert_called_once()

    # Verify the values at the moment Bedrock was called.
    assert captured["conversation"] == []
    assert captured["user_message"] == question
    assert captured["session_id"] == session_id

    # Verify conversation storage.
    mock_save.assert_called_once()

    assert mock_save.call_args.args[0] == session_id

    # Verify the API response.
    assert response.session_id == session_id
    assert response.response == "This is a test reply."
