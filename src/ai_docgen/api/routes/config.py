"""Config endpoint — view and update configuration."""

from __future__ import annotations

from pathlib import Path

import yaml
from fastapi import APIRouter

from ai_docgen.config import (
    _deep_merge,
    _read_env_file,
    get_env,
    invalidate_env_cache,
    invalidate_config_cache,
    load_config,
)

router = APIRouter()

# Runtime overrides file
_OVERRIDES_PATH = Path("config/overrides.yaml")
_ENV_PATH = Path(".env")

# Provider key → env var name mapping
_PROVIDER_ENV_VARS: dict[str, str] = {
    "openai": "OPENAI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "deepseek": "DEEPSEEK_API_KEY",
    "alibaba": "ALIBABA_API_KEY",
    "zhipu": "ZHIPU_API_KEY",
    "custom": "CUSTOM_API_KEY",
}


def _write_env_file(env: dict[str, str]) -> None:
    """Write dict to .env file."""
    lines = [f"{k}={v}" for k, v in env.items()]
    _ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _inject_api_keys(config_dict: dict) -> dict:
    """Add api_key field to each provider with masked value or null."""
    llm = config_dict.get("llm", {})
    for provider_key, env_var in _PROVIDER_ENV_VARS.items():
        provider_cfg = llm.get(provider_key, {})
        if isinstance(provider_cfg, dict):
            value = get_env(env_var)
            provider_cfg["api_key"] = "***已配置***" if value else None
    return config_dict


def _extract_api_keys(body: dict) -> dict:
    """Extract api_key values from body, write to .env, return body without api_key."""
    llm = body.get("llm", {})
    env_updates: dict[str, str] = {}

    for provider_key, env_var in _PROVIDER_ENV_VARS.items():
        provider_cfg = llm.get(provider_key, {})
        if isinstance(provider_cfg, dict) and "api_key" in provider_cfg:
            api_key_value = provider_cfg.pop("api_key")
            # Only write to .env if it's a real key (not the placeholder)
            if api_key_value and api_key_value != "***已配置***":
                env_updates[env_var] = api_key_value

    if env_updates:
        env = _read_env_file()
        env.update(env_updates)
        _write_env_file(env)
        invalidate_env_cache()

    return body


@router.get("/config")
async def get_config():
    """Get current configuration (full)."""
    cfg = load_config()
    config_dict = cfg.model_dump()
    return _inject_api_keys(config_dict)


@router.put("/config")
async def update_config(body: dict):
    """Update configuration by writing overrides to a YAML file."""
    _OVERRIDES_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Extract api_key values and write to .env
    body = _extract_api_keys(body)

    # Load existing overrides if any
    existing = {}
    if _OVERRIDES_PATH.is_file():
        with open(_OVERRIDES_PATH, encoding="utf-8") as f:
            existing = yaml.safe_load(f) or {}

    # Deep merge
    merged = _deep_merge(existing, body)

    with open(_OVERRIDES_PATH, "w", encoding="utf-8") as f:
        yaml.dump(merged, f, default_flow_style=False, allow_unicode=True)

    invalidate_config_cache()

    return {"status": "updated", "config": merged}
