"""Feishu (Lark) API ingestor."""

from __future__ import annotations

import os
from typing import Iterator

import httpx

from ai_docgen.rag.ingestors.base import Document


class FeishuIngestor:
    """Ingests documents from Feishu/Lark via API."""

    def __init__(self, app_id_env: str = "FEISHU_APP_ID",
                 app_secret_env: str = "FEISHU_APP_SECRET",
                 space_ids: list[str] | None = None):
        self._app_id = os.getenv(app_id_env, "")
        self._app_secret = os.getenv(app_secret_env, "")
        self._space_ids = space_ids or []

    def _get_tenant_token(self) -> str:
        resp = httpx.post(
            "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
            json={"app_id": self._app_id, "app_secret": self._app_secret},
        )
        resp.raise_for_status()
        return resp.json()["tenant_access_token"]

    def _get_client(self) -> tuple[httpx.Client, str]:
        token = self._get_tenant_token()
        client = httpx.Client(
            headers={"Authorization": f"Bearer {token}"},
            timeout=30.0,
        )
        return client, token

    def _fetch_space_nodes(self, client: httpx.Client, space_id: str) -> list[dict]:
        nodes = []
        url = f"https://open.feishu.cn/open-apis/wiki/v2/spaces/{space_id}/nodes"
        params = {"page_size": 50}
        while True:
            resp = client.get(url, params=params)
            resp.raise_for_status()
            data = resp.json().get("data", {})
            nodes.extend(data.get("items", []))
            page_token = data.get("page_token")
            if not page_token:
                break
            params["page_token"] = page_token
        return nodes

    def _fetch_doc_content(self, client: httpx.Client, doc_token: str) -> str:
        resp = client.get(
            f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_token}/raw_content",
        )
        resp.raise_for_status()
        data = resp.json().get("data", {})
        return data.get("content", "")

    def ingest(self) -> Iterator[Document]:
        if not self._app_id or not self._app_secret:
            raise ValueError(
                "Feishu credentials not found. Set FEISHU_APP_ID and FEISHU_APP_SECRET."
            )

        client, _ = self._get_client()
        try:
            for space_id in self._space_ids:
                try:
                    nodes = self._fetch_space_nodes(client, space_id)
                except Exception as e:
                    print(f"Warning: Failed to fetch Feishu space {space_id}: {e}")
                    continue
                for node in nodes:
                    title = node.get("title", "")
                    obj_token = node.get("obj_token", "")
                    obj_type = node.get("obj_type", "")
                    if obj_type != "doc" and obj_type != "docx":
                        continue
                    try:
                        content = self._fetch_doc_content(client, obj_token)
                    except Exception:
                        continue
                    if not content.strip():
                        continue
                    url = node.get("url", "")
                    yield Document(
                        content=content,
                        source=url,
                        title=title,
                        metadata={
                            "source": url,
                            "title": title,
                            "type": "feishu",
                            "space_id": space_id,
                            "node_token": node.get("node_token", ""),
                        },
                    )
        finally:
            client.close()
