"""Collect PersonaAI responses for answer quality evaluation."""

import json
import os

from pathlib import Path
from unittest.mock import patch


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "results"


def main():
    os.environ["ENABLE_SLACK_NOTIFICATIONS"] = "false"
    os.environ["USE_S3"] = "false"

    import server

    dataset = json.loads(
        (BASE_DIR / "dataset.json").read_text(encoding="utf-8")
    )

    samples = []

    original_retrieval = server.retrieve_context
    original_converse = server.traced_converse

    for case in dataset:
        if case["expected_action"] == "notify_owner":
            continue

        retrieved_context = []
        stop_reasons = []

        def record_retrieval(*args, **kwargs):
            chunks = original_retrieval(*args, **kwargs)
            retrieved_context.extend(chunks)
            return chunks

        def record_converse(**kwargs):
            response = original_converse(**kwargs)
            stop_reasons.append(response.get("stopReason"))
            return response

        with (
            patch.object(server, "retrieve_context", side_effect=record_retrieval),
            patch.object(server, "traced_converse", side_effect=record_converse),
        ):
            answer = server.call_bedrock(
                [],
                case["question"],
                session_id=case["id"],
            )

        samples.append({
            **case,
            "generated_answer": answer,
            "retrieved_context": retrieved_context,
            "first_stop_reason": stop_reasons[0],
        })

        print(f"\nCollected: {case['id']}")
        print(f"Retrieved chunks: {len(retrieved_context)}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "answer_samples.json"

    output_file.write_text(
        json.dumps({
            "generator_model": server.BEDROCK_MODEL_ID,
            "samples": samples,
        }, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nCollected {len(samples)} evaluation responses.")
    print(f"Saved to: {output_file}")

    server.langfuse.flush()


if __name__ == "__main__":
    main()