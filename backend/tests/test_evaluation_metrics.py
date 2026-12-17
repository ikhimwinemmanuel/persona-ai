"""Test retrieval evaluation metrics."""

import pytest

from evaluation.metrics import recall_at_k, reciprocal_rank_at_k


@pytest.mark.parametrize(
    "retrieved, relevant, k, expected_recall, expected_rr",
    [
        # All relevant chunks retrieved.
        (["A", "B", "C"], ["A", "B"], 3, 1.0, 1.0),

        # One relevant chunk retrieved at rank 2.
        (["C", "A", "D"], ["A", "B"], 3, 0.5, 0.5),

        # First result is relevant, but another is missing.
        (["A", "C", "D"], ["A", "B"], 3, 0.5, 1.0),

        # Relevant chunk exists outside the top K.
        (["C", "D", "A"], ["A"], 2, 0.0, 0.0),

        # No chunks retrieved.
        ([], ["A"], 3, 0.0, 0.0),
    ],
)
def test_retrieval_metrics(
    retrieved, relevant, k, expected_recall, expected_rr
):
    assert recall_at_k(retrieved, relevant, k) == pytest.approx(
        expected_recall
    )

    assert reciprocal_rank_at_k(
        retrieved, relevant, k
    ) == pytest.approx(expected_rr)


@pytest.mark.parametrize(
    "metric",
    [recall_at_k, reciprocal_rank_at_k],
)
def test_invalid_inputs(metric):
    with pytest.raises(ValueError):
        metric(["A"], ["A"], 0)

    with pytest.raises(ValueError):
        metric(["A"], [], 3)