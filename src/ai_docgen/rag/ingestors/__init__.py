"""Ingestor factory."""

from __future__ import annotations

from ai_docgen.config import KnowledgeSourceConfig
from ai_docgen.rag.ingestors.base import BaseIngestor


def get_ingestor(source: KnowledgeSourceConfig) -> BaseIngestor:
    """Create an ingestor from a knowledge source config."""
    stype = source.type.lower()

    if stype == "local":
        from ai_docgen.rag.ingestors.local_file import LocalFileIngestor
        return LocalFileIngestor(path=source.path or ".")

    elif stype == "git":
        from ai_docgen.rag.ingestors.git_repo import GitRepoIngestor
        return GitRepoIngestor(url=source.url or "")

    elif stype == "confluence":
        from ai_docgen.rag.ingestors.confluence import ConfluenceIngestor
        return ConfluenceIngestor(
            base_url=source.url or "",
            spaces=source.spaces,
            token_env=source.token_env or "CONFLUENCE_TOKEN",
        )

    elif stype == "notion":
        from ai_docgen.rag.ingestors.notion import NotionIngestor
        return NotionIngestor(token_env=source.token_env or "NOTION_TOKEN")

    elif stype == "feishu":
        from ai_docgen.rag.ingestors.feishu import FeishuIngestor
        return FeishuIngestor(
            app_id_env="FEISHU_APP_ID",
            app_secret_env="FEISHU_APP_SECRET",
        )

    else:
        raise ValueError(f"Unsupported ingestor type: {source.type!r}")


def ingest_and_store(source: KnowledgeSourceConfig, retriever, category: str = "default") -> int:
    """Full pipeline: ingest -> chunk -> embed -> store."""
    from ai_docgen.rag.chunker import chunk_text

    ingestor = get_ingestor(source)
    total = 0
    for doc in ingestor.ingest():
        chunks = chunk_text(
            doc.content,
            metadata={"source": doc.source, "title": doc.title, "category": category},
        )
        count = retriever.ingest(chunks)
        total += count
    return total
