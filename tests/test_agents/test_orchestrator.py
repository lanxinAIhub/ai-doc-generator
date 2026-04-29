"""Tests for the agent pipeline with mocked LLM."""

from unittest.mock import MagicMock

from ai_docgen.agents.base import AgentContext
from ai_docgen.agents.orchestrator import Orchestrator, PipelineResult
from ai_docgen.llm.base import Message


class MockLLM:
    """Mock LLM that returns predefined responses."""
    provider = "mock"
    model = "mock-model"

    def __init__(self):
        self.calls = []

    def complete(self, messages: list[Message], **kwargs) -> str:
        self.calls.append(messages)
        # Return a structured response based on the system prompt
        system = messages[0].content if messages else ""
        # RequirementAnalyzer: "项目管理师" + "业务分析师" (not "产品经理")
        if ("project manager" in system.lower() and "business analyst" in system.lower()) or \
           ("项目管理师" in system and "业务分析师" in system):
            return "## Problem Statement\nTest problem\n## Target Users\n- User A"
        # ResearchAgent: "系统分析师" or "功能设计专家" (also has 产品经理/产品需求文档)
        elif "系统分析师" in system or "功能设计专家" in system:
            return "## Technology Stack\n- Backend: Python/FastAPI"
        # PRDGenerator: "产品经理" + "产品需求文档" but NOT "系统分析师"
        elif "产品经理" in system and "产品需求文档" in system and "系统分析师" not in system:
            return "# PRD\n## Executive Summary\nTest summary"
        # TechDesignAgent: "软件架构师"
        elif "软件架构师" in system:
            return "# Technical Design\n## System Architecture\nMermaid diagram"
        # DocsAgent: "技术开发工程师"
        elif "技术开发工程师" in system:
            return "# API Docs\n## Endpoints\nGET /api/test"
        return "Mock response"

    def stream(self, messages: list[Message], **kwargs):
        yield "Mock stream"


def test_orchestrator_runs_all_agents():
    llm = MockLLM()
    orchestrator = Orchestrator(llm=llm)
    result = orchestrator.run("Build a chat app")

    assert result.success
    assert len(result.outputs) == 5
    assert "requirement_analyzer" in result.outputs
    assert "research_agent" in result.outputs
    assert "prd_generator" in result.outputs
    assert "tech_design_agent" in result.outputs
    assert "docs_agent" in result.outputs


def test_orchestrator_context_passing():
    llm = MockLLM()
    orchestrator = Orchestrator(llm=llm)
    result = orchestrator.run("Build a todo app")

    assert result.context.idea == "Build a todo app"
    assert "Problem Statement" in result.outputs["requirement_analyzer"]
    assert "Technology Stack" in result.outputs["research_agent"]


def test_orchestrator_progress_callback():
    llm = MockLLM()
    orchestrator = Orchestrator(llm=llm)
    progress_calls = []

    def on_progress(name: str, step: int, total: int):
        progress_calls.append((name, step, total))

    result = orchestrator.run("Test", progress_callback=on_progress)

    assert len(progress_calls) == 5
    assert progress_calls[0][1] == 1  # step 1
    assert progress_calls[4][1] == 5  # step 5


def test_orchestrator_handles_llm_error():
    class FailingLLM:
        provider = "mock"
        model = "mock"

        def complete(self, messages, **kwargs):
            raise ConnectionError("LLM unavailable")

        def stream(self, messages, **kwargs):
            yield ""

    llm = FailingLLM()
    orchestrator = Orchestrator(llm=llm)
    result = orchestrator.run("Test idea", max_retries=0)

    assert not result.success
    assert len(result.errors) == 5  # All agents fail


def test_orchestrator_partial_failure():
    """First 2 agents succeed, then LLM fails."""
    class PartialFailingLLM:
        provider = "mock"
        model = "mock"
        call_count = 0

        def complete(self, messages, **kwargs):
            self.call_count += 1
            if self.call_count <= 2:
                return "Success response"
            raise RuntimeError("Temporary failure")

        def stream(self, messages, **kwargs):
            yield ""

    llm = PartialFailingLLM()
    orchestrator = Orchestrator(llm=llm)
    result = orchestrator.run("Test", max_retries=0)

    assert not result.success
    assert result.outputs["requirement_analyzer"] == "Success response"
    assert result.outputs["research_agent"] == "Success response"
    assert "failed" in result.outputs["prd_generator"].lower()
