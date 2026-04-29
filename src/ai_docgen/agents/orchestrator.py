"""Pipeline orchestrator — runs agents sequentially and collects outputs."""

from __future__ import annotations

import traceback
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable

from ai_docgen.agents.base import AgentContext
from ai_docgen.agents.requirement_analyzer import RequirementAnalyzer
from ai_docgen.agents.research_agent import ResearchAgent
from ai_docgen.agents.prd_generator import PRDGenerator
from ai_docgen.agents.tech_design_agent import TechDesignAgent
from ai_docgen.agents.docs_agent import DocsAgent
from ai_docgen.llm.base import LLMClient
from ai_docgen.rag.retriever import Retriever

# Document key to label mapping
DOC_SHORT_LABELS: dict[str, str] = {
    "requirement_analyzer": "URS",
    "prd_generator": "PRD",
    "research_agent": "FSD",
    "tech_design_agent": "HLD",
    "docs_agent": "LLD",
}

if TYPE_CHECKING:
    from ai_docgen.prompts.manager import PromptManager


@dataclass
class PipelineResult:
    """Result of running the full agent pipeline."""
    success: bool = True
    context: AgentContext = field(default_factory=AgentContext)
    outputs: dict[str, str] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


# Agent dependency chain: each agent's output key and the key it reads from
_AGENT_CHAIN: list[tuple[str, str]] = [
    ("requirement_analyzer", "urs"),    # Agent 1: writes urs
    ("prd_generator",        "prd"),    # Agent 2: writes prd (reads urs)
    ("research_agent",       "fsd"),    # Agent 3: writes fsd (reads urs, prd)
    ("tech_design_agent",    "hld"),    # Agent 4: writes hld (reads urs, prd, fsd)
    ("docs_agent",           "lld"),    # Agent 5: writes lld (reads urs, prd, fsd, hld)
]

# Map doc field name -> agent name (for looking up previous_docs by agent name)
_DOC_TO_AGENT: dict[str, str] = {doc_key: agent_name for agent_name, doc_key in _AGENT_CHAIN}
_AGENT_TO_DOC: dict[str, str] = {agent_name: doc_key for agent_name, doc_key in _AGENT_CHAIN}


