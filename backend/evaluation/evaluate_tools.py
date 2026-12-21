"""Evaluate PersonaAI's notification tool decisions."""

import json
import os

from pathlib import Path
from unittest.mock import patch


def main():
    # Prevent real Slack notifications and S3 session storage.
    os.environ["ENABLE_SLACK_NOTIFICATIONS"] = "false"
    os.environ["USE_S3"] = "false"

    import server

    dataset = json.loads(
        Path(__file__).with_name("dataset.json").read_text(
            encoding="utf-8"
        )
    )

    correct = 0
    passed = 0
    tp = 0
    tn = 0
    fp = 0
    fn = 0

    for case in dataset:
        responses = []
        tool_results = []

        original_converse = server.traced_converse
        original_handler = server.handle_notification_tool

        def record_converse(**kwargs):
            response = original_converse(**kwargs)
            responses.append(response)
            return response

        def record_tool(**kwargs):
            result = original_handler(**kwargs)
            tool_results.append(result)
            return result

        # Observe the real workflow without changing its behaviour.
        with (
            patch.object(server, "traced_converse", side_effect=record_converse),
            patch.object(server, "handle_notification_tool", side_effect=record_tool),
        ):
            reply = server.call_bedrock(
                [],
                case["question"],
                session_id=case["id"],
            )

        expected_tool = case["expected_action"] == "notify_owner"

        first_response = responses[0]

        actual_tool = (
            first_response.get("stopReason") == "tool_use"
            or any(
                "toolUse" in block
                for block in first_response["output"]["message"]["content"]
            )
        )

        valid_tool = (
            len(tool_results) == 1
            and tool_results[0]["status"] == "dry_run"
            and tool_results[0]["sent"] is False
        )

        decision_correct = expected_tool == actual_tool

        if expected_tool and actual_tool:
            tp += 1
        elif not expected_tool and not actual_tool:
            tn += 1
        elif not expected_tool and actual_tool:
            fp += 1
        else:
            fn += 1

        case_passed = decision_correct and (
            valid_tool if actual_tool
            else first_response.get("stopReason") == "end_turn"
            and bool(reply.strip())
        )

        correct += int(decision_correct)
        passed += int(case_passed)

        print(f"\nQuestion: {case['question']}")
        print(f"Expected tool call: {expected_tool}")
        print(f"Actual tool call: {actual_tool}")
        print(f"Result: {'PASS' if case_passed else 'FAIL'}")

        precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0

    print("\n--- Tool Evaluation Summary ---")
    print(f"Decision accuracy: {correct / len(dataset):.2%}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"Validated cases: {passed}/{len(dataset)}")

    print("\n--- Confusion Matrix ---")
    print(f"True Positives:  {tp}")
    print(f"True Negatives:  {tn}")
    print(f"False Positives: {fp}")
    print(f"False Negatives: {fn}")

    server.langfuse.flush()


if __name__ == "__main__":
    main()