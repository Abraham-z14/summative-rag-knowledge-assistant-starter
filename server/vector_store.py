
from typing import Any, List

import chromadb
import requests

from config import Config
from documents import DocumentChunk


def get_chroma_client():
    """Create a persistent local Chroma client."""

    return chromadb.PersistentClient(
        path=Config.CHROMA_PATH
    )


def get_or_create_collection():
    """Get or create the knowledge assistant collection."""

    client = get_chroma_client()

    return client.get_or_create_collection(
        name=Config.COLLECTION_NAME,
        embedding_function=None,
    )


def get_embedding(text: str) -> list[float]:
    """Generate a text embedding using the configured Ollama model."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Embedding text cannot be empty.")

    response = requests.post(
        f"{Config.OLLAMA_BASE_URL.rstrip('/')}/api/embed",
        json={
            "model": Config.EMBEDDING_MODEL,
            "input": text,
            "keep_alive": 0,
        },
        timeout=120,
    )

    response.raise_for_status()

    embeddings = response.json().get("embeddings")

    if not embeddings or not embeddings[0]:
        raise RuntimeError("Ollama returned no embedding.")

    return embeddings[0]


def seed_vector_store(chunks: List[DocumentChunk]) -> int:
    """Store knowledge base chunks with embeddings and metadata."""

    if not chunks:
        return 0

    collection = get_or_create_collection()

    ids = []
    documents = []
    metadatas = []
    embeddings = []

    for chunk in chunks:
        ids.append(chunk.id)
        documents.append(chunk.text)

        metadatas.append({
            "source": chunk.source,
            "title": chunk.title,
            "chunk_index": chunk.chunk_index,
        })

        embeddings.append(get_embedding(chunk.text))

    # Upsert updates existing IDs instead of duplicating them.
    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    return len(chunks)


def retrieve_relevant_chunks(
    question: str,
    top_k: int | None = None,
) -> list[dict[str, Any]]:
    """Retrieve the closest knowledge base chunks."""

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    if top_k is None:
        top_k = Config.TOP_K

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    collection = get_or_create_collection()
    count = collection.count()

    if count == 0:
        return []

    question_embedding = get_embedding(question.strip())

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=min(top_k, count),
        include=["documents", "metadatas", "distances"],
    )

    chunks = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        if not text or not text.strip():
            continue

        metadata = metadata or {}

        chunks.append({
            "text": text,
            "source": metadata.get("source", "unknown"),
            "title": metadata.get("title", "Unknown Source"),
            "chunk_index": metadata.get("chunk_index"),
            "distance": round(float(distance), 4),
        })

    return chunks
