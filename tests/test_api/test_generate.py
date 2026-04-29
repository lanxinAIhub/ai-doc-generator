"""Tests for FastAPI endpoints."""

from unittest.mock import patch
from fastapi.testclient import TestClient

from ai_docgen.api.app import create_app


client = TestClient(create_app())


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_task_not_found():
    resp = client.get("/api/tasks/nonexistent")
    assert resp.status_code == 404


def test_knowledge_sources():
    resp = client.get("/api/knowledge/sources")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_generate_endpoint():
    resp = client.post("/api/generate", json={"idea": "Build a simple todo app"})
    assert resp.status_code == 200
    data = resp.json()
    assert "task_id" in data
    assert data["status"] == "running"
