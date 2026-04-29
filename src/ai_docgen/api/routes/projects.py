"""Project endpoints - manages projects and their versions."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ai_docgen.projects.models import Project, ProjectVersion
from ai_docgen.projects.registry import get_project_registry

router = APIRouter()
logger = logging.getLogger(__name__)


def _get_registry():
    return get_project_registry()


# ── Schemas ─────────────────────────────────────────────────────────────

class ProjectCreateRequest(BaseModel):
    name: str = Field(..., description="项目名称")
    description: str = Field("", description="项目描述")


class ProjectUpdateRequest(BaseModel):
    name: str | None = Field(None, description="项目名称")
    description: str | None = Field(None, description="项目描述")


class ProjectResponse(BaseModel):
    id: str
    name: str
    description: str
    category: str
    created_at: str
    updated_at: str
    current_version: int = 0


class ProjectVersionResponse(BaseModel):
    version: int
    project_id: str
    idea: str
    mode: str
    created_at: str
    success: bool
    errors: list[str] = []
    docs: dict[str, str] = {}


def _project_to_response(proj: Project, current_version: int = 0) -> ProjectResponse:
    return ProjectResponse(
        id=proj.id,
        name=proj.name,
        description=proj.description,
        category=proj.category,
        created_at=proj.created_at,
        updated_at=proj.updated_at,
        current_version=current_version,
    )


# ── Routes: Projects ────────────────────────────────────────────────────

@router.get("/projects", response_model=list[ProjectResponse])
async def list_projects():
    """List all projects."""
    reg = _get_registry()
    projects = reg.list_projects()
    registry_data = reg._registry()
    result = []
    for proj in projects:
        current_version = registry_data.get(proj.id, {}).get("current_version", 0)
        result.append(_project_to_response(proj, current_version))
    return result


@router.post("/projects", response_model=ProjectResponse)
async def create_project(req: ProjectCreateRequest):
    """Create a new project."""
    reg = _get_registry()
    project = reg.create_project(name=req.name, description=req.description)
    return _project_to_response(project)


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(project_id: str):
    """Get a project by ID."""
    reg = _get_registry()
    project = reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    latest = reg.get_latest_version(project_id)
    current_version = latest.version if latest else 0
    return _project_to_response(project, current_version)


@router.put("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(project_id: str, req: ProjectUpdateRequest):
    """Update a project."""
    reg = _get_registry()
    project = reg.update_project(project_id, name=req.name, description=req.description)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    latest = reg.get_latest_version(project_id)
    current_version = latest.version if latest else 0
    return _project_to_response(project, current_version)


@router.delete("/projects/{project_id}")
async def delete_project(project_id: str):
    """Delete a project and all its versions."""
    reg = _get_registry()
    success = reg.delete_project(project_id)
    if not success:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    return {"message": "Project deleted successfully"}


# ── Routes: Project Versions ────────────────────────────────────────────

@router.get("/projects/{project_id}/versions", response_model=list[ProjectVersionResponse])
async def list_versions(project_id: str):
    """List all versions of a project."""
    reg = _get_registry()
    project = reg.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail=f"Project {project_id} not found")
    versions = reg.list_versions(project_id)
    return [
        ProjectVersionResponse(
            version=v.version,
            project_id=v.project_id,
            idea=v.idea,
            mode=v.mode,
            created_at=v.created_at,
            success=v.success,
            errors=v.errors,
            docs=v.docs,
        )
        for v in versions
    ]


@router.get("/projects/{project_id}/versions/{version}", response_model=ProjectVersionResponse)
async def get_version(project_id: str, version: int):
    """Get a specific version."""
    reg = _get_registry()
    v = reg.get_version(project_id, version)
    if not v:
        raise HTTPException(status_code=404, detail=f"Version {version} not found")
    return ProjectVersionResponse(
        version=v.version,
        project_id=v.project_id,
        idea=v.idea,
        mode=v.mode,
        created_at=v.created_at,
        success=v.success,
        errors=v.errors,
        docs=v.docs,
    )


@router.get("/projects/{project_id}/versions/latest", response_model=ProjectVersionResponse)
async def get_latest_version(project_id: str):
    """Get the latest version of a project."""
    reg = _get_registry()
    v = reg.get_latest_version(project_id)
    if not v:
        raise HTTPException(status_code=404, detail=f"No versions found for project {project_id}")
    return ProjectVersionResponse(
        version=v.version,
        project_id=v.project_id,
        idea=v.idea,
        mode=v.mode,
        created_at=v.created_at,
        success=v.success,
        errors=v.errors,
        docs=v.docs,
    )
