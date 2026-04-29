"""Prompt template management: load, resolve, render, cache."""

from __future__ import annotations

import hashlib
import json
import logging
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from jinja2 import BaseLoader, Environment, StrictUndefined

logger = logging.getLogger(__name__)

AGENT_NAMES = [
    "requirement_analyzer",
    "prd_generator",
    "research_agent",
    "tech_design_agent",
    "docs_agent",
]


@dataclass
class PromptTemplate:
    """A resolved, ready-to-render prompt template for a specific agent."""
    agent_name: str
    template_text: str
    model_key: str              # Which key was matched ("default-zh", "gpt-4o", etc.)
    source: str = "yaml"       # "yaml" | "optimized" | "hardcoded"
    metadata: dict[str, Any] = field(default_factory=dict)


_MAX_RENDER_CACHE = 256


class PromptManager:
    """Manages YAML-based prompt templates with per-model + per-language resolution.

    File structure:
      config/prompts/
      ├── default-zh.yaml        # All agents' default Chinese prompts
      ├── default-en.yaml        # All agents' default English prompts
      └── _optimized/
          └── {agent}/
              ├── {model}-zh.yaml   # Optimized Chinese template
              └── {model}-en.yaml   # Optimized English template

    Resolution priority:
      _optimized/{agent}/{model}-{language}.yaml  >  default-{language}.yaml[agent]
    """

    _jinja_env = Environment(
        loader=BaseLoader(),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
    )

    def __init__(
        self,
        prompts_dir: str | Path = "config/prompts",
        cache_enabled: bool = False,
    ):
        self._prompts_dir = Path(prompts_dir)
        self._cache_enabled = cache_enabled
        self._global_config: dict[str, Any] = {}
        # _default_templates[language][agent_name] = template_text
        self._default_templates: dict[str, dict[str, str]] = {}
        # _optimized_templates[agent_name][model_key] = template_text
        # model_key includes language suffix e.g. "deepseek-reasoner-zh"
        self._optimized_templates: dict[str, dict[str, str]] = {}
        self._rendered_cache: OrderedDict[str, str] = OrderedDict()
        self._load_all()

    # ── loading ────────────────────────────────────────────────────────────────

    def _load_all(self) -> None:
        self._global_config.clear()
        self._default_templates.clear()
        self._optimized_templates.clear()

        global_path = self._prompts_dir / "_global.yaml"
        if global_path.is_file():
            with open(global_path, encoding="utf-8") as f:
                self._global_config = yaml.safe_load(f) or {}

        # Load default templates from default-zh.yaml and default-en.yaml
        for lang in ("zh", "en"):
            default_path = self._prompts_dir / f"default-{lang}.yaml"
            if default_path.is_file():
                with open(default_path, encoding="utf-8") as f:
                    data = yaml.safe_load(f) or {}
                prompts_dict = data.get("prompts", {})
                self._default_templates[lang] = prompts_dict
            else:
                self._default_templates[lang] = {}

        # Load optimized templates from _optimized/{agent}/*.yaml
        opt_dir = self._prompts_dir / "_optimized"
        if opt_dir.is_dir():
            for agent_dir in opt_dir.iterdir():
                if agent_dir.is_dir():
                    agent_name = agent_dir.name
                    self._optimized_templates[agent_name] = {}
                    for model_file in agent_dir.glob("*.yaml"):
                        model_key = model_file.stem  # e.g. "deepseek-reasoner-zh"
                        with open(model_file, encoding="utf-8") as f:
                            data = yaml.safe_load(f) or {}
                            self._optimized_templates[agent_name][model_key] = data.get("prompt", "")

    # ── resolution ─────────────────────────────────────────────────────────────

    def resolve_template(
        self,
        agent_name: str,
        model: str,
        language: str = "zh",
    ) -> PromptTemplate:
        """Find the best prompt template for an agent + model + language.

        Resolution order:
          1. _optimized/{agent}/{model}-{language}.yaml
          2. default-{language}.yaml[agent_name]
        """
        opt_templates = self._optimized_templates.get(agent_name, {})
        lang_opt_key = f"{model}-{language}"

        # 1. Optimized template: _optimized/{agent}/{model}-{language}.yaml
        if lang_opt_key in opt_templates and opt_templates[lang_opt_key]:
            return PromptTemplate(agent_name, opt_templates[lang_opt_key], lang_opt_key, "optimized")

        # 2. Default template: default-{language}.yaml[agent_name]
        defaults = self._default_templates.get(language, {})
        if agent_name in defaults and defaults[agent_name]:
            return PromptTemplate(agent_name, defaults[agent_name], f"default-{language}", "yaml")

        # 3. Nothing found — return empty
        return PromptTemplate(agent_name, "", "none", "hardcoded")

    # ── rendering ─────────────────────────────────────────────────────────────

    def render(self, template: PromptTemplate, variables: dict[str, Any]) -> str:
        """Render a Jinja2 prompt template with the given variables."""
        if not template.template_text:
            return ""

        cache_key = None
        if self._cache_enabled:
            try:
                var_hash = hashlib.sha256(
                    json.dumps(variables, sort_keys=True, default=str).encode()
                ).hexdigest()[:16]
                cache_key = f"{template.agent_name}:{template.model_key}:{var_hash}"
                if cache_key in self._rendered_cache:
                    self._rendered_cache.move_to_end(cache_key)
                    return self._rendered_cache[cache_key]
            except (TypeError, ValueError):
                cache_key = None

        defaults = {
            "date": "",
            "project_name": "",
            "idea": "",
            "language": "zh",
            "urs": "",
            "prd": "",
            "fsd": "",
            "hld": "",
            "lld": "",
            "rag_context": "",
            "incremental_idea": "",
            "previous_docs": {},
            "project_summary": "",
            "preparation_unit": "",
        }
        merged = {**defaults, **variables}

        jinja_tpl = self._jinja_env.from_string(template.template_text)
        rendered = jinja_tpl.render(**merged)

        if self._cache_enabled and cache_key:
            self._rendered_cache[cache_key] = rendered
            while len(self._rendered_cache) > _MAX_RENDER_CACHE:
                self._rendered_cache.popitem(last=False)

        return rendered

    # ── CRUD ─────────────────────────────────────────────────────────────────

    def save_optimized_prompt(
        self,
        agent_name: str,
        model: str,
        language: str,
        prompt_text: str,
        metadata: dict[str, Any] | None = None,
    ) -> Path:
        """Persist an LLM-optimized prompt to _optimized/{agent}/{model}-{language}.yaml."""
        opt_dir = self._prompts_dir / "_optimized" / agent_name
        opt_dir.mkdir(parents=True, exist_ok=True)

        data = {
            "agent_name": agent_name,
            "model": f"{model}-{language}",
            "prompt": prompt_text,
            "language": language,
            "generated_at": (metadata or {}).get("generated_at", ""),
            "source_hash": (metadata or {}).get("source_hash", ""),
            "meta_model": (metadata or {}).get("meta_model", ""),
            "approved": False,
        }

        out_path = opt_dir / f"{model}-{language}.yaml"
        with open(out_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

        self._optimized_templates.setdefault(agent_name, {})[f"{model}-{language}"] = prompt_text
        self._rendered_cache.clear()
        return out_path

    def update_template(
        self, agent_name: str, model: str, language: str, prompt_text: str
    ) -> Path:
        """Update or create an optimized template for a specific agent + model + language.

        Saves to _optimized/{agent}/{model}-{language}.yaml.
        The other language's template is preserved.
        """
        opt_dir = self._prompts_dir / "_optimized" / agent_name
        opt_dir.mkdir(parents=True, exist_ok=True)

        model_key = f"{model}-{language}"

        data = {
            "agent_name": agent_name,
            "model": model_key,
            "prompt": prompt_text,
            "language": language,
            "approved": False,
        }

        out_path = opt_dir / f"{model_key}.yaml"
        with open(out_path, "w", encoding="utf-8") as f:
            yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

        self._optimized_templates.setdefault(agent_name, {})[model_key] = prompt_text
        self._rendered_cache.clear()
        return out_path

    def get_template_raw(
        self,
        agent_name: str,
        model: str,
        language: str = "zh",
    ) -> str:
        """Get raw template text for editing.

        Resolution: _optimized/{agent}/{model}-{language}.yaml > default-{language}.yaml[agent]
        Returns empty string if nothing found.
        """
        opt_templates = self._optimized_templates.get(agent_name, {})
        lang_opt_key = f"{model}-{language}"

        # 1. Optimized template
        if lang_opt_key in opt_templates and opt_templates[lang_opt_key]:
            return opt_templates[lang_opt_key]

        # 2. Default template
        defaults = self._default_templates.get(language, {})
        if agent_name in defaults:
            return defaults[agent_name]

        return ""

    def list_templates(self) -> dict[str, list[str]]:
        """List all available templates per agent.

        Returns: { agent_name: [ "model-lang (optimized)", ... ] }
        Only optimized templates are listed (default templates are always available).
        """
        result: dict[str, list[str]] = {}
        for agent_name, models in self._optimized_templates.items():
            result[agent_name] = [
                f"{m} (optimized)" for m in models
            ]
        return result

    def delete_optimized(self, agent_name: str, model: str, language: str) -> bool:
        """Delete an optimized prompt file."""
        path = self._prompts_dir / "_optimized" / agent_name / f"{model}-{language}.yaml"
        if path.is_file():
            path.unlink()
            key = f"{model}-{language}"
            if agent_name in self._optimized_templates:
                self._optimized_templates[agent_name].pop(key, None)
            self._rendered_cache.clear()
            return True
        return False

    def invalidate_cache(self) -> None:
        """Force-reload all templates from disk."""
        self._rendered_cache.clear()
        self._load_all()

    @staticmethod
    def compute_hash(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
