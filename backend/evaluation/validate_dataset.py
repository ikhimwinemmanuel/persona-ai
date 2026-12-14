"""Validate PersonaAI's evaluation dataset."""

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

dataset = json.loads(
    (BASE_DIR / "dataset.json").read_text(encoding="utf-8")
)

chunks = json.loads(
    (BASE_DIR.parent / "index" / "chunks.json").read_text(
        encoding="utf-8"
    )
)

# Collect all valid chunk IDs from the knowledge index.
valid_chunk_ids = {chunk["chunk_id"] for chunk in chunks}

valid_actions = {"answer", "notify_owner", "decline"}
seen_ids = set()

# Validate each evaluation case.
for case in dataset:
    case_id = case["id"]

    assert case_id not in seen_ids, f"Duplicate ID: {case_id}"
    assert case["question"].strip(), f"Empty question: {case_id}"
    assert case["expected_action"] in valid_actions

    seen_ids.add(case_id)

    for chunk_id in case["relevant_chunk_ids"]:
        assert chunk_id in valid_chunk_ids, (
            f"Invalid chunk ID: {chunk_id}"
        )

    if case["expected_action"] == "answer":
        assert case["expected_answer"], f"Missing answer: {case_id}"
        assert case["relevant_chunk_ids"], f"Missing evidence: {case_id}"

print(f"Successfully validated {len(dataset)} evaluation cases.")
print(f"Knowledge index contains {len(chunks)} chunks.")