"""Workflow registry - manages workflow definitions scoped by project."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ai_docgen.workflows.models import WorkflowDefinition, WorkflowNode, WorkflowEdge, WorkflowParameter

logger = logging.getLogger(__name__)

# Default base directory for project/workflow data
DEFAULT_DATA_DIR = Path(__file__).resolve().parents[2] / "data"


class WorkflowRegistry:
    """Manages workflow definitions scoped by project.

    Storage structure:
        data/projects/{project_id}/workflows/
            registry.json           # Workflow index for project
            {workflow_id}.json      # Individual workflow definitions
    """

    def __init__(self, base_dir: Path | None = None):
        self.base_dir = base_dir or DEFAULT_DATA_DIR

    def _workflows_dir(self, project_id: str) -> Path:
        """Get the workflows directory for a project."""
        return self.base_dir / "projects" / project_id / "workflows"

    def _registry_path(self, project_id: str) -> Path:
        """Get the registry file path for a project."""
        return self._workflows_dir(project_id) / "registry.json"

    def _workflow_path(self, project_id: str, workflow_id: str) -> Path:
        """Get the workflow definition file path."""
        return self._workflows_dir(project_id) / f"{workflow_id}.json"

    def _ensure_dirs(self, project_id: str) -> None:
        """Ensure project directories exist."""
        workflows_dir = self._workflows_dir(project_id)
        workflows_dir.mkdir(parents=True, exist_ok=True)

    def _registry(self, project_id: str) -> dict[str, dict]:
        """Load registry index for a project."""
        reg_path = self._registry_path(project_id)
        if reg_path.is_file():
            with open(reg_path, encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_registry(self, project_id: str, data: dict[str, dict]) -> None:
        """Save registry index for a project."""
        self._ensure_dirs(project_id)
        with open(self._registry_path(project_id), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def create_workflow(
        self,
        project_id: str,
        name: str,
        description: str = "",
        tags: list[str] | None = None,
        parameters: list[WorkflowParameter] | None = None,
        nodes: list[WorkflowNode] | None = None,
        edges: list[WorkflowEdge] | None = None,
    ) -> WorkflowDefinition:
        """Create a new workflow in a project."""
        workflow_id = uuid.uuid4().hex[:8]
        now = datetime.now(timezone.utc).isoformat()

        workflow = WorkflowDefinition(
            id=workflow_id,
            name=name,
            project_id=project_id,
            description=description,
            version=1,
            created_at=now,
            updated_at=now,
            nodes=nodes or [],
            edges=edges or [],
            is_preset=False,
            tags=tags or [],
            parameters=parameters or [],
        )

        self._ensure_dirs(project_id)

        # Save workflow definition
        with open(self._workflow_path(project_id, workflow_id), "w", encoding="utf-8") as f:
            json.dump(workflow.to_dict(), f, ensure_ascii=False, indent=2)

        # Update registry index
        registry = self._registry(project_id)
        registry[workflow_id] = {
            "id": workflow.id,
            "name": workflow.name,
            "project_id": workflow.project_id,
            "description": workflow.description,
            "version": workflow.version,
            "created_at": workflow.created_at,
            "updated_at": workflow.updated_at,
            "is_preset": False,
        }
        self._save_registry(project_id, registry)

        logger.info("Created workflow %s in project %s", workflow_id, project_id)
        return workflow

    def get_workflow(self, workflow_id: str, project_id: str = "") -> WorkflowDefinition | None:
        """Get a workflow definition."""
        # First try to find the project_id if not provided
        if not project_id:
            project_id = self._find_project_for_workflow(workflow_id)
            if not project_id:
                return None

        workflow_path = self._workflow_path(project_id, workflow_id)
        if not workflow_path.is_file():
            # Try as preset ID
            from ai_docgen.workflows.presets import get_preset_workflow_by_id
            return get_preset_workflow_by_id(workflow_id)

        with open(workflow_path, encoding="utf-8") as f:
            data = json.load(f)
        return WorkflowDefinition.from_dict(data)

    def _find_project_for_workflow(self, workflow_id: str) -> str | None:
        """Find which project contains a workflow."""
        projects_dir = self.base_dir / "projects"
        if not projects_dir.exists():
            return None

        for project_id in projects_dir.iterdir():
            if project_id.is_dir():
                workflows_dir = project_id / "workflows"
                if (workflows_dir / f"{workflow_id}.json").exists():
                    return project_id.name
        return None

    def update_workflow(
        self,
        workflow_id: str,
        project_id: str,
        name: str | None = None,
        description: str | None = None,
        tags: list[str] | None = None,
        parameters: list[WorkflowParameter] | None = None,
        nodes: list[WorkflowNode] | None = None,
        edges: list[WorkflowEdge] | None = None,
    ) -> WorkflowDefinition | None:
        """Update a workflow (creates a new version)."""
        existing = self.get_workflow(workflow_id, project_id)
        if not existing:
            logger.error("Workflow not found: %s", workflow_id)
            return None

        if existing.is_preset:
            logger.error("Cannot update a preset workflow")
            return None

        # Create new version
        now = datetime.now(timezone.utc).isoformat()
        existing.name = name if name is not None else existing.name
        existing.description = description if description is not None else existing.description
        existing.tags = tags if tags is not None else existing.tags
        existing.parameters = parameters if parameters is not None else existing.parameters
        existing.nodes = nodes if nodes is not None else existing.nodes
        existing.edges = edges if edges is not None else existing.edges
        existing.version += 1
        existing.updated_at = now

        # Save new version
        with open(self._workflow_path(project_id, workflow_id), "w", encoding="utf-8") as f:
            json.dump(existing.to_dict(), f, ensure_ascii=False, indent=2)

        # Update registry index
        registry = self._registry(project_id)
        if workflow_id in registry:
            registry[workflow_id]["version"] = existing.version
            registry[workflow_id]["updated_at"] = now
            if name is not None:
                registry[workflow_id]["name"] = name
            if description is not None:
                registry[workflow_id]["description"] = description
        self._save_registry(project_id, registry)

        logger.info("Updated workflow %s to version %d", workflow_id, existing.version)
        return existing

    def delete_workflow(self, workflow_id: str, project_id: str) -> bool:
        """Delete a workflow."""
        existing = self.get_workflow(workflow_id, project_id)
        if not existing:
            return False

        if existing.is_preset:
            logger.error("Cannot delete a preset workflow")
            return False

        # Delete file
        workflow_path = self._workflow_path(project_id, workflow_id)
        if workflow_path.is_file():
            workflow_path.unlink()

        # Update registry
        registry = self._registry(project_id)
        if workflow_id in registry:
            del registry[workflow_id]
            self._save_registry(project_id, registry)

        logger.info("Deleted workflow %s from project %s", workflow_id, project_id)
        return True

    def list_workflows(self, project_id: str | None = None) -> list[WorkflowDefinition]:
        """List all workflows, optionally filtered by project."""
        if project_id:
            return self._list_project_workflows(project_id)

        # List workflows across all projects
        workflows = []
        projects_dir = self.base_dir / "projects"
        if not projects_dir.exists():
            return workflows

        for project_dir in projects_dir.iterdir():
            if project_dir.is_dir():
                proj_wfs = self._list_project_workflows(project_dir.name)
                workflows.extend(proj_wfs)

        return workflows

    def _list_project_workflows(self, project_id: str) -> list[WorkflowDefinition]:
        """List workflows for a specific project."""
        workflows = []
        registry = self._registry(project_id)
        for workflow_id in registry:
            wf = self.get_workflow(workflow_id, project_id)
            if wf:
                workflows.append(wf)
        return workflows

    def save_workflow(self, workflow: WorkflowDefinition) -> bool:
        """Save a workflow definition."""
        if workflow.is_preset:
            logger.error("Cannot save a preset workflow")
            return False

        project_id = workflow.project_id
        if not project_id:
            logger.error("Cannot save workflow without project_id")
            return False

        self._ensure_dirs(project_id)

        # Save workflow definition
        with open(self._workflow_path(project_id, workflow.id), "w", encoding="utf-8") as f:
            json.dump(workflow.to_dict(), f, ensure_ascii=False, indent=2)

        # Update registry index
        registry = self._registry(project_id)
        registry[workflow.id] = {
            "id": workflow.id,
            "name": workflow.name,
            "project_id": workflow.project_id,
            "description": workflow.description,
            "version": workflow.version,
            "created_at": workflow.created_at,
            "updated_at": workflow.updated_at,
            "is_preset": False,
        }
        self._save_registry(project_id, registry)

        return True


def get_workflow_registry() -> WorkflowRegistry:
    """Get a global workflow registry instance."""
    return WorkflowRegistry()
