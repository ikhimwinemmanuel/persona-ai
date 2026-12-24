"""Evaluate and compare retrieval methods."""

import json
from pathlib import Path
from statistics import mean

from dotenv import load_dotenv

from embeddings import embed_text
from retrieval import load_faiss_index, search_faiss
from bm25 import search_bm25
from hybrid import hybrid_search
from evaluation.metrics import recall_at_k, reciprocal_rank_at_k


BASE_DIR = Path(__file__).resolve().parent
TOP_K = 5


def main():
    load_dotenv(BASE_DIR.parent / ".env")

    dataset = json.loads(
        (BASE_DIR / "dataset.json").read_text(encoding="utf-8")
    )

    index, chunks = load_faiss_index(str(BASE_DIR.parent / "index"))

    scores = {
        "FAISS": [],
        "BM25": [],
        "Hybrid": [],
    }

    for case in dataset:
        if case["expected_action"] != "answer":
            continue

        question = case["question"]
        relevant_ids = case["relevant_chunk_ids"]

        embedding = embed_text(question)

        results = {
            "FAISS": search_faiss(index, embedding, top_k=TOP_K),
            "BM25": search_bm25(chunks, question, top_k=TOP_K),
            "Hybrid": hybrid_search(
                index, chunks, embedding, question, top_k=TOP_K
            ),
        }

        print(f"\nQuestion: {question}")

        for method, retrieved in results.items():
            retrieved_ids = [
                chunks[result["index"]]["chunk_id"]
                for result in retrieved
            ]

            recall = recall_at_k(
                retrieved_ids, relevant_ids, TOP_K
            )

            rr = reciprocal_rank_at_k(
                retrieved_ids, relevant_ids, TOP_K
            )

            scores[method].append((recall, rr))

            print(f"{method}: Recall={recall:.3f}, RR={rr:.3f}")

    print("\n--- Retrieval Evaluation Summary ---")

    for method, values in scores.items():
        recall = mean(value[0] for value in values)
        mrr = mean(value[1] for value in values)

        print(f"{method}: Recall@{TOP_K}={recall:.3f}, "
              f"MRR@{TOP_K}={mrr:.3f}")


if __name__ == "__main__":
    main()