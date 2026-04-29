"""Text chunking strategies."""

from __future__ import annotations

from dataclasses import dataclass, field

from langchain_text_splitters import RecursiveCharacterTextSplitter


@dataclass
class Chunk:
    """A text chunk with metadata."""
    text: str
    metadata: dict = field(default_factory=dict)
    id: str | None = None


def chunk_text(
    text: str,
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
    strategy: str = "recursive",
    metadata: dict | None = None,
) -> list[Chunk]:
    """Split text into chunks.

    Args:
        text: The text to split.
        chunk_size: Maximum chunk size in characters.
        chunk_overlap: Overlap between consecutive chunks.
        strategy: Splitting strategy ("recursive" or "semantic").
        metadata: Metadata to attach to each chunk.

    Returns:
        List of Chunk objects.
    """
    meta = metadata or {}

    if strategy == "recursive":
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )
        texts = splitter.split_text(text)
    else:
        # Fallback: simple fixed-size chunking
        texts = []
        start = 0
        while start < len(text):
            end = start + chunk_size
            texts.append(text[start:end])
            start = end - chunk_overlap
            if start >= len(text):
                break

    chunks = []
    for i, chunk_text in enumerate(texts):
        chunk_meta = {**meta, "chunk_index": i}
        chunks.append(Chunk(text=chunk_text, metadata=chunk_meta, id=f"{meta.get('source', 'chunk')}_{i}"))

    return chunks
