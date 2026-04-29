"""Ollama (local model) LLM client implementation."""

from __future__ import annotations

from typing import Iterator

import httpx

from ai_docgen.llm.base import LLMClient, Message


class OllamaClient(LLMClient):
    provider: str = "ollama"

    def __init__(self, model: str = "llama3",
                 base_url: str = "http://localhost:11434",
                 temperature: float = 0.3, max_tokens: int = 4096):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._base_url = base_url.rstrip("/")

    def _chat(self, messages: list[Message], stream: bool = False, **kwargs) -> httpx.Response:
        return httpx.post(
            f"{self._base_url}/api/chat",
            json={
                "model": kwargs.pop("model", self.model),
                "messages": [m.to_dict() for m in messages],
                "stream": stream,
                "options": {
                    "temperature": kwargs.pop("temperature", self.temperature),
                    "num_predict": kwargs.pop("max_tokens", self.max_tokens),
                },
            },
            timeout=120.0,
        )

    def complete(self, messages: list[Message], **kwargs) -> str:
        response = self._chat(messages, stream=False, **kwargs)
        response.raise_for_status()
        return response.json()["message"]["content"]

    def stream(self, messages: list[Message], **kwargs) -> Iterator[str]:
        with httpx.stream("POST", f"{self._base_url}/api/chat",
                          json={
                              "model": kwargs.pop("model", self.model),
                              "messages": [m.to_dict() for m in messages],
                              "stream": True,
                              "options": {
                                  "temperature": kwargs.pop("temperature", self.temperature),
                                  "num_predict": kwargs.pop("max_tokens", self.max_tokens),
                              },
                          },
                          timeout=120.0) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                import json
                data = json.loads(line)
                if "message" in data and "content" in data["message"]:
                    yield data["message"]["content"]
                if data.get("done"):
                    break
