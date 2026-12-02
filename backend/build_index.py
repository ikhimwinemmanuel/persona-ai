
"""Build PersonaAI's searchable knowledge index."""

from pathlib import Path

from embeddings import embed_text
from retrieval import (
    load_documents,
    chunk_documents,
    build_faiss_index,
    save_faiss_index,
)

INDEX_DIR = Path(__file__).resolve().parent / "index"


def build_knowledge_index():
    """Generate and save embeddings for professional documents."""

    if INDEX_DIR.exists():
        raise FileExistsError(
            "Index already exists. Review it before rebuilding."
        )

    documents = load_documents()
    chunks = chunk_documents(documents)

    print(f"Loaded {len(documents)} documents")
    print(f"Created {len(chunks)} chunks")

    embeddings = []

    for number, chunk in enumerate(chunks, start=1):
        embedding = embed_text(chunk["text"])
        embeddings.append(embedding)

        print(f"Embedded chunk {number}/{len(chunks)}")

    index = build_faiss_index(embeddings)

    save_faiss_index(index, chunks, str(INDEX_DIR))

    print(f"Saved {index.ntotal} vectors to {INDEX_DIR}")


if __name__ == "__main__":
    build_knowledge_index()
