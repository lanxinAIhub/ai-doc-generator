"""Confluence API ingestor."""

from __future__ import annotations

import os
import re
from typing import Iterator

import httpx

from ai_docgen.rag.ingestors.base import Document


class ConfluenceIngestor:
    """Ingests pages from Confluence via REST API."""

    def __init__(self, base_url: str, spaces: list[str],
                 token_env: str = "CONFLUENCE_TOKEN",
                 username_env: str = "CONFLUENCE_USERNAME"):
        self._base_url = base_url.rstrip("/")
        self._spaces = spaces
        self._token = os.getenv(token_env, "")
        self._username = os.getenv(username_env, "")

    def _get_client(self) -> httpx.Client:
        auth = (self._username, self._token) if self._username else None
        return httpx.Client(
            auth=auth,
            headers={"Accept": "application/json"},
            timeout=30.0,
        )

    def _fetch_pages(self, client: httpx.Client, space: str) -> list[dict]:
        pages = []
        url = f"{self._base_url}/wiki/rest/api/content"
        params = {"spaceKey": space, "type": "page", "limit": 50, "expand": "body.storage"}
        while True:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            pages.extend(data.get("results", []))
            next_link = data.get("_links", {}).get("next")
            if not next_link:
                break
            url = f"{self._base_url}{next_link}"
            params = {}
        return pages

    def _html_to_text(self, html: str) -> str:
        """Basic HTML to text conversion."""
        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def ingest(self) -> Iterator[Document]:
        client = self._get_client()
        try:
            for space in self._spaces:
                try:
                    pages = self._fetch_pages(client, space)
                except Exception as e:
                    print(f"Warning: Failed to fetch Confluence space {space}: {e}")
                    continue
                for page in pages:
                    title = page.get("title", "")
                    body = page.get("body", {}).get("storage", {}).get("value", "")
                    content = self._html_to_text(body)
                    if not content.strip():
                        continue
                    page_url = f"{self._base_url}/wiki{page.get('_links', {}).get('webui', '')}"
                    yield Document(
                        content=content,
                        source=page_url,
                        title=title,
                        metadata={
                            "source": page_url,
                            "title": title,
                            "type": "confluence",
                            "space": space,
                            "page_id": page.get("id", ""),
                        },
                    )
        finally:
            client.close()
