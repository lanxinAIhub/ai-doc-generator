"""Tests for output renderers and exporters."""

import tempfile
from pathlib import Path

from ai_docgen.agents.base import AgentContext
from ai_docgen.agents.orchestrator import PipelineResult
from ai_docgen.output.renderer import render_all, render_combined


def _make_result() -> PipelineResult:
    ctx = AgentContext(idea="Build a chat app")
    return PipelineResult(
        success=True,
        context=ctx,
        outputs={
            "requirement_analyzer": "## Requirements\n- Feature A",
            "research_agent": "## Research\n- Tech stack: Python",
            "prd_generator": "# PRD\n## Summary\nA chat app",
            "tech_design_agent": "# Tech Design\n## Architecture\nMicroservices",
            "docs_agent": "# API Docs\n## Endpoints\n---===SEPARATOR===---\n# Deployment\nSteps\n---===SEPARATOR===---\n# Tests\nScenarios",
        },
    )


def test_render_all_creates_files(tmp_path):
    result = _make_result()
    files = render_all(result, output_dir=str(tmp_path), language="en")
    assert len(files) >= 6  # 5 docs + combined
    # Path: {idea_slug}_task/{date}/default/{time}_{filename}
    idea_dir = next(d for d in tmp_path.iterdir())          # e.g. Build_a_chat_task
    date_dir = next(d for d in idea_dir.iterdir())          # e.g. 2026-04-11
    model_dir = next(d for d in date_dir.iterdir())        # e.g. default
    filenames = {f.name for f in model_dir.iterdir()}
    assert any("01_user_requirement_specification" in f for f in filenames)
    assert any("02_product_requirement_document" in f for f in filenames)
    assert any("full_document" in f for f in filenames)


def test_render_all_chinese_filenames(tmp_path):
    result = _make_result()
    files = render_all(result, output_dir=str(tmp_path), language="zh")
    assert len(files) >= 6
    idea_dir = next(d for d in tmp_path.iterdir())
    date_dir = next(d for d in idea_dir.iterdir())
    model_dir = next(d for d in date_dir.iterdir())
    filenames = {f.name for f in model_dir.iterdir()}
    assert any("01_" in f and "用户需求说明" in f for f in filenames)
    assert any("02_" in f and "产品需求文档" in f for f in filenames)
    assert any("完整文档" in f for f in filenames)


def test_render_combined_includes_all_sections():
    result = _make_result()
    combined = render_combined(result, language="en")
    assert "Requirements" in combined
    assert "Research" in combined
    assert "PRD" in combined
    assert "Tech Design" in combined
    assert "API Docs" in combined


def test_render_combined_chinese():
    result = _make_result()
    combined = render_combined(result, language="zh")
    assert "完整项目文档" in combined


def test_render_html():
    from ai_docgen.output.html_exporter import markdown_to_html
    html = markdown_to_html("# Hello\nWorld", title="Test")
    assert "<h1" in html and "Hello</h1>" in html
    assert "<title>Test</title>" in html
    assert "World" in html
