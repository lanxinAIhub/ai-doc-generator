"""Base ingestor protocol."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol, Iterator


@dataclass
class Document:
    """A raw document extracted from a knowledge source."""
    content: str
    metadata: dict = field(default_factory=dict)
    source: str = ""
    title: str = ""


class BaseIngestor(Protocol):
    """Protocol for all ingestor implementations."""

    def ingest(self) -> Iterator[Document]:
        """Extract documents from the source. Yields Document objects."""
        ...
