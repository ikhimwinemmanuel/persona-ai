from evaluation.answer_metrics import calculate_answer_metrics


def test_partial_answer():
    result = {
        "correctness": True,
        "relevance": True,
        "claims": [
            {"claim": "Claim A", "supported": True},
            {"claim": "Claim B", "supported": True},
            {"claim": "Claim C", "supported": False},
        ],
        "required_facts": [
            {"fact": "Fact A", "covered": True},
            {"fact": "Fact B", "covered": False},
        ],
        "refusal_correctness": None,
    }

    scores = calculate_answer_metrics(result)

    assert scores["correctness"] == 1
    assert scores["relevance"] == 1
    assert scores["faithfulness"] == 2 / 3
    assert scores["completeness"] == 0.5
    assert scores["refusal_correctness"] is None
    assert scores["unsupported_claims"] == ["Claim C"]


def test_correct_decline():
    result = {
        "correctness": None,
        "relevance": None,
        "claims": [],
        "required_facts": [],
        "refusal_correctness": True,
    }

    scores = calculate_answer_metrics(result)

    assert scores["correctness"] is None
    assert scores["relevance"] is None
    assert scores["faithfulness"] is None
    assert scores["completeness"] is None
    assert scores["refusal_correctness"] == 1


def test_empty_answer():
    result = {
        "correctness": False,
        "relevance": False,
        "claims": [],
        "required_facts": [
            {"fact": "Fact A", "covered": False}
        ],
        "refusal_correctness": None,
    }

    scores = calculate_answer_metrics(result)

    assert scores["correctness"] == 0
    assert scores["relevance"] == 0
    assert scores["faithfulness"] is None
    assert scores["completeness"] == 0