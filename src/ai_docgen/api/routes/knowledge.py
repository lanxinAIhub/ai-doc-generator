"""Knowledge base management endpoints."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException

from ai_docgen.api.schemas import IngestRequest, IngestResponse, KnowledgeSourceInfo, KnowledgeCategoryInfo
from ai_docgen.config import KnowledgeSourceConfig, load_config
from ai_docgen.rag.embedder import get_embedder
from ai_docgen.rag.ingestors import ingest_and_store
from ai_docgen.rag.retriever import Retriever
from ai_docgen.rag.store import VectorStore

router = APIRouter()


def _get_retriever(cfg) -> Retriever:
    embedder = get_embedder(cfg.rag.embedding.provider, cfg.rag.embedding.model)
    store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
    return Retriever(
        embedder=embedder,
        store=store,
        top_k=cfg.rag.retriever.top_k,
        score_threshold=cfg.rag.retriever.score_threshold,
    )


@router.post("/knowledge/ingest", response_model=IngestResponse)
async def ingest_source(req: IngestRequest):
    """Ingest a data source into the knowledge base."""
    cfg = load_config()
    source_config = KnowledgeSourceConfig(
        name=req.source,
        type=req.type,
        path=req.source if req.type == "local" else None,
        url=req.source if req.type in ("git", "confluence") else None,
        spaces=req.spaces,
        token_env=req.token_env,
    )

    try:
        retriever = _get_retriever(cfg)
        total = ingest_and_store(source_config, retriever, category=req.category)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {e}")

    return IngestResponse(
        status="completed",
        chunks_ingested=total,
        total_in_store=retriever._store.count,
    )


@router.get("/knowledge/sources", response_model=list[KnowledgeSourceInfo])
async def list_sources():
    """List configured knowledge sources."""
    cfg = load_config()
    return [
        KnowledgeSourceInfo(
            name=s.name,
            type=s.type,
            path=s.path,
            url=s.url,
        )
        for s in cfg.knowledge_sources
    ]


@router.get("/knowledge/stats")
async def knowledge_stats():
    """Get knowledge base statistics."""
    cfg = load_config()
    try:
        store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
        categories = store.get_categories()
        return {"total_chunks": store.count, "collection": cfg.rag.vector_store.collection, "categories": categories}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/knowledge/{source_name}")
async def delete_source(source_name: str):
    """Delete all chunks from a specific source."""
    cfg = load_config()
    try:
        store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
        store.delete_by_source(source_name)
        return {"status": "deleted", "source": source_name, "remaining": store.count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/knowledge/categories", response_model=list[KnowledgeCategoryInfo])
async def list_categories():
    """List all knowledge base categories."""
    cfg = load_config()
    try:
        store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
        categories = store.get_categories()
        return [KnowledgeCategoryInfo(name=c) for c in categories]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/knowledge/categories/{category_name}")
async def delete_category(category_name: str):
    """Delete all chunks in a category."""
    cfg = load_config()
    try:
        store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
        store.delete_by_category(category_name)
        return {"status": "deleted", "category": category_name, "remaining": store.count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
