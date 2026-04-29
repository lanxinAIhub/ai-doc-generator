"""Embedding model wrapper."""

from __future__ import annotations

import os
from abc import ABC, abstractmethod


class Embedder(ABC):
    """Abstract embedding interface."""

    @abstractmethod
    def embed(self, texts: list[str]) -> list[list[float]]:
        """Embed a list of texts into vectors."""
        ...

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """Embed a single query text."""
        ...


class OpenAIEmbedder(Embedder):
    """OpenAI embedding model."""

    def __init__(self, model: str = "text-embedding-3-small",
                 api_key_env: str = "OPENAI_API_KEY"):
        from openai import OpenAI
        api_key = os.getenv(api_key_env)
        if not api_key:
            raise ValueError(f"Environment variable {api_key_env} is not set.")
        self.model = model
        self._client = OpenAI(api_key=api_key)

    def embed(self, texts: list[str]) -> list[list[float]]:
        response = self._client.embeddings.create(input=texts, model=self.model)
        return [item.embedding for item in response.data]

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


class LocalEmbedder(Embedder):
    """Local sentence-transformers embedding model."""

    def __init__(self, model: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer(model)

    def embed(self, texts: list[str]) -> list[list[float]]:
        embeddings = self._model.encode(texts, show_progress_bar=False)
        return [emb.tolist() for emb in embeddings]

    def embed_query(self, text: str) -> list[float]:
        return self.embed([text])[0]


def get_embedder(provider: str = "openai", model: str = "text-embedding-3-small",
                 api_key_env: str = "OPENAI_API_KEY") -> Embedder:
    """Factory function to create the right embedder."""
    if provider == "openai":
        return OpenAIEmbedder(model=model, api_key_env=api_key_env)
    elif provider == "local":
        return LocalEmbedder(model=model)
    else:
        raise ValueError(f"Unsupported embedding provider: {provider!r}. Supported: openai, local")
