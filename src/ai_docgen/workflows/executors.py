"""Node executors for workflow execution."""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Callable

from ai_docgen.agents.base import AgentContext
from ai_docgen.llm.base import LLMClient, Message, system_message, user_message
from ai_docgen.prompts.manager import PromptManager
from ai_docgen.workflows.models import WorkflowNode

if TYPE_CHECKING:
    from ai_docgen.rag.retriever import Retriever

logger = logging.getLogger(__name__)


class WorkflowNodeExecutor(ABC):
    """Abstract base class for workflow node executors."""

    def __init__(self, node: WorkflowNode):
        self.node = node

    @abstractmethod
    def execute(
        self,
        context: AgentContext,
        inputs: dict[str, str],
        llm_factory: Callable[[str | None, str | None], LLMClient],
        prompt_manager: PromptManager | None,
        retriever: Retriever | None,
        max_retries: int,
    ) -> str:
        """Execute the node and return output text."""
        pass

    def _get_llm(self, llm_factory: Callable, provider: str | None, model: str | None) -> LLMClient:
        """Get LLM client from factory."""
        return llm_factory(provider or None, model or None)


class LegacyAgentExecutor(WorkflowNodeExecutor):
    """Executor that wraps an existing legacy agent class."""

    def __init__(self, node: WorkflowNode, agent_class: type):
        super().__init__(node)
        self.agent_class = agent_class

    def execute(
        self,
        context: AgentContext,
        inputs: dict[str, str],
        llm_factory: Callable[[str | None, str | None], LLMClient],
        prompt_manager: PromptManager | None,
        retriever: Retriever | None,
        max_retries: int,
    ) -> str:
        # Merge inputs into context
        for field_name, value in inputs.items():
            context.set_output(field_name, value)

        # If RAG is enabled and we have a retriever, retrieve context
        rag_context = ""
        if self.node.rag_enabled and retriever:
            query = context.idea
            if inputs:
                query += " " + list(inputs.values())[0][:500]
            rag_context = retriever.retrieve_as_context(query)
            context.rag_context = rag_context

        # Create agent instance
        # Use node-level LLM override if specified
        llm = self._get_llm(llm_factory, self.node.llm_provider, self.node.llm_model)

        agent = self.agent_class(
            llm=llm,
            retriever=retriever if self.node.rag_enabled else None,
            prompt_manager=prompt_manager,
        )

        # Execute the agent
        return agent.run(context)


class ConfigurableExecutor(WorkflowNodeExecutor):
    """Executor for configurable nodes (no custom code required)."""

    def execute(
        self,
        context: AgentContext,
        inputs: dict[str, str],
        llm_factory: Callable[[str | None, str | None], LLMClient],
        prompt_manager: PromptManager | None,
        retriever: Retriever | None,
        max_retries: int,
    ) -> str:
        # If RAG is enabled and we have a retriever, retrieve context
        rag_context = ""
        if self.node.rag_enabled and retriever:
            query = context.idea
            if inputs:
                query += " " + list(inputs.values())[0][:500]
            rag_context = retriever.retrieve_as_context(query)

        # Get LLM client with optional override
        llm = self._get_llm(llm_factory, self.node.llm_provider, self.node.llm_model)

        # Build system prompt
        system_prompt = self._get_system_prompt(context, prompt_manager)

        # Build user prompt
        user_prompt = self._build_user_prompt(context, inputs, rag_context)

        # Build messages
        messages = [
            system_message(system_prompt),
            user_message(user_prompt),
        ]

        # Execute with retries
        last_error = None
        for attempt in range(max_retries + 1):
            try:
                return llm.complete(messages)
            except Exception as e:
                last_error = e
                logger.warning(
                    "LLM call failed for node %s (attempt %d/%d): %s",
                    self.node.id, attempt + 1, max_retries + 1, e
                )
                continue

        raise last_error or RuntimeError(f"Failed to execute node {self.node.id}")

    def _get_system_prompt(self, context: AgentContext, prompt_manager: PromptManager | None) -> str:
        """Get system prompt for the node."""
        from datetime import date

        if self.node.prompt_template and prompt_manager:
            try:
                tpl = prompt_manager.resolve_template(
                    self.node.prompt_template,
                    "default",
                    language=context.language,
                )
                if tpl and tpl.template_text:
                    variables = self._build_template_variables(context)
                    return prompt_manager.render(tpl, variables)
            except Exception as e:
                logger.warning("Failed to load prompt template %s: %s", self.node.prompt_template, e)

        # Default system prompt
        return f"你是一个有帮助的AI助手，负责生成{self.node.name}文档。"

    def _build_template_variables(self, context: AgentContext) -> dict[str, Any]:
        """Build template variables from context."""
        from datetime import date
        return {
            "date": date.today().isoformat(),
            "project_name": context.project_name or (context.idea[:50] if context.idea else "项目"),
            "idea": context.idea,
            "language": context.language,
            "urs": context.urs,
            "prd": context.prd,
            "fsd": context.fsd,
            "hld": context.hld,
            "lld": context.lld,
            "rag_context": context.rag_context,
            "incremental_idea": context.incremental_idea,
            "previous_docs": context.previous_docs,
            "project_summary": context.project_summary,
            "node_name": self.node.name,
            "node_description": self.node.description,
        }

    def _build_user_prompt(self, context: AgentContext, inputs: dict[str, str], rag_context: str) -> str:
        """Build user prompt for the node."""
        parts = []

        if context.idea:
            parts.append(f"产品想法: {context.idea}")

        for field_name, content in inputs.items():
            if content:
                parts.append(f"\n--- {field_name} ---\n{content[:3000]}")

        if rag_context:
            parts.append(f"\n--- 知识库参考资料 ---\n{rag_context[:2000]}")

        if self.node.description:
            parts.append(f"\n--- 文档要求 ---\n{self.node.description}")

        return "\n\n".join(parts)


def get_executor(node: WorkflowNode) -> WorkflowNodeExecutor:
    """Get an executor for a workflow node.

    Priority:
    1. Legacy agent class (if agent_type maps to a known agent)
    2. Configurable executor (for base/custom nodes)
    """
    from ai_docgen.workflows.plugins import get_agent_class

    # Try to get a registered agent class
    agent_class = get_agent_class(node.agent_type)
    if agent_class:
        return LegacyAgentExecutor(node, agent_class)

    # Fall back to configurable executor
    return ConfigurableExecutor(node)
