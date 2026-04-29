"""Notion API ingestor."""

from __future__ import annotations

import os
from typing import Iterator

import httpx

from ai_docgen.rag.ingestors.base import Document


class NotionIngestor:
    """Ingests pages from Notion via API."""

    def __init__(self, token_env: str = "NOTION_TOKEN",
                 database_ids: list[str] | None = None,
                 page_ids: list[str] | None = None):
        self._token = os.getenv(token_env, "")
        self._database_ids = database_ids or []
        self._page_ids = page_ids or []

    def _get_client(self) -> httpx.Client:
        return httpx.Client(
            headers={
                "Authorization": f"Bearer {self._token}",
                "Notion-Version": "2022-06-28",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

    def _fetch_database_pages(self, client: httpx.Client, db_id: str) -> list[dict]:
        pages = []
        url = f"https://api.notion.com/v1/databases/{db_id}/query"
        body = {}
        while True:
            resp = client.post(url, json=body)
            resp.raise_for_status()
            data = resp.json()
            pages.extend(data.get("results", []))
            if not data.get("has_more"):
                break
            body["start_cursor"] = data.get("next_cursor")
        return pages

    def _fetch_page_blocks(self, client: httpx.Client, page_id: str) -> str:
        """Fetch all blocks of a page and extract text."""
        url = f"https://api.notion.com/v1/blocks/{page_id}/children"
        texts = []
        params = {"page_size": 100}
        while True:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            for block in data.get("results", []):
                text = self._extract_block_text(block)
                if text:
                    texts.append(text)
            if not data.get("has_more"):
                break
            params["start_cursor"] = data.get("next_cursor")
        return "\n".join(texts)

    def _extract_block_text(self, block: dict) -> str:
        """Extract plain text from a Notion block."""
        block_type = block.get("type", "")
        if not block_type or block_type not in block:
            return ""
        content = block[block_type]
        rich_text = content.get("rich_text", [])
        return "".join(t.get("plain_text", "") for t in rich_text)

    def _extract_title(self, page: dict) -> str:
        """Extract page title."""
        props = page.get("properties", {})
        for prop in props.values():
            if prop.get("type") == "title":
                title_rich = prop.get("title", [])
                return "".join(t.get("plain_text", "") for t in title_rich)
        return "Untitled"

    def ingest(self) -> Iterator[Document]:
        if not self._token:
            raise ValueError("Notion token not found. Set NOTION_TOKEN environment variable.")

        client = self._get_client()
        try:
            # Fetch from databases
            for db_id in self._database_ids:
                try:
                    pages = self._fetch_database_pages(client, db_id)
                except Exception as e:
                    print(f"Warning: Failed to fetch Notion database {db_id}: {e}")
                    continue
                for page in pages:
                    page_id = page.get("id", "")
                    title = self._extract_title(page)
                    content = self._fetch_page_blocks(client, page_id)
                    if not content.strip():
                        continue
                    url = page.get("url", "")
                    yield Document(
                        content=content,
                        source=url,
                        title=title,
                        metadata={"source": url, "title": title, "type": "notion", "page_id": page_id},
                    )

            # Fetch individual pages
            for page_id in self._page_ids:
                try:
                    resp = client.get(f"https://api.notion.com/v1/pages/{page_id}")
                    resp.raise_for_status()
                    page = resp.json()
                    title = self._extract_title(page)
                    content = self._fetch_page_blocks(client, page_id)
                    url = page.get("url", "")
                    yield Document(
                        content=content,
                        source=url,
                        title=title,
                        metadata={"source": url, "title": title, "type": "notion", "page_id": page_id},
                    )
                except Exception as e:
                    print(f"Warning: Failed to fetch Notion page {page_id}: {e}")
        finally:
            client.close()
