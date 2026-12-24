"""Evaluate collected responses using an independent LLM judge."""

import json

import boto3
from dotenv import load_dotenv

from evaluation.judge import (
    BASE_DIR,
    JUDGE_MODEL_ID,
    JUDGE_REGION,
    judge_sample,
)
from evaluation.answer_metrics import calculate_answer_metrics


def main():
    load_dotenv(BASE_DIR.parent / ".env", override=False)

    client = boto3.client(
        "bedrock-runtime",
        region_name=JUDGE_REGION,
    )

    results_dir = BASE_DIR / "results"

    data = json.loads(
        (results_dir / "answer_samples.json").read_text(
            encoding="utf-8"
        )
    )

    samples = data["samples"]
    results = []

    for sample in samples:
        if sample["first_stop_reason"] != "end_turn":
            raise ValueError(
                f"Unexpected stop reason: {sample['id']}"
            )

        assessment = judge_sample(client, sample)
        scores = calculate_answer_metrics(assessment)

        results.append({
            "id": sample["id"],
            "question": sample["question"],
            "expected_action": sample["expected_action"],
            "assessment": assessment,
            "scores": scores,
        })

        print(f"\nEvaluation case: {sample['id']}")
        print(json.dumps(scores, indent=4))

    output = {
        "generator_model": data["generator_model"],
        "judge_model": JUDGE_MODEL_ID,
        "results": results,
    }

    output_path = results_dir / "answer_evaluation.json"

    output_path.write_text(
        json.dumps(output, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"\nEvaluated {len(results)}/{len(samples)} responses.")
    print(f"Results saved to: {output_path}")


if __name__ == "__main__":
    main()