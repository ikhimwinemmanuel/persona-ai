import pytest
from pydantic import ValidationError

from evaluation.judge_validation import (
    JudgeResult,
    validate_evidence,
    validate_action,
)


@pytest.fixture
def sample():
    return {
        "expected_action": "answer",
        "retrieved_context": [
            {"chunk_id": "summary.txt:0"}
        ],
    }


@pytest.fixture
def assessment():
    return {
        "correctness": True,
        "relevance": True,
        "claims": [
            {
                "claim": "Emmanuel's WAM was 76",
                "supported": True,
                "evidence_chunk_ids": ["summary.txt:0"],
            }
        ],
        "required_facts": [
            {"fact": "WAM: 76", "covered": True}
        ],
        "refusal_correctness": None,
        "reason": "The answer is supported.",
    }


def test_valid_assessment(sample, assessment):
    result = JudgeResult.model_validate(assessment)
    validate_evidence(sample, result)
    validate_action(sample, result)


def test_invalid_data_type(assessment):
    assessment["correctness"] = "true"

    with pytest.raises(ValidationError):
        JudgeResult.model_validate(assessment)


def test_unknown_evidence(sample, assessment):
    assessment["claims"][0]["evidence_chunk_ids"] = [
        "summary.txt:999"
    ]

    result = JudgeResult.model_validate(assessment)

    with pytest.raises(ValueError):
        validate_evidence(sample, result)


def test_missing_evidence(sample, assessment):
    assessment["claims"][0]["evidence_chunk_ids"] = []

    result = JudgeResult.model_validate(assessment)

    with pytest.raises(ValueError):
        validate_evidence(sample, result)


def test_invalid_action(sample, assessment):
    sample["expected_action"] = "decline"

    result = JudgeResult.model_validate(assessment)

    with pytest.raises(ValueError):
        validate_action(sample, result)


def test_valid_decline(sample, assessment):
    sample["expected_action"] = "decline"

    assessment.update(
        correctness=None,
        relevance=None,
        claims=[],
        required_facts=[],
        refusal_correctness=True,
    )

    result = JudgeResult.model_validate(assessment)
    validate_action(sample, result)