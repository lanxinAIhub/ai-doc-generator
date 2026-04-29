"""Retriever: combines embedder + store to fetch relevant context."""

from __future__ import annotations

from ai_docgen.rag.chunker import Chunk
from ai_docgen.rag.embedder import Embedder
from ai_docgen.rag.store import VectorStore


class Retriever:
    """Retrieves relevant context from the knowledge base."""

    def __init__(
        self,
        embedder: Embedder,
        store: VectorStore,
        top_k: int = 5,
        score_threshold: float = 0.3,
        category: str | None = None,
    ):
        self._embedder = embedder
        self._store = store
        self._top_k = top_k
        self._score_threshold = score_threshold
        self._category = category

    def retrieve(self, query: str, top_k: int | None = None, category: str | None = None) -> list[tuple[Chunk, float]]:
        """Retrieve relevant chunks for a query.

        Returns:
            List of (Chunk, score) tuples sorted by relevance.
        """
        k = top_k or self._top_k
        cat = category if category is not None else self._category
        query_embedding = self._embedder.embed_query(query)
        return self._store.search(
            query_embedding=query_embedding,
            top_k=k,
            score_threshold=self._score_threshold,
            category_filter=cat,
        )

    def retrieve_as_context(self, query: str, top_k: int | None = None, category: str | None = None) -> str:
        """Retrieve and format chunks as a context string for LLM prompts."""
        results = self.retrieve(query, top_k, category=category)
        if not results:
            return ""
        parts = []
        for i, (chunk, score) in enumerate(results, 1):
            source = chunk.metadata.get("source", "unknown")
            parts.append(f"[Reference {i} (score={score:.2f}, source={source})]\n{chunk.text}")
        return "\n\n---\n\n".join(parts)

    def ingest(self, chunks: list[Chunk]) -> int:
        """Embed and store chunks. Returns number of chunks ingested."""
        if not chunks:
            return 0
        texts = [c.text for c in chunks]
        embeddings = self._embedder.embed(texts)
        self._store.upsert(chunks, embeddings)
        return len(chunks)
