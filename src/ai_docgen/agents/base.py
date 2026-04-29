"""Base agent with common prompt/LLM logic."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date
from typing import TYPE_CHECKING, Any

from ai_docgen.llm.base import LLMClient, Message, system_message, user_message

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from ai_docgen.prompts.manager import PromptManager


@dataclass
class AgentContext:
    """Shared context passed between agents in the pipeline."""
    idea: str = ""
    requirements: dict[str, Any] = field(default_factory=dict)
    research: dict[str, Any] = field(default_factory=dict)
    urs: str = ""
    prd: str = ""
    fsd: str = ""
    hld: str = ""
    lld: str = ""
    rag_context: str = ""
    language: str = "zh"  # "zh" for Chinese, "en" for English
    incremental_idea: str = ""                                  # supplementary idea for incremental mode
    previous_docs: dict[str, str] = field(default_factory=dict) # agent_name -> content from prior version
    project_summary: str = ""                                   # README.md content for project context
    project_name: str = ""                                      # project name for display in prompts
    # Dynamic output fields for custom workflow nodes
    dynamic_outputs: dict[str, str] = field(default_factory=dict)

    def get_output(self, field_name: str) -> str:
        """Get output field value, supporting dynamic fields."""
        if hasattr(self, field_name):
            return getattr(self, field_name)
        return self.dynamic_outputs.get(field_name, "")

    def set_output(self, field_name: str, value: str) -> None:
        """Set output field value, supporting dynamic fields."""
        if field_name in ("urs", "prd", "fsd", "hld", "lld"):
            setattr(self, field_name, value)
        else:
            self.dynamic_outputs[field_name] = value


class BaseAgent:
    """Base class for all agents in the pipeline."""

    name: str = "base"
    # Subclasses set this to their prompt template. Supports {date} and {project_name}.
    system_prompt_template: str = "You are a helpful assistant."

    def __init__(self, llm: LLMClient, prompt_manager: PromptManager | None = None):
        self.llm = llm
        self.prompt_manager = prompt_manager

    def get_system_prompt(self, context: AgentContext) -> str:
        """Render system prompt via PromptManager (YAML) or fallback to hardcoded template."""
        today = date.today().isoformat()
        project_name = context.project_name if context.project_name else (context.idea[:50] if context.idea else "项目名称")

        if self.prompt_manager:
            try:
                model = getattr(self.llm, "model", "default")
                tpl = self.prompt_manager.resolve_template(self.name, model, language=context.language)
                if tpl.template_text:
                    variables = self._build_template_variables(context)
                    rendered = self.prompt_manager.render(tpl, variables)
                    if rendered:
                        return rendered
            except Exception:
                logger.warning("YAML prompt resolution failed for %s, falling back to hardcoded", self.name, exc_info=True)

        return self.system_prompt_template.replace("{date}", today).replace("{project_name}", project_name)

    def _build_template_variables(self, context: AgentContext) -> dict[str, Any]:
        """Build Jinja2 variable dict from AgentContext for prompt rendering."""
        return {
            "date": date.today().isoformat(),
            "project_name": context.project_name if context.project_name else (context.idea[:50] if context.idea else "项目名称"),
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
        }

    def build_messages(self, context: AgentContext, user_prompt: str) -> list[Message]:
        """Build message list for the LLM call."""
        return [
            system_message(self.get_system_prompt(context)),
            user_message(user_prompt),
        ]

    def run(self, context: AgentContext) -> str:
        """Execute the agent. Returns the LLM response text."""
        user_prompt = self.build_user_prompt(context)
        messages = self.build_messages(context, user_prompt)
        return self.llm.complete(messages)

    def build_user_prompt(self, context: AgentContext) -> str:
        """Build the user prompt from context. Override in subclasses."""
        return context.idea

    @staticmethod
    def _append_context(parts: list[str], label: str, value: str, max_len: int = 0) -> None:
        """Append a labelled, optionally truncated context section to parts."""
        if value:
            truncated = value[:max_len] if max_len else value
            parts.append(f"\n--- {label} ---\n{truncated}")
