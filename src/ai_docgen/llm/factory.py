"""LLM client factory — creates the right client based on config."""

from __future__ import annotations

from ai_docgen.config import AppConfig, LLMConfig
from ai_docgen.llm.base import LLMClient


def _clean_url(url: str | None, default: str | None = None) -> str | None:
    """Clean a URL: strip whitespace, return default if empty."""
    if url:
        url = url.strip()
    return url or default


def get_llm_client(config: LLMConfig, prompt_config=None) -> LLMClient:
    """Create an LLMClient instance based on configuration.

    Args:
        config: LLM configuration section.
        prompt_config: Optional PromptConfig for cache settings.

    Returns:
        An LLMClient implementation.

    Raises:
        ValueError: If the provider is not supported.
    """
    provider = config.provider.lower()

    # Extract cache settings if available
    cache_cfg = getattr(prompt_config, "cache", None) if prompt_config else None
    anthropic_cache = getattr(cache_cfg, "anthropic", None) if cache_cfg else None
    openai_cache = getattr(cache_cfg, "openai", None) if cache_cfg else None

    if provider == "openai":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(
            model=config.model,
            api_key_env=config.openai.api_key_env or "OPENAI_API_KEY",
            base_url=_clean_url(config.openai.base_url),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            prompt_cache_key=config.model if (openai_cache and openai_cache.enabled) else None,
        )

    elif provider == "anthropic":
        from ai_docgen.llm.anthropic_client import AnthropicClient
        return AnthropicClient(
            model=config.model,
            api_key_env=config.anthropic.api_key_env or "ANTHROPIC_API_KEY",
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            cache_control=(cache_cfg.enabled and anthropic_cache.enabled) if (cache_cfg and anthropic_cache) else False,
            min_cacheable_chars=anthropic_cache.min_cacheable_chars if anthropic_cache else 1500,
        )

    elif provider == "ollama":
        from ai_docgen.llm.ollama_client import OllamaClient
        return OllamaClient(
            model=config.ollama.model or config.model,
            base_url=_clean_url(config.ollama.base_url, "http://localhost:11434"),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )

    elif provider == "deepseek":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(
            model=config.model,
            api_key_env=config.deepseek.api_key_env or "DEEPSEEK_API_KEY",
            base_url=_clean_url(config.deepseek.base_url, "https://api.deepseek.com/v1"),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            prompt_cache_key=config.model if (openai_cache and openai_cache.enabled) else None,
        )

    elif provider == "alibaba":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(
            model=config.model,
            api_key_env=config.alibaba.api_key_env or "ALIBABA_API_KEY",
            base_url=_clean_url(config.alibaba.base_url, "https://dashscope.aliyuncs.com/compatible-mode/v1"),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )

    elif provider == "zhipu":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(
            model=config.model,
            api_key_env=config.zhipu.api_key_env or "ZHIPU_API_KEY",
            base_url=_clean_url(config.zhipu.base_url, "https://open.bigmodel.cn/api/paas/v4"),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )

    elif provider == "custom":
        from ai_docgen.llm.openai_client import OpenAIClient
        return OpenAIClient(
            model=config.model,
            api_key_env=config.custom.api_key_env or "CUSTOM_API_KEY",
            base_url=_clean_url(config.custom.base_url),
            temperature=config.temperature,
            max_tokens=config.max_tokens,
        )

    else:
        raise ValueError(
            f"Unsupported LLM provider: {provider!r}. "
            f"Supported: openai, anthropic, ollama, deepseek, alibaba, zhipu, custom"
        )
