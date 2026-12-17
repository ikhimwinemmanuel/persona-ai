"""Deterministic retrieval evaluation metrics."""


def recall_at_k(retrieved_ids, relevant_ids, k):
    """Measure the proportion of relevant chunks retrieved."""
    if k <= 0 or not relevant_ids:
        raise ValueError("Invalid evaluation inputs")

    retrieved = set(retrieved_ids[:k])
    relevant = set(relevant_ids)

    return len(retrieved.intersection(relevant)) / len(relevant)


def reciprocal_rank_at_k(retrieved_ids, relevant_ids, k):
    """Measure the ranking of the first relevant chunk."""
    if k <= 0 or not relevant_ids:
        raise ValueError("Invalid evaluation inputs")

    relevant = set(relevant_ids)

    for rank, chunk_id in enumerate(retrieved_ids[:k], start=1):
        if chunk_id in relevant:
            return 1.0 / rank

    return 0.0