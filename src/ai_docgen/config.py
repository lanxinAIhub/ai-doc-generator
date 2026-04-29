"""Configuration loading and validation.

Priority (highest to lowest):
  1. CLI flags
  2. Environment variables (AIDOCS_ prefix)
  3. overrides.yaml (runtime UI changes)
  4. Custom YAML (--config)
  5. Default YAML (config/default.yaml)
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


# ── LLM ─────────────────────────────────────────────────────────────────

class LLMProviderConfig(BaseModel):
    api_key_env: str | None = None
    base_url: str | None = None
    model: str | None = None


class LLMConfig(BaseModel):
    provider: str = "openai"
    model: str = "gpt-4o"
    temperature: float = 0.3
    max_tokens: int = 4096
    openai: LLMProviderConfig = LLMProviderConfig(api_key_env="OPENAI_API_KEY")
    anthropic: LLMProviderConfig = LLMProviderConfig(api_key_env="ANTHROPIC_API_KEY")
    ollama: LLMProviderConfig = LLMProviderConfig(
        base_url="http://localhost:11434",
        model="llama3",
    )
    deepseek: LLMProviderConfig = LLMProviderConfig(
        api_key_env="DEEPSEEK_API_KEY",
        base_url="https://api.deepseek.com/v1",
    )
    alibaba: LLMProviderConfig = LLMProviderConfig(
        api_key_env="ALIBABA_API_KEY",
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
    zhipu: LLMProviderConfig = LLMProviderConfig(
        api_key_env="ZHIPU_API_KEY",
        base_url="https://open.bigmodel.cn/api/paas/v4",
    )
    custom: LLMProviderConfig = LLMProviderConfig(
        api_key_env="CUSTOM_API_KEY",
    )


# ── RAG ─────────────────────────────────────────────────────────────────

class EmbeddingConfig(BaseModel):
    provider: str = "openai"
    model: str = "text-embedding-3-small"


class ChunkingConfig(BaseModel):
    strategy: str = "recursive"
    chunk_size: int = 1000
    chunk_overlap: int = 200


class RetrieverConfig(BaseModel):
    top_k: int = 5
    score_threshold: float = 0.3


class VectorStoreConfig(BaseModel):
    path: str = "./data/chroma"
    collection: str = "knowledge_base"


class RAGConfig(BaseModel):
    embedding: EmbeddingConfig = EmbeddingConfig()
    vector_store: VectorStoreConfig = VectorStoreConfig()
    chunking: ChunkingConfig = ChunkingConfig()
    retriever: RetrieverConfig = RetrieverConfig()


# ── Knowledge Sources ───────────────────────────────────────────────────

class KnowledgeSourceConfig(BaseModel):
    name: str
    type: str  # local | git | confluence | notion | feishu
    path: str | None = None
    url: str | None = None
    spaces: list[str] = []
    token_env: str | None = None


# ── Output ──────────────────────────────────────────────────────────────

class OutputConfig(BaseModel):
    format: str = "all"
    output_dir: str = "./output"


# ── API ─────────────────────────────────────────────────────────────────

class APIConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = ["*"]


# ── Prompts ────────────────────────────────────────────────────────────

class PromptCacheAnthropicConfig(BaseModel):
    enabled: bool = False
    min_cacheable_chars: int = 1500


class PromptCacheOpenAIConfig(BaseModel):
    enabled: bool = False


class PromptCacheConfig(BaseModel):
    enabled: bool = False
    anthropic: PromptCacheAnthropicConfig = PromptCacheAnthropicConfig()
    openai: PromptCacheOpenAIConfig = PromptCacheOpenAIConfig()


class PromptOptimizerConfig(BaseModel):
    enabled: bool = True
    meta_provider: str | None = None
    meta_model: str | None = None
    auto_optimize: bool = False
    temperature: float = 0.2


class PromptConfig(BaseModel):
    templates_dir: str = "config/prompts"
    cache: PromptCacheConfig = PromptCacheConfig()
    optimizer: PromptOptimizerConfig = PromptOptimizerConfig()


# ── Top-level ───────────────────────────────────────────────────────────

class AppConfig(BaseSettings):
    """Application configuration loaded from YAML + environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="AIDOCS_",
        env_nested_delimiter="__",
    )

    llm: LLMConfig = LLMConfig()
    rag: RAGConfig = RAGConfig()
    agents: dict[str, Any] = {"temperature": 0.2, "max_iterations": 3}
    output: OutputConfig = OutputConfig()
    api: APIConfig = APIConfig()
    knowledge_sources: list[KnowledgeSourceConfig] = []
    projects_dir: str = "./data/projects"
    prompts: PromptConfig = PromptConfig()


_ENV_CACHE: dict[str, str] | None = None
_CONFIG_CACHE: dict[str, AppConfig] = {}


def _read_env_file() -> dict[str, str]:
    """Read .env file into a dict (cached)."""
    global _ENV_CACHE
    if _ENV_CACHE is not None:
        return _ENV_CACHE
    env: dict[str, str] = {}
    env_path = Path(".env")
    if env_path.is_file():
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    key, _, value = line.partition("=")
                    env[key.strip()] = value.strip()
    _ENV_CACHE = env
    return env


def invalidate_env_cache() -> None:
    """Clear the .env cache (call after writing .env)."""
    global _ENV_CACHE
    _ENV_CACHE = None


def invalidate_config_cache() -> None:
    """Clear the config YAML cache (call after writing overrides.yaml)."""
    _CONFIG_CACHE.clear()


def get_env(key: str) -> str | None:
    """Get env var: first from process environment, then from .env file."""
    value = os.getenv(key)
    if value:
        return value
    return _read_env_file().get(key)


def _find_default_yaml() -> Path:
    """Search for default.yaml in common locations."""
    candidates = [
        Path("config/default.yaml"),
        Path(__file__).parent.parent.parent / "config" / "default.yaml",
        Path.home() / ".ai-docgen" / "default.yaml",
    ]
    for p in candidates:
        if p.is_file():
            return p.resolve()
    return candidates[0]


def load_config(
    config_path: str | Path | None = None,
    overrides: dict[str, Any] | None = None,
) -> AppConfig:
    """Load and merge configuration from all sources.

    Args:
        config_path: Path to a custom YAML config file.
        overrides: Dict of overrides (e.g. from CLI flags).
    """
    # Only cache the default (no config_path, no overrides) case
    cache_key = None
    if config_path is None and overrides is None:
        yaml_path = _find_default_yaml()
        cache_key = str(yaml_path.resolve())
        if cache_key in _CONFIG_CACHE:
            return _CONFIG_CACHE[cache_key]

    # 1. Load YAML
    yaml_data: dict[str, Any] = {}
    if config_path is not None:
        yaml_path = Path(config_path)
    else:
        yaml_path = _find_default_yaml()

    if yaml_path.is_file():
        with open(yaml_path, encoding="utf-8") as f:
            yaml_data = yaml.safe_load(f) or {}

    # 2. Load runtime overrides (written by PUT /api/config)
    #    Only when using default config path — skip for explicit config_path (e.g. tests)
    if config_path is None:
        overrides_path = Path("config/overrides.yaml")
        if overrides_path.is_file():
            with open(overrides_path, encoding="utf-8") as f:
                overrides_data = yaml.safe_load(f) or {}
            yaml_data = _deep_merge(yaml_data, overrides_data)

    # 3. Apply CLI overrides (highest priority — merged last)
    if overrides:
        yaml_data = _deep_merge(yaml_data, overrides)

    # 4. Build config (env vars are picked up automatically by pydantic-settings)
    cfg = AppConfig(**yaml_data)

    if cache_key is not None:
        _CONFIG_CACHE[cache_key] = cfg

    return cfg


def _deep_merge(base: dict, override: dict) -> dict:
    """Recursively merge override into base."""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result
