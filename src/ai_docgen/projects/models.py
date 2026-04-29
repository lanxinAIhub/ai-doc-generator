"""Project data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


MODE_FULL = "full"
MODE_INCREMENTAL = "incremental"


@dataclass
class Project:
    """Represents a project containing multiple workflows and versions."""
    id: str
    name: str
    description: str = ""
    category: str = ""  # KB category = f"project_{id}"
    created_at: str = ""
    updated_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Project:
        return cls(
            id=data["id"],
            name=data["name"],
            description=data.get("description", ""),
            category=data.get("category", ""),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )


@dataclass
class ProjectVersion:
    """A single version of a project (created by workflow execution)."""
    version: int
    project_id: str
    idea: str = ""
    mode: str = MODE_FULL
    created_at: str = ""
    docs: dict[str, str] = field(default_factory=dict)  # agent_name -> content
    errors: list[str] = field(default_factory=list)
    success: bool = True
    task_id: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "project_id": self.project_id,
            "idea": self.idea,
            "mode": self.mode,
            "created_at": self.created_at,
            "docs": self.docs,
            "errors": self.errors,
            "success": self.success,
            "task_id": self.task_id,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ProjectVersion:
        return cls(
            version=data["version"],
            project_id=data["project_id"],
            idea=data.get("idea", ""),
            mode=data.get("mode", MODE_FULL),
            created_at=data.get("created_at", ""),
            docs=data.get("docs", {}),
            errors=data.get("errors", []),
            success=data.get("success", True),
            task_id=data.get("task_id", ""),
        )


# Short doc keys (used in output filenames and as internal identifiers)
DOC_SHORT_LABELS: dict[str, str] = {
    "urs": "URS",
    "prd": "PRD",
    "fsd": "FSD",
    "hld": "HLD",
    "lld": "LLD",
}

# Agent name → short key mapping
_AGENT_TO_DOC_KEY: dict[str, str] = {
    "requirement_analyzer": "urs",
    "research_agent": "fsd",
    "prd_generator": "prd",
    "tech_design_agent": "hld",
    "docs_agent": "lld",
}

# Short key → agent name mapping
_DOC_KEY_TO_AGENT: dict[str, str] = {v: k for k, v in _AGENT_TO_DOC_KEY.items()}
