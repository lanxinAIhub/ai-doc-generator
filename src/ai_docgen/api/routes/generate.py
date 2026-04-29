"""Generate endpoint — triggers the document generation pipeline."""

from __future__ import annotations

import logging
from fastapi import APIRouter

from ai_docgen.api.schemas import GenerateRequest, GenerateResponse, TaskStatusResponse
from ai_docgen.agents.orchestrator import Orchestrator
from ai_docgen.config import load_config
from ai_docgen.llm.factory import get_llm_client
from ai_docgen.output.renderer import render_all
from ai_docgen.prompts.manager import PromptManager
from ai_docgen.task_manager import get_task_manager

router = APIRouter()


@router.post("/generate", response_model=GenerateResponse)
async def start_generation(req: GenerateRequest):
    """Start document generation from a product idea."""
    cfg = load_config(overrides=req.config_overrides)
    manager = get_task_manager()
    task = manager.create_task(output_dir=cfg.output.output_dir)

    def run_pipeline(t):
        client = get_llm_client(cfg.llm)

        # Build retriever if knowledge sources configured and RAG not explicitly disabled
        retriever = None
        if req.knowledge_category != "" and cfg.knowledge_sources:
            try:
                from ai_docgen.rag.embedder import get_embedder
                from ai_docgen.rag.store import VectorStore
                from ai_docgen.rag.retriever import Retriever
                embedder = get_embedder(cfg.rag.embedding.provider, cfg.rag.embedding.model)
                store = VectorStore(cfg.rag.vector_store.path, cfg.rag.vector_store.collection)
                retriever = Retriever(embedder=embedder, store=store,
                                      top_k=cfg.rag.retriever.top_k,
                                      score_threshold=cfg.rag.retriever.score_threshold,
                                      category=req.knowledge_category)
            except Exception as exc:
                logging.warning(f"Failed to build retriever for generation: {exc}")

        orchestrator = Orchestrator(llm=client, retriever=retriever,
                                      prompt_manager=PromptManager(
                                          cfg.prompts.templates_dir,
                                          cache_enabled=cfg.prompts.cache.enabled,
                                      ) if cfg.prompts else None)

        def on_progress(name, step, total):
            manager.update_progress(t.id, name, step, total)

        result = orchestrator.run(idea=req.idea, progress_callback=on_progress, language=req.language)
        files = render_all(result, output_dir=t.output_dir, language=req.language,
                          task_id=t.id, model_name=cfg.llm.model)

        return {
            "files": {k: str(v) for k, v in files.items()},
            "success": result.success,
            "errors": result.errors,
        }

    manager.run_pipeline(task.id, run_pipeline)

    return GenerateResponse(
        task_id=task.id,
        status="running",
        message=f"Pipeline started. Poll /tasks/{task.id} for status.",
    )


@router.get("/tasks/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """Get the status of a generation task."""
    manager = get_task_manager()
    task = manager.get_task(task_id)
    if not task:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")
    return TaskStatusResponse(
        task_id=task.id,
        status=task.status.value,
        progress=task.progress,
        step=task.step,
        total_steps=task.total_steps,
        error=task.error,
        created_at=task.created_at,
        project_id=task.project_id,
        project_name=task.project_name,
        version=task.version,
        model=task.model,
    )


@router.get("/tasks")
async def list_all_tasks():
    """List all generation tasks."""
    manager = get_task_manager()
    tasks = manager.list_tasks()
    return {"tasks": [
        TaskStatusResponse(
            task_id=t.id,
            status=t.status.value,
            progress=t.progress,
            step=t.step,
            total_steps=t.total_steps,
            error=t.error,
            created_at=t.created_at,
            project_id=t.project_id,
            project_name=t.project_name,
            version=t.version,
            model=t.model,
        ) for t in tasks
    ]}
