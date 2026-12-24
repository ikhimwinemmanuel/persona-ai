# Retrieval Evaluation

## Objective

Evaluate and compare the retrieval performance of FAISS,
BM25 and hybrid search in PersonaAI.

## Methodology

- [Evaluation dataset](../../backend/evaluation/dataset.json): 8 answerable questions
- Knowledge base: 11 document chunks
- Retrieval depth: K = 5
- Metrics: Recall@5 and Mean Reciprocal Rank (MRR@5)
- Fusion method: Reciprocal Rank Fusion (RRF) with k = 60

## Results

| Retrieval Method | Recall@5 | MRR@5 |
|------------------|----------|-------|
| FAISS            | 0.812    | 0.792 |
| BM25             | 1.000    | 0.938 |
| Hybrid           | 1.000    | 0.854 |

## Key Findings

- BM25 achieved the highest ranking performance.
- Hybrid retrieval recovered relevant chunks missed by FAISS.
- Both BM25 and hybrid retrieval achieved 100% recall.
- Hybrid retrieval is being retained pending further evaluation.

## Limitations

- Small evaluation dataset and knowledge base.
- Results may not generalise to larger document collections.
- Evaluation measures retrieval performance, not generated
  answer accuracy.

## Reproducing the Evaluation

[View Retrieval Evaluation Script](../../backend/evaluation/evaluate_retrieval.py)

From the backend directory, run:

```bash
uv run python -m evaluation.evaluate_retrieval
```

## Evaluation Evidence

![Retrieval Evaluation Results](../screenshots/evaluation/retrieval-evaluation.png)