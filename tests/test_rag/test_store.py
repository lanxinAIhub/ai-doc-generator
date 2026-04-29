"""Tests for VectorStore."""

import tempfile

from ai_docgen.rag.store import VectorStore
from ai_docgen.rag.chunker import Chunk


def test_store_upsert_and_search(tmp_path):
    store = VectorStore(path=str(tmp_path / "chroma"), collection="test")
    chunks = [
        Chunk(text="Python is a programming language", metadata={"source": "lang.md"}, id="c1"),
        Chunk(text="FastAPI is a web framework", metadata={"source": "web.md"}, id="c2"),
        Chunk(text="ChromaDB is a vector database", metadata={"source": "db.md"}, id="c3"),
    ]
    # Use simple fake embeddings
    embeddings = [
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 1.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
    ]
    store.upsert(chunks, embeddings)
    assert store.count == 3

    results = store.search([1.0, 0.0, 0.0, 0.0], top_k=1)
    assert len(results) == 1
    assert results[0][0].id == "c1"


def test_store_delete_by_source(tmp_path):
    store = VectorStore(path=str(tmp_path / "chroma"), collection="test")
    chunks = [
        Chunk(text="Doc A", metadata={"source": "a.md"}, id="a1"),
        Chunk(text="Doc B", metadata={"source": "b.md"}, id="b1"),
    ]
    store.upsert(chunks, [[1.0, 0.0], [0.0, 1.0]])
    assert store.count == 2

    store.delete_by_source("a.md")
    assert store.count == 1


def test_store_clear(tmp_path):
    store = VectorStore(path=str(tmp_path / "chroma"), collection="test")
    store.upsert([Chunk(text="x", id="x1", metadata={"source": "test"})], [[1.0, 0.0]])
    assert store.count == 1
    store.clear()
    assert store.count == 0
