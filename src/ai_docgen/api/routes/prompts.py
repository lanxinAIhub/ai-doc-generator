"""Prompt management API — view, edit, optimize, reload templates."""

from __future__ import annotations

from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException

from ai_docgen.config import load_config
from ai_docgen.prompts.manager import PromptManager

router = APIRouter()


# ── Schemas ─────────────────────────────────────────────────────────────

class PromptTemplateResponse(BaseModel):
    agent_name: str
    model_key: str
    template_text: str
    source: str


class PromptUpdateRequest(BaseModel):
    agent_name: str
    model_key: str
    language: str = "zh"
    prompt_text: str


class OptimizeRequest(BaseModel):
    agent_name: str | None = Field(None, description="指定Agent名，null=全部优化")
    target_model: str = Field(..., description="目标模型名（如 gpt-4o, claude-sonnet-4）")
    language: str = Field("zh", description="优化语言（zh/en）")
    meta_provider: str | None = Field(None, description="优化用的LLM提供商（覆盖配置）")
    meta_model: str | None = Field(None, description="优化用的LLM模型（覆盖配置）")


class RenderRequest(BaseModel):
    agent_name: str
    model: str = "default"
    language: str = "zh"
    variables: dict[str, str] = Field(default_factory=dict)


# ── Helpers ─────────────────────────────────────────────────────────────

_pm_instance: PromptManager | None = None


def _get_prompt_manager() -> PromptManager:
    global _pm_instance
    if _pm_instance is None:
        cfg = load_config()
        _pm_instance = PromptManager(
            prompts_dir=cfg.prompts.templates_dir,
            cache_enabled=cfg.prompts.cache.enabled,
        )
    return _pm_instance


# ── Routes ──────────────────────────────────────────────────────────────

@router.get("/prompts")
async def list_prompts():
    """List all available prompt templates per agent."""
    pm = _get_prompt_manager()
    return pm.list_templates()


@router.get("/prompts/{agent_name}")
async def get_prompt(
    agent_name: str,
    model: str = "default",
    language: str = "zh",
):
    """Get a resolved prompt template for an agent + model + language."""
    pm = _get_prompt_manager()
    tpl = pm.resolve_template(agent_name, model, language=language)
    return PromptTemplateResponse(
        agent_name=tpl.agent_name,
        model_key=tpl.model_key,
        template_text=tpl.template_text,
        source=tpl.source,
    )


@router.get("/prompts/{agent_name}/raw")
async def get_prompt_raw(
    agent_name: str,
    model: str = "",
    language: str = "zh",
):
    """Get raw template text for editing.

    Resolution: _optimized/{agent}/{model}-{language}.yaml > default-{language}.yaml[agent]
    """
    pm = _get_prompt_manager()
    text = pm.get_template_raw(agent_name, model, language=language)
    return {
        "agent_name": agent_name,
        "model_key": model,
        "language": language,
        "template_text": text,
    }


@router.post("/prompts/render")
async def render_prompt(req: RenderRequest):
    """Render a prompt template with variables for preview."""
    pm = _get_prompt_manager()
    tpl = pm.resolve_template(req.agent_name, req.model, language=req.language)
    if not tpl.template_text:
        raise HTTPException(status_code=404, detail=f"No template found for {req.agent_name}/{req.model}/{req.language}")
    rendered = pm.render(tpl, req.variables)
    return {"agent_name": req.agent_name, "model": req.model, "language": req.language, "rendered": rendered}


@router.put("/prompts")
async def update_prompt(req: PromptUpdateRequest):
    """Create or update a prompt template.

    Saves to _optimized/{agent}/{model_key}-{language}.yaml.
    """
    pm = _get_prompt_manager()
    path = pm.update_template(req.agent_name, req.model_key, req.language, req.prompt_text)
    return {"status": "ok", "path": str(path)}


@router.post("/prompts/optimize")
async def optimize_prompts(req: OptimizeRequest):
    """Use a meta-LLM to optimize prompts for a target model."""
    cfg = load_config()

    # Build the meta-LLM client
    from ai_docgen.llm.factory import get_llm_client
    from ai_docgen.prompts.optimizer import PromptOptimizer

    meta_overrides = {}
    if req.meta_provider:
        meta_overrides["provider"] = req.meta_provider
    if req.meta_model:
        meta_overrides["model"] = req.meta_model

    # Use optimizer config or fall back to main LLM config
    opt_cfg = cfg.prompts.optimizer

    # Infer provider from model name when using target model
    def _provider_for_model(model: str) -> str:
        if model.startswith("gpt-") or model.startswith("o1-"):
            return "openai"
        if model.startswith("claude-"):
            return "anthropic"
        if model.startswith("deepseek-"):
            return "deepseek"
        if model.startswith("qwen-"):
            return "alibaba"
        if model.startswith("glm-"):
            return "zhipu"
        if model.startswith("llama") or model.startswith("qwen2") or model.startswith("mistral"):
            return "ollama"
        return cfg.llm.provider  # fallback to configured provider

    if meta_overrides:
        from ai_docgen.config import LLMConfig
        meta_llm_config = LLMConfig(**{**cfg.llm.model_dump(), **meta_overrides})
    elif opt_cfg.meta_provider or opt_cfg.meta_model:
        from ai_docgen.config import LLMConfig
        meta_llm_config = LLMConfig(
            provider=opt_cfg.meta_provider or cfg.llm.provider,
            model=opt_cfg.meta_model or cfg.llm.model,
            temperature=opt_cfg.temperature,
            max_tokens=cfg.llm.max_tokens,
        )
    else:
        # Use the target model as the meta-LLM for optimization
        from ai_docgen.config import LLMConfig
        target_provider = _provider_for_model(req.target_model)
        meta_llm_config = LLMConfig(
            provider=target_provider,
            model=req.target_model,
            temperature=opt_cfg.temperature,
            max_tokens=cfg.llm.max_tokens,
        )

    meta_llm = get_llm_client(meta_llm_config)
    pm = _get_prompt_manager()
    optimizer = PromptOptimizer(
        llm=meta_llm,
        prompt_manager=pm,
        temperature=opt_cfg.temperature,
    )

    if req.agent_name:
        result = optimizer.optimize(req.agent_name, req.target_model, language=req.language)
        return {
            "results": [{
                "agent_name": result.agent_name,
                "model": result.model,
                "language": req.language,
                "success": result.success,
                "error": result.error,
                "source_hash": result.source_hash,
                "meta_model": result.meta_model,
            }],
        }
    else:
        results = optimizer.optimize_all(req.target_model, language=req.language)
        return {
            "results": [{
                "agent_name": r.agent_name,
                "model": r.model,
                "language": req.language,
                "success": r.success,
                "error": r.error,
                "source_hash": r.source_hash,
                "meta_model": r.meta_model,
            } for r in results],
        }


@router.delete("/prompts/{agent_name}/optimized/{model}/{language}")
async def delete_optimized_prompt(agent_name: str, model: str, language: str):
    """Delete an optimized prompt variant for a specific language."""
    pm = _get_prompt_manager()
    deleted = pm.delete_optimized(agent_name, model, language)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Optimized prompt not found: {agent_name}/{model}-{language}")
    return {"status": "deleted", "agent_name": agent_name, "model": model, "language": language}


@router.post("/prompts/reload")
async def reload_prompts():
    """Force-reload all prompt templates from disk."""
    global _pm_instance
    if _pm_instance is not None:
        _pm_instance.invalidate_cache()
    else:
        _pm_instance = _get_prompt_manager()
    return {"status": "reloaded", "templates": _pm_instance.list_templates()}
