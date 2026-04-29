"""Tests for RAG chunking."""

from ai_docgen.rag.chunker import chunk_text, Chunk


def test_chunk_text_basic():
    text = "Hello world. " * 200
    chunks = chunk_text(text, chunk_size=100, chunk_overlap=20)
    assert len(chunks) > 1
    assert all(isinstance(c, Chunk) for c in chunks)
    assert all(len(c.text) <= 120 for c in chunks)  # allow some overflow from separators


def test_chunk_text_metadata():
    text = "Some text here."
    meta = {"source": "test.md", "title": "Test"}
    chunks = chunk_text(text, metadata=meta)
    assert chunks[0].metadata["source"] == "test.md"
    assert chunks[0].metadata["title"] == "Test"
    assert chunks[0].metadata["chunk_index"] == 0


def test_chunk_text_empty():
    chunks = chunk_text("")
    assert chunks == []


def test_chunk_text_single():
    text = "Short text"
    chunks = chunk_text(text, chunk_size=1000)
    assert len(chunks) == 1
    assert chunks[0].text == text
