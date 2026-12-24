"""Summarize saved response quality evaluation results."""

import json
from pathlib import Path
from statistics import mean


def main():
    results_path = (
        Path(__file__).resolve().parent
        / "results"
        / "answer_evaluation.json"
    )

    data = json.loads(results_path.read_text(encoding="utf-8"))
    results = data["results"]

    metrics = [
        "correctness",
        "relevance",
        "faithfulness",
        "completeness",
        "refusal_correctness",
    ]

    print("\n--- Answer Quality Evaluation Summary ---")
    print(f"Evaluated responses: {len(results)}")

    for metric in metrics:
        values = [
            result["scores"][metric]
            for result in results
            if result["scores"][metric] is not None
        ]

        label = metric.replace("_", " ").capitalize()

        if values:
            print(f"{label}: {mean(values):.2%} ({len(values)} cases)")
        else:
            print(f"{label}: N/A")

    total_claims = sum(
        len(result["assessment"]["claims"])
        for result in results
    )

    unsupported_claims = sum(
        len(result["scores"]["unsupported_claims"])
        for result in results
    )

    print(f"Total factual claims: {total_claims}")
    print(f"Unsupported claims: {unsupported_claims}")


if __name__ == "__main__":
    main()