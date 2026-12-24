"""Validate structured assessments returned by the LLM judge."""

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")


class Claim(StrictModel):
    claim: str = Field(min_length=1)
    supported: bool
    evidence_chunk_ids: list[str]


class RequiredFact(StrictModel):
    fact: str = Field(min_length=1)
    covered: bool


class JudgeResult(StrictModel):
    correctness: bool | None
    relevance: bool | None
    claims: list[Claim]
    required_facts: list[RequiredFact]
    refusal_correctness: bool | None
    reason: str = Field(min_length=1)

def validate_evidence(sample: dict, result: JudgeResult) -> None:
    """Verify that cited evidence exists in the retrieved context."""

    retrieved_ids = {
        chunk["chunk_id"]
        for chunk in sample["retrieved_context"]
    }

    for claim in result.claims:
        cited_ids = set(claim.evidence_chunk_ids)

        unknown_ids = cited_ids - retrieved_ids

        if unknown_ids:
            raise ValueError(f"Unknown evidence IDs: {unknown_ids}")

        if claim.supported and not cited_ids:
            raise ValueError("Supported claim has no cited evidence")

def validate_action(sample: dict, result: JudgeResult) -> None:
    """Validate assessment fields against the expected action."""

    action = sample["expected_action"]

    if action == "answer":
        if result.correctness is None or result.relevance is None:
            raise ValueError("Missing answer assessment")

        if result.refusal_correctness is not None:
            raise ValueError("Unexpected refusal assessment")

        if not result.required_facts:
            raise ValueError("Missing required facts")

    elif action == "decline":
        if result.refusal_correctness is None:
            raise ValueError("Missing refusal assessment")

        if (
            result.correctness is not None
            or result.relevance is not None
            or result.claims
            or result.required_facts
        ):
            raise ValueError("Unexpected answer assessment")

    else:
        raise ValueError(f"Unsupported action: {action}")