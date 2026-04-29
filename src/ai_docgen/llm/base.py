"""LLM client protocol and shared types."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, Iterator


@dataclass(frozen=True)
class Message:
    """A chat message."""
    role: str  # "system" | "user" | "assistant"
    content: str

    def to_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


class LLMClient(Protocol):
    """Protocol that all LLM backends must implement."""

    provider: str
    model: str

    def complete(self, messages: list[Message], **kwargs) -> str:
        """Non-streaming completion. Returns the full response text."""
        ...

    def stream(self, messages: list[Message], **kwargs) -> Iterator[str]:
        """Streaming completion. Yields incremental text chunks."""
        ...


def system_message(content: str) -> Message:
    return Message(role="system", content=content)


def user_message(content: str) -> Message:
    return Message(role="user", content=content)


def assistant_message(content: str) -> Message:
    return Message(role="assistant", content=content)
