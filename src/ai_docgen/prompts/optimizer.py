"""LLM-powered prompt optimizer — generates model-specific prompt variants."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ai_docgen.llm.base import LLMClient, system_message, user_message
from ai_docgen.prompts.manager import PromptManager

_OPTIMIZER_SYSTEM_PROMPT = """You are a world-class prompt engineering expert. Your task is to rewrite a system prompt so it works optimally with a specific LLM target model.

## Model-Specific Guidelines

### GPT-4o / GPT-4.1 (OpenAI)
- Prefers structured output with clear section headers
- Responds well to explicit formatting instructions (markdown tables, numbered lists)
- Benefits from "step-by-step" reasoning cues
- Use "You are..." role framing at the start
- Keep instructions direct and imperative

### Claude Sonnet / Claude Opus (Anthropic)
- Excels with conversational, nuanced instructions
- Prefers XML-style tags for structure when appropriate
- Benefits from examples in the prompt (few-shot)
- Responds well to "think carefully" and reasoning prompts
- Use natural language over rigid formatting commands

### DeepSeek Reasoner / DeepSeek Chat
- Works well with concise, structured Chinese prompts
- Benefits from explicit role definitions with clear boundaries
- Prefers numbered steps over prose
- Responds well to chain-of-thought prompting
- Use Chinese-language instructions when output is in Chinese

### Qwen (Alibaba / Tongyi)
- Optimized for Chinese language tasks
- Benefits from clear task decomposition
- Prefers explicit output format specifications
- Works well with example-based instruction
- Use Chinese role definitions and instructions

### GLM (Zhipu / ChatGLM)
- Chinese-first optimization
- Benefits from structured prompts with clear sections
- Prefers concise instructions over verbose descriptions
- Responds well to template-based output formats

## Your Task

You will receive:
1. The original system prompt (may be in Chinese)
2. The target model name

Produce an optimized version that:
- Preserves ALL the original instructions and content requirements
- Restructures the prompt to match the target model's preferences
- Maintains the same output format requirements
- Keeps all Jinja2 template variables (like {{date}}, {{project_name}}, {{urs}}, etc.) intact
- Adds model-specific optimization cues where beneficial

Output ONLY the optimized prompt text. No explanations or meta-commentary."""


@dataclass
class OptimizationResult:
    """Result of optimizing a single agent's prompt."""
    agent_name: str
    model: str
    original_prompt: str
    optimized_prompt: str
    source_hash: str = ""
    meta_model: str = ""
    success: bool = True
    error: str = ""


class PromptOptimizer:
    """Uses a meta-LLM to generate model-optimized prompt variants."""

    def __init__(
        self,
        llm: LLMClient,
        prompt_manager: PromptManager,
        temperature: float = 0.2,
    ):
        self.llm = llm
        self.prompt_manager = prompt_manager
        self.temperature = temperature

    def optimize(
        self, agent_name: str, target_model: str, language: str = "zh"
    ) -> OptimizationResult:
        """Generate an optimized prompt for a specific agent + target model + language.

        Reads from default-{language}.yaml for the agent, then uses the
        meta-LLM to rewrite it optimized for the target model.
        Saves to _optimized/{agent}/{target_model}-{language}.yaml.
        """
        original = self.prompt_manager.get_template_raw(agent_name, target_model, language=language)
        if not original:
            return OptimizationResult(
                agent_name=agent_name,
                model=target_model,
                original_prompt="",
                optimized_prompt="",
                success=False,
                error=f"No {language} template found for agent '{agent_name}' / model '{target_model}'",
            )

        user_prompt = (
            f"## Target Model\n{target_model}\n\n"
            f"## Original System Prompt\n{original}"
        )

        try:
            messages = [
                system_message(_OPTIMIZER_SYSTEM_PROMPT),
                user_message(user_prompt),
            ]
            optimized = self.llm.complete(messages, temperature=self.temperature)
        except Exception as e:
            return OptimizationResult(
                agent_name=agent_name,
                model=target_model,
                original_prompt=original,
                optimized_prompt="",
                success=False,
                error=str(e),
            )

        source_hash = PromptManager.compute_hash(original)
        meta_model = getattr(self.llm, "model", "unknown")

        # Persist to _optimized directory with language suffix
        self.prompt_manager.save_optimized_prompt(
            agent_name=agent_name,
            model=target_model,
            language=language,
            prompt_text=optimized,
            metadata={
                "source_hash": source_hash,
                "meta_model": meta_model,
            },
        )

        return OptimizationResult(
            agent_name=agent_name,
            model=target_model,
            original_prompt=original,
            optimized_prompt=optimized,
            source_hash=source_hash,
            meta_model=meta_model,
            success=True,
        )

    def optimize_all(
        self, target_model: str, language: str = "zh"
    ) -> list[OptimizationResult]:
        """Optimize all 5 agents' prompts for the target model + language (concurrent)."""
        from concurrent.futures import ThreadPoolExecutor, as_completed
        from ai_docgen.prompts.manager import AGENT_NAMES

        with ThreadPoolExecutor(max_workers=len(AGENT_NAMES)) as pool:
            futures = {
                pool.submit(self.optimize, name, target_model, language): name
                for name in AGENT_NAMES
            }
            results = []
            for f in as_completed(futures):
                results.append(f.result())
        return results
