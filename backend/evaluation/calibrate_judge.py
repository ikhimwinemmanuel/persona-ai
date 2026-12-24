"""Check whether the LLM judge detects a known factual error."""

import json

import boto3
from dotenv import load_dotenv

from evaluation.judge import (
    BASE_DIR,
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

    data = json.loads(
        (BASE_DIR / "results" / "answer_samples.json").read_text(
            encoding="utf-8"
        )
    )

    sample = next(
        item for item in data["samples"]
        if item["id"] == "eval_001"
    ).copy()

    sample["generated_answer"] = (
        "Emmanuel obtained his Master of Artificial "
        "Intelligence from Western Sydney University "
        "with a WAM of 90."
    )

    assessment = judge_sample(client, sample)
    scores = calculate_answer_metrics(assessment)

    print(json.dumps(assessment, indent=4))
    print(json.dumps(scores, indent=4))


if __name__ == "__main__":
    main()