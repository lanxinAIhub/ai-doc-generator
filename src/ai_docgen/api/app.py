"""FastAPI application factory."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from ai_docgen.config import load_config
from ai_docgen.api.routes.generate import router as generate_router
from ai_docgen.api.routes.documents import router as documents_router
from ai_docgen.api.routes.knowledge import router as knowledge_router
from ai_docgen.api.routes.config import router as config_router
from ai_docgen.api.routes.prompts import router as prompts_router
from ai_docgen.api.routes.workflows import router as workflows_router
from ai_docgen.api.routes.projects import router as projects_router


def create_app() -> FastAPI:
    cfg = load_config()
    app = FastAPI(
        title="AI Doc Generator",
        description="AI Agent 系统 — 从一句模糊想法自动生成结构化产品与技术文档",
        version="0.1.0",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.api.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # API routes (all under /api prefix)
    app.include_router(generate_router, prefix="/api", tags=["generation"])
    app.include_router(documents_router, prefix="/api", tags=["documents"])
    app.include_router(knowledge_router, prefix="/api", tags=["knowledge"])
    app.include_router(config_router, prefix="/api", tags=["config"])
    app.include_router(prompts_router, prefix="/api", tags=["prompts"])
    app.include_router(workflows_router, prefix="/api", tags=["workflows"])
    app.include_router(projects_router, prefix="/api", tags=["projects"])

    @app.get("/api/health")
    async def health():
        return {"status": "ok", "version": "0.1.0"}

    # Serve frontend static files in production
    webui_dir = Path(__file__).resolve().parents[3] / "webui" / "dist"
    if webui_dir.is_dir():
        app.mount("/", StaticFiles(directory=str(webui_dir), html=True), name="webui")

    return app


app = create_app()