class Orchestrator:
    """Runs the multi-agent pipeline sequentially."""

    def __init__(self, llm: LLMClient, retriever: Retriever | None = None,
                 prompt_manager: PromptManager | None = None):
        self.llm = llm
        self.retriever = retriever
        self.agents = [
            ("requirement_analyzer", RequirementAnalyzer(llm, prompt_manager=prompt_manager)),
            ("research_agent", ResearchAgent(llm, retriever, prompt_manager=prompt_manager)),
            ("prd_generator", PRDGenerator(llm, prompt_manager=prompt_manager)),
            ("tech_design_agent", TechDesignAgent(llm, prompt_manager=prompt_manager)),
            ("docs_agent", DocsAgent(llm, prompt_manager=prompt_manager)),
        ]

    def run(
        self,
        idea: str,
        progress_callback: Callable[[str, int, int], None] | None = None,
        max_retries: int = 2,
        language: str = "zh",
        project_summary: str = "",
        project_name: str = "",
    ) -> PipelineResult:
        """Execute the full pipeline on a product idea.

        Args:
            idea: The user's product idea (can be vague).
            progress_callback: Called with (agent_name, step_number, total_steps).
            max_retries: Retry attempts per agent on failure.
            language: Output language ("zh" for Chinese, "en" for English).
            project_summary: README.md content for project context.
            project_name: Project name for display in prompts.

        Returns:
            PipelineResult with all outputs.
        """
        context = AgentContext(idea=idea, language=language, project_summary=project_summary, project_name=project_name)
        return self._run_agents(context, progress_callback, max_retries)

    def run_full_with_history(
        self,
        idea: str,
        previous_docs: dict[str, str],
        progress_callback: Callable[[str, int, int], None] | None = None,
        max_retries: int = 2,
        language: str = "zh",
        project_summary: str = "",
        project_name: str = "",
    ) -> PipelineResult:
        """Run all 5 agents, injecting previous version docs as reference context."""
        context = AgentContext(
            idea=idea, language=language,
            previous_docs=previous_docs,
            project_summary=project_summary,
            project_name=project_name,
        )
        return self._run_agents(context, progress_callback, max_retries)

    def run_incremental(
        self,
        idea: str,
        existing_docs: dict[str, str],
        progress_callback: Callable[[str, int, int], None] | None = None,
        max_retries: int = 2,
        language: str = "zh",
        project_summary: str = "",
        project_name: str = "",
    ) -> PipelineResult:
        """Run only agents whose outputs are missing from existing_docs.

        The new idea is provided as incremental_idea so agents can incorporate it.
        Existing docs are pre-loaded into the context and skipped agents' outputs
        are set from existing_docs.
        """
        context = AgentContext(
            idea=idea,
            language=language,
            incremental_idea=idea,
            urs=existing_docs.get(_DOC_TO_AGENT["urs"], ""),
            prd=existing_docs.get(_DOC_TO_AGENT["prd"], ""),
            fsd=existing_docs.get(_DOC_TO_AGENT["fsd"], ""),
            hld=existing_docs.get(_DOC_TO_AGENT["hld"], ""),
            lld=existing_docs.get(_DOC_TO_AGENT["lld"], ""),
            project_summary=project_summary,
            project_name=project_name,
        )

        # Determine which agents to skip: skip if the agent's output doc already
        # exists AND all upstream agents' outputs also exist (either from existing
        # docs or from a just-executed agent).
        result = PipelineResult(context=context)
        total = len(self.agents)

        # Build a set of doc keys that are "satisfied" (already present and non-empty)
        # existing_docs is keyed by agent_name, so convert via _DOC_TO_AGENT
        satisfied: set[str] = set()
        for agent_name, doc_key in _AGENT_CHAIN:
            content = existing_docs.get(agent_name, "")
            if content and not content.startswith("<!-- Generation failed"):
                satisfied.add(doc_key)

        # In incremental mode, always re-run requirement_analyzer to process new idea,
        # even if URS already exists (incremental_idea carries the new/changed requirements)
        # Other agents only run if their upstream docs are not satisfied
        first_agent = True
        for i, (name, agent) in enumerate(self.agents, 1):
            if progress_callback:
                progress_callback(name, i, total)

            doc_key = _AGENT_TO_DOC[name]

            # Always run requirement_analyzer (first agent) to process new incremental_idea
            # Skip other agents only if their output doc already exists in satisfied set
            if not first_agent and doc_key in satisfied:
                # Already have this document — copy from existing (keyed by agent_name)
                result.outputs[name] = existing_docs.get(name, "")
                continue
            first_agent = False

            # Run the agent
            last_error = None
            for attempt in range(max_retries + 1):
                try:
                    output = agent.run(context)
                    result.outputs[name] = output
                    satisfied.add(doc_key)
                    break
                except Exception as e:
                    last_error = e
                    if attempt < max_retries:
                        continue
            else:
                result.success = False
                error_msg = f"Agent '{name}' failed after {max_retries + 1} attempts: {last_error}"
                result.errors.append(error_msg)
                result.outputs[name] = f"<!-- Generation failed: {error_msg} -->"

        return result

    # ── internal ───────────────────────────────────────────────────────

    def _run_agents(
        self,
        context: AgentContext,
        progress_callback: Callable[[str, int, int], None] | None = None,
        max_retries: int = 2,
    ) -> PipelineResult:
        """Core agent execution loop shared by run() and run_full_with_history()."""
        result = PipelineResult(context=context)
        total = len(self.agents)

        for i, (name, agent) in enumerate(self.agents, 1):
            if progress_callback:
                progress_callback(name, i, total)

            last_error = None
            for attempt in range(max_retries + 1):
                try:
                    output = agent.run(context)
                    result.outputs[name] = output
                    break
                except Exception as e:
                    last_error = e
                    if attempt < max_retries:
                        continue
            else:
                result.success = False
                error_msg = f"Agent '{name}' failed after {max_retries + 1} attempts: {last_error}"
                result.errors.append(error_msg)
                result.outputs[name] = f"<!-- Generation failed: {error_msg} -->"

        return result


def auto_save_to_kb(
    retriever: Retriever,
    outputs: dict[str, str],
    category: str,
    version: int,
) -> None:
    """Chunk and ingest pipeline outputs into the project's knowledge base.

    This creates the "project memory" that enables future iterations to
    reference previously generated documents.
    """
    from ai_docgen.rag.chunker import chunk_text

    for agent_name, content in outputs.items():
        if not content or content.startswith("<!-- Generation failed"):
            continue
        label = DOC_SHORT_LABELS.get(agent_name, agent_name)
        chunks = chunk_text(
            content,
            metadata={
                "source": f"project_auto_v{version}",
                "title": f"{label} V{version}",
                "category": category,
                "doc_type": agent_name,
                "version": version,
            },
        )
        retriever.ingest(chunks)
