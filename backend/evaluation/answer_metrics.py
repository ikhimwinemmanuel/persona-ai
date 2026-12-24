"""Calculate response quality metrics from validated assessments."""


def calculate_answer_metrics(result: dict) -> dict:
    claims = result["claims"]
    required_facts = result["required_facts"]

    unsupported_claims = [
        claim["claim"]
        for claim in claims
        if not claim["supported"]
    ]

    return {
        "correctness": (
            int(result["correctness"])
            if result["correctness"] is not None else None
        ),
        "relevance": (
            int(result["relevance"])
            if result["relevance"] is not None else None
        ),
        "faithfulness": (
            sum(claim["supported"] for claim in claims)
            / len(claims) if claims else None
        ),
        "completeness": (
            sum(fact["covered"] for fact in required_facts)
            / len(required_facts) if required_facts else None
        ),
        "refusal_correctness": (
            int(result["refusal_correctness"])
            if result["refusal_correctness"] is not None else None
        ),
        "unsupported_claims": unsupported_claims,
    }