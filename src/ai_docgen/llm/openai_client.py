"""OpenAI LLM client implementation."""

from __future__ import annotations

from typing import Iterator

from openai import OpenAI

from ai_docgen.config import get_env
from ai_docgen.llm.base import LLMClient, Message


class OpenAIClient(LLMClient):
    provider: str = "openai"

    def __init__(self, model: str = "gpt-4o", api_key_env: str = "OPENAI_API_KEY",
                 base_url: str | None = None, temperature: float = 0.3,
                 max_tokens: int = 4096, api_key: str | None = None,
                 prompt_cache_key: str | None = None):
        if not api_key:
            api_key = get_env(api_key_env)
        if not api_key:
            raise ValueError(
                f"Environment variable {api_key_env} is not set. "
                "Please set it to your OpenAI API key."
            )
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._prompt_cache_key = prompt_cache_key
        self._client = OpenAI(api_key=api_key, base_url=base_url)

    def complete(self, messages: list[Message], **kwargs) -> str:
        params = {
            "model": kwargs.pop("model", self.model),
            "messages": [m.to_dict() for m in messages],
            "temperature": kwargs.pop("temperature", self.temperature),
            "max_tokens": kwargs.pop("max_tokens", self.max_tokens),
            **kwargs,
        }
        if self._prompt_cache_key:
            params["prompt_cache_key"] = self._prompt_cache_key
        response = self._client.chat.completions.create(**params)
        return response.choices[0].message.content or ""

    def stream(self, messages: list[Message], **kwargs) -> Iterator[str]:
        params = {
            "model": kwargs.pop("model", self.model),
            "messages": [m.to_dict() for m in messages],
            "temperature": kwargs.pop("temperature", self.temperature),
            "max_tokens": kwargs.pop("max_tokens", self.max_tokens),
            "stream": True,
            **kwargs,
        }
        if self._prompt_cache_key:
            params["prompt_cache_key"] = self._prompt_cache_key
        response = self._client.chat.completions.create(**params)
        for chunk in response:
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta
