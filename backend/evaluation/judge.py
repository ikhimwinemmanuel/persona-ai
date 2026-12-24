"""Evaluate generated responses using an independent LLM judge."""

import json
from pathlib import Path
from evaluation.judge_validation import (
    JudgeResult,
    validate_evidence,
    validate_action,
)

import boto3
from dotenv import load_dotenv

from evaluation.judge_prompt import (
    JUDGE_SYSTEM_PROMPT,
    build_judge_input,
)


BASE_DIR = Path(__file__).resolve().parent

JUDGE_MODEL_ID = "us.anthropic.claude-haiku-4-5-20251001-v1:0"
JUDGE_REGION = "us-east-1"


def judge_sample(client, sample: dict) -> dict:
    """Submit a single evaluation sample to the judge."""

    response = client.converse(
        modelId=JUDGE_MODEL_ID,
        system=[{"text": JUDGE_SYSTEM_PROMPT}],
        messages=[
            {
                "role": "user",
                "content": [{"text": build_judge_input(sample)}],
            }
        ],
        inferenceConfig={
            "maxTokens": 2000,
            "temperature": 0.0,
        },
    )

    if response.get("stopReason") != "end_turn":
        raise RuntimeError("Judge response did not complete normally")

    text = "".join(
        block.get("text", "")
        for block in response["output"]["message"]["content"]
    )

    # Remove Markdown code fences 
    lines = text.strip().splitlines()

    if (
        len(lines) >= 2
        and lines[0].strip().lower() in {"```json", "```"}
        and lines[-1].strip() == "```"
    ):
        text = "\n".join(lines[1:-1])

    result = json.loads(text)
   

    
    validated_result = JudgeResult.model_validate(result)

    validate_evidence(sample, validated_result)
    validate_action(sample, validated_result)

    return validated_result.model_dump()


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

    sample = data["samples"][0]

    result = judge_sample(client, sample)

    print(f"Evaluation case: {sample['id']}")
    print(json.dumps(result, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    main()