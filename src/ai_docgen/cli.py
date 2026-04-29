"""CLI interface for AI Doc Generator."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn

from ai_docgen.config import load_config
from ai_docgen.llm.base import Message, assistant_message, system_message, user_message
from ai_docgen.llm.factory import get_llm_client
from ai_docgen.output.renderer import render_all
from ai_docgen.prompts.manager import PromptManager

app = typer.Typer(
    name="ai-docgen",
    help="AI Agent 文档自动生成系统 — 从一句模糊想法产出结构化产品与技术文档",
)
console = Console()


@app.command()
def generate(
    idea: str = typer.Argument(..., help="你的产品想法，可以是一句话的模糊描述"),
    config: Path | None = typer.Option(None, "--config", "-c", help="自定义配置文件路径"),
    provider: str | None = typer.Option(None, "--provider", "-p", help="LLM 提供商: openai/anthropic/ollama"),
    model: str | None = typer.Option(None, "--model", "-m", help="模型名称"),
    output_fmt: str | None = typer.Option(None, "--format", "-f", help="输出格式: markdown/pdf/html/all"),
    output: Path | None = typer.Option(None, "--output", "-o", help="输出目录"),
    category: str | None = typer.Option(None, "--category", "-k", help="知识库分类名称（不指定则不使用知识库）"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="显示详细输出"),
):
    """从一句模糊想法自动生成完整的产品与技术文档。"""
    overrides = {}
    if provider:
        overrides["llm"] = {"provider": provider}
    if model:
        overrides.setdefault("llm", {})["model"] = model
    if output_fmt:
        overrides["output"] = {"format": output_fmt}
    if output:
        overrides.setdefault("output", {})["output_dir"] = str(output)

    cfg = load_config(config_path=config, overrides=overrides or None)

    console.print(f"\n[bold blue]IDEA:[/] {idea}\n")
    console.print(f"[dim]LLM: {cfg.llm.provider} / {cfg.llm.model}[/dim]\n")

    client = get_llm_client(cfg.llm)

    # Build retriever if knowledge sources exist and a category is specified
    retriever = None
    if category and cfg.knowledge_sources:
        try:
            from ai_docgen.rag.embedder import get_embedder
            from ai_docgen.rag.store import VectorStore
            from ai_docgen.rag.retriever import Retriever

            embedder = get_embedder(
                provider=cfg.rag.embedding.provider,
                model=cfg.rag.embedding.model,
            )
            store = VectorStore(
                path=cfg.rag.vector_store.path,
                collection=cfg.rag.vector_store.collection,
            )
            retriever = Retriever(
                embedder=embedder,
                store=store,
                top_k=cfg.rag.retriever.top_k,
                score_threshold=cfg.rag.retriever.score_threshold,
                category=category,
            )
            console.print("[dim]RAG knowledge base connected.[/dim]\n")
        except Exception as e:
            console.print(f"[yellow]Warning: Could not connect RAG: {e}[/yellow]\n")

    # Run the pipeline
    from ai_docgen.agents.orchestrator import Orchestrator
    prompt_manager = PromptManager(cfg.prompts.templates_dir, cache_enabled=cfg.prompts.cache.enabled)
    orchestrator = Orchestrator(llm=client, retriever=retriever, prompt_manager=prompt_manager)

    agent_names = [
        "requirement_analyzer",
        "research_agent",
        "prd_generator",
        "tech_design_agent",
        "docs_agent",
    ]
    agent_display = {
        "requirement_analyzer": "需求分析",
        "research_agent": "技术调研",
        "prd_generator": "PRD 生成",
        "tech_design_agent": "技术设计",
        "docs_agent": "文档生成",
    }

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console,
    ) as progress:
        def on_progress(name: str, step: int, total: int):
            display = agent_display.get(name, name)
            progress.update(task_id, description=f"[{step}/{total}] {display}...")

        task_id = progress.add_task("启动流水线...", total=len(agent_names))

        result = orchestrator.run(
            idea=idea,
            progress_callback=on_progress,
        )

        progress.update(task_id, completed=len(agent_names))

    if not result.success:
        console.print(f"\n[bold red]部分步骤失败:[/]")
        for err in result.errors:
            console.print(f"  [red]•[/] {err}")

    # Render outputs
    fmt = cfg.output.format
    out_dir = cfg.output.output_dir
    files = render_all(result, output_dir=out_dir)

    console.print(f"\n[bold green]文档生成完成![/]")
    console.print(f"[dim]输出目录: {Path(out_dir).resolve()}[/dim]\n")

    for name, path in files.items():
        console.print(f"  [green]•[/] {path.name}")

    # Export to other formats
    if fmt in ("html", "all"):
        try:
            from ai_docgen.output.html_exporter import export_html
            full_md = files.get("full_document")
            if full_md:
                html_path = Path(out_dir) / "full_document.html"
                export_html(full_md, html_path, title=f"AI DocGen — {idea[:50]}")
                console.print(f"  [green]•[/] {html_path.name} (HTML)")
        except Exception as e:
            console.print(f"  [yellow]HTML export failed: {e}[/yellow]")

    if fmt in ("pdf", "all"):
        try:
            from ai_docgen.output.pdf_exporter import export_pdf
            full_md = files.get("full_document")
            if full_md:
                pdf_path = Path(out_dir) / "full_document.pdf"
                export_pdf(full_md, pdf_path, title=f"AI DocGen — {idea[:50]}")
                console.print(f"  [green]•[/] {pdf_path.name} (PDF)")
        except Exception as e:
            console.print(f"  [yellow]PDF export failed: {e}[/yellow]")


@app.command()
def ingest(
    source: str = typer.Option(..., "--source", "-s", help="数据源路径或 URL"),
    source_type: str = typer.Option("local", "--type", "-t", help="数据源类型: local/git/confluence/notion/feishu"),
    category: str = typer.Option("default", "--category", "-k", help="知识库分类/项目名称"),
    config: Path | None = typer.Option(None, "--config", "-c", help="自定义配置文件路径"),
):
    """导入文档到 RAG 知识库。"""
    from ai_docgen.config import KnowledgeSourceConfig
    from ai_docgen.rag.embedder import get_embedder
    from ai_docgen.rag.store import VectorStore
    from ai_docgen.rag.retriever import Retriever
    from ai_docgen.rag.ingestors import ingest_and_store

    cfg = load_config(config_path=config)

    source_config = KnowledgeSourceConfig(
        name=source,
        type=source_type,
        path=source if source_type == "local" else None,
        url=source if source_type in ("git", "confluence") else None,
    )

    embedder = get_embedder(
        provider=cfg.rag.embedding.provider,
        model=cfg.rag.embedding.model,
    )
    store = VectorStore(
        path=cfg.rag.vector_store.path,
        collection=cfg.rag.vector_store.collection,
    )
    retriever = Retriever(
        embedder=embedder,
        store=store,
        top_k=cfg.rag.retriever.top_k,
        score_threshold=cfg.rag.retriever.score_threshold,
    )

    console.print(f"\n[bold]Importing from {source_type}: {source}[/bold]\n")

    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as progress:
        progress.add_task("Ingesting...", total=None)
        total = ingest_and_store(source_config, retriever, category=category)

    console.print(f"\n[green]Ingested {total} chunks. Total in store: {store.count}[/green]")


@app.command()
def chat(
    provider: str | None = typer.Option(None, "--provider", "-p"),
    model: str | None = typer.Option(None, "--model", "-m"),
    config: Path | None = typer.Option(None, "--config", "-c"),
):
    """与 LLM 进行交互式对话（用于调试和验证连接）。"""
    overrides = {}
    if provider:
        overrides["llm"] = {"provider": provider}
    if model:
        overrides.setdefault("llm", {})["model"] = model

    cfg = load_config(config_path=config, overrides=overrides or None)
    client = get_llm_client(cfg.llm)

    console.print(f"[dim]Chat mode — {cfg.llm.provider} / {cfg.llm.model}. Type 'quit' to exit.[/dim]\n")

    history: list[Message] = [
        system_message("You are a helpful AI assistant.")
    ]

    while True:
        try:
            user_input = typer.prompt("You")
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.strip().lower() in ("quit", "exit", "q"):
            break

        history.append(user_message(user_input))
        console.print("\n[dim]AI:[/dim] ", end="")
        try:
            response = client.complete(history)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            continue
        console.print(response + "\n")
        history.append(assistant_message(response))


@app.command()
def info():
    """显示系统配置信息。"""
    cfg = load_config()
    info_dict = {
        "llm_provider": cfg.llm.provider,
        "llm_model": cfg.llm.model,
        "rag_embedding": cfg.rag.embedding.provider,
        "rag_store": cfg.rag.vector_store.path,
        "output_format": cfg.output.format,
        "output_dir": cfg.output.output_dir,
        "knowledge_sources": len(cfg.knowledge_sources),
    }
    console.print_json(json.dumps(info_dict, indent=2))


if __name__ == "__main__":
    app()
