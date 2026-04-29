"""Anthropic Claude LLM client implementation."""

from __future__ import annotations

from typing import Iterator

from anthropic import Anthropic

from ai_docgen.config import get_env
from ai_docgen.llm.base import LLMClient, Message


class AnthropicClient(LLMClient):
    provider: str = "anthropic"

    def __init__(self, model: str = "claude-sonnet-4-20250514",
                 api_key_env: str = "ANTHROPIC_API_KEY",
                 temperature: float = 0.3, max_tokens: int = 4096,
                 api_key: str | None = None,
                 cache_control: bool = False,
                 min_cacheable_chars: int = 1500):
        if not api_key:
            api_key = get_env(api_key_env)
        if not api_key:
            raise ValueError(
                f"Environment variable {api_key_env} is not set. "
                "Please set it to your Anthropic API key."
            )
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._cache_control = cache_control
        self._min_cacheable_chars = min_cacheable_chars
        self._client = Anthropic(api_key=api_key)

    def _split_messages(self, messages: list[Message]) -> tuple[str | None, list[dict]]:
        """Extract system prompt and convert messages."""
        system = None
        chat_messages = []
        for m in messages:
            if m.role == "system":
                system = m.content
            else:
                chat_messages.append({"role": m.role, "content": m.content})
        return system, chat_messages

    def _build_system_param(self, system_text: str | None) -> str | list[dict] | None:
        """Build system parameter, optionally with cache_control for long prompts."""
        if not system_text:
            return None
        if self._cache_control and len(system_text) >= self._min_cacheable_chars:
            return [
                {
                    "type": "text",
                    "text": system_text,
                    "cache_control": {"type": "ephemeral"},
                }
            ]
        return system_text

    def complete(self, messages: list[Message], **kwargs) -> str:
        system, chat_messages = self._split_messages(messages)
        params: dict = {
            "model": kwargs.pop("model", self.model),
            "messages": chat_messages,
            "temperature": kwargs.pop("temperature", self.temperature),
            "max_tokens": kwargs.pop("max_tokens", self.max_tokens),
            **kwargs,
        }
        system_param = self._build_system_param(system)
        if system_param:
            params["system"] = system_param
        response = self._client.messages.create(**params)
        return response.content[0].text

    def stream(self, messages: list[Message], **kwargs) -> Iterator[str]:
        system, chat_messages = self._split_messages(messages)
        params: dict = {
            "model": kwargs.pop("model", self.model),
            "messages": chat_messages,
            "temperature": kwargs.pop("temperature", self.temperature),
            "max_tokens": kwargs.pop("max_tokens", self.max_tokens),
            "stream": True,
            **kwargs,
        }
        system_param = self._build_system_param(system)
        if system_param:
            params["system"] = system_param
        with self._client.messages.stream(**params) as stream:
            for text in stream.text_stream:
                yield text
