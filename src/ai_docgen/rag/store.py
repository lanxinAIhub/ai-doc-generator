"""ChromaDB vector store wrapper."""

from __future__ import annotations

from pathlib import Path

import chromadb
from chromadb.config import Settings

from ai_docgen.rag.chunker import Chunk


class VectorStore:
    """Thin wrapper over ChromaDB for storing and searching chunks."""

    def __init__(self, path: str = "./data/chroma", collection: str = "knowledge_base"):
        self._path = Path(path)
        self._path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(path=str(self._path))
        self._collection = self._client.get_or_create_collection(
            name=collection,
            metadata={"hnsw:space": "cosine"},
        )

    @property
    def count(self) -> int:
        return self._collection.count()

    def upsert(
        self,
        chunks: list[Chunk],
        embeddings: list[list[float]],
    ) -> None:
        """Insert or update chunks with their embeddings."""
        if not chunks:
            return
        ids = [c.id or f"chunk_{i}" for i, c in enumerate(chunks)]
        documents = [c.text for c in chunks]
        metadatas = [c.metadata for c in chunks]
        self._collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        score_threshold: float = 0.0,
        source_filter: str | None = None,
        category_filter: str | None = None,
    ) -> list[tuple[Chunk, float]]:
        """Search for similar chunks.

        Returns:
            List of (Chunk, score) tuples sorted by similarity.
        """
        conditions = []
        if source_filter:
            conditions.append({"source": source_filter})
        if category_filter:
            conditions.append({"category": category_filter})
        if len(conditions) == 1:
            where = conditions[0]
        elif len(conditions) > 1:
            where = {"$and": conditions}
        else:
            where = None

        results = self._collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
        )

        chunks_with_scores = []
        if results and results["documents"] and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                distance = results["distances"][0][i] if results.get("distances") else 0.0
                # ChromaDB returns cosine distance; convert to similarity
                score = 1.0 - distance
                if score >= score_threshold:
                    meta = results["metadatas"][0][i] if results.get("metadatas") else {}
                    chunk_id = results["ids"][0][i] if results.get("ids") else None
                    chunk = Chunk(text=doc, metadata=meta or {}, id=chunk_id)
                    chunks_with_scores.append((chunk, score))

        return chunks_with_scores

    def delete_by_source(self, source: str) -> None:
        """Delete all chunks from a specific source."""
        self._collection.delete(where={"source": source})

    def delete_by_category(self, category: str) -> None:
        """Delete all chunks in a category."""
        self._collection.delete(where={"category": category})

    def get_categories(self) -> list[str]:
        """Return sorted list of unique category names stored in the collection."""
        results = self._collection.get(include=["metadatas"])
        categories: set[str] = set()
        for meta in (results.get("metadatas") or []):
            if meta and "category" in meta:
                categories.add(meta["category"])
        return sorted(categories)

    def clear(self) -> None:
        """Remove all data from the collection."""
        self._client.delete_collection(self._collection.name)
        self._collection = self._client.get_or_create_collection(
            name=self._collection.name,
            metadata={"hnsw:space": "cosine"},
        )
