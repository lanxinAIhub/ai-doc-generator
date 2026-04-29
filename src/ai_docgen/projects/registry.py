"""Project registry - manages projects on disk."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ai_docgen.projects.models import Project, ProjectVersion

logger = logging.getLogger(__name__)

# Default base directory for project data
DEFAULT_PROJECT_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "projects"


class ProjectRegistry:
    """Manages projects and their versions.

    Storage structure:
        data/projects/
            registry.json      # Project index
            {project_id}/
                project.json   # Project metadata
                versions/
                    v{version}.json  # Version data
    """

    def __init__(self, base_dir: Path | None = None):
        self.base_dir = base_dir or DEFAULT_PROJECT_DATA_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self._registry_path = self.base_dir / "registry.json"

    def _registry(self) -> dict[str, dict]:
        """Load registry index."""
        if self._registry_path.is_file():
            with open(self._registry_path, encoding="utf-8") as f:
                return json.load(f)
        return {}

    def _save_registry(self, data: dict[str, dict]) -> None:
        """Save registry index."""
        self._registry_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._registry_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _project_dir(self, project_id: str) -> Path:
        """Get the project directory."""
        return self.base_dir / project_id

    def _project_path(self, project_id: str) -> Path:
        """Get the project metadata file path."""
        return self._project_dir(project_id) / "project.json"

    def _versions_dir(self, project_id: str) -> Path:
        """Get the versions directory for a project."""
        return self._project_dir(project_id) / "versions"

    def _version_path(self, project_id: str, version: int) -> Path:
        """Get the version file path."""
        return self._versions_dir(project_id) / f"v{version}.json"

    def create_project(
        self,
        name: str,
        description: str = "",
    ) -> Project:
        """Create a new project."""
        project_id = uuid.uuid4().hex[:8]
        now = datetime.now(timezone.utc).isoformat()

        project = Project(
            id=project_id,
            name=name,
            description=description,
            category=f"project_{project_id}",
            created_at=now,
            updated_at=now,
        )

        # Create project directory
        project_dir = self._project_dir(project_id)
        project_dir.mkdir(parents=True, exist_ok=True)
        self._versions_dir(project_id).mkdir(parents=True, exist_ok=True)

        # Save project metadata
        with open(self._project_path(project_id), "w", encoding="utf-8") as f:
            json.dump(project.to_dict(), f, ensure_ascii=False, indent=2)

        # Update registry index
        registry = self._registry()
        registry[project_id] = {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "category": project.category,
            "created_at": project.created_at,
            "updated_at": project.updated_at,
        }
        self._save_registry(registry)

        logger.info("Created project %s", project_id)
        return project

    def get_project(self, project_id: str) -> Project | None:
        """Get a project by ID."""
        project_path = self._project_path(project_id)
        if not project_path.is_file():
            return None

        with open(project_path, encoding="utf-8") as f:
            data = json.load(f)
        return Project.from_dict(data)

    def update_project(
        self,
        project_id: str,
        name: str | None = None,
        description: str | None = None,
    ) -> Project | None:
        """Update a project."""
        existing = self.get_project(project_id)
        if not existing:
            return None

        now = datetime.now(timezone.utc).isoformat()
        if name is not None:
            existing.name = name
        if description is not None:
            existing.description = description
        existing.updated_at = now

        # Save updated project
        with open(self._project_path(project_id), "w", encoding="utf-8") as f:
            json.dump(existing.to_dict(), f, ensure_ascii=False, indent=2)

        # Update registry
        registry = self._registry()
        if project_id in registry:
            registry[project_id]["name"] = existing.name
            registry[project_id]["description"] = existing.description
            registry[project_id]["updated_at"] = existing.updated_at
        self._save_registry(registry)

        return existing

    def delete_project(self, project_id: str) -> bool:
        """Delete a project and all its versions."""
        if not self.get_project(project_id):
            return False

        # Delete project directory
        import shutil
        project_dir = self._project_dir(project_id)
        if project_dir.exists():
            shutil.rmtree(project_dir)

        # Update registry
        registry = self._registry()
        if project_id in registry:
            del registry[project_id]
            self._save_registry(registry)

        logger.info("Deleted project %s", project_id)
        return True

    def list_projects(self) -> list[Project]:
        """List all projects."""
        registry = self._registry()
        return [Project.from_dict(data) for data in registry.values()]

    def save_version(self, version: ProjectVersion) -> ProjectVersion:
        """Save a project version."""
        # Ensure directories exist
        self._project_dir(version.project_id).mkdir(parents=True, exist_ok=True)
        self._versions_dir(version.project_id).mkdir(parents=True, exist_ok=True)

        # Save version
        with open(self._version_path(version.project_id, version.version), "w", encoding="utf-8") as f:
            json.dump(version.to_dict(), f, ensure_ascii=False, indent=2)

        # Update project updated_at and current_version
        project = self.get_project(version.project_id)
        if project:
            now = datetime.now(timezone.utc).isoformat()
            project.updated_at = now
            with open(self._project_path(version.project_id), "w", encoding="utf-8") as f:
                json.dump(project.to_dict(), f, ensure_ascii=False, indent=2)

            registry = self._registry()
            if version.project_id in registry:
                registry[version.project_id]["updated_at"] = now
                # Track current_version to avoid N+1 reads in list_projects
                existing_cv = registry[version.project_id].get("current_version", 0)
                if version.version > existing_cv:
                    registry[version.project_id]["current_version"] = version.version
            self._save_registry(registry)

        return version

    def get_version(self, project_id: str, version: int) -> ProjectVersion | None:
        """Get a specific version."""
        version_path = self._version_path(project_id, version)
        if not version_path.is_file():
            return None

        with open(version_path, encoding="utf-8") as f:
            data = json.load(f)
        return ProjectVersion.from_dict(data)

    def get_latest_version(self, project_id: str) -> ProjectVersion | None:
        """Get the latest version of a project."""
        project = self.get_project(project_id)
        if not project:
            return None

        # Find highest version number
        versions_dir = self._versions_dir(project_id)
        if not versions_dir.exists():
            return None

        version_files = list(versions_dir.glob("v*.json"))
        if not version_files:
            return None

        versions = []
        for vf in version_files:
            try:
                ver = int(vf.stem[1:])  # Remove 'v' prefix
                versions.append(ver)
            except ValueError:
                continue

        if not versions:
            return None

        max_ver = max(versions)
        version_file = versions_dir / f"v{max_ver}.json"
        with open(version_file, encoding="utf-8") as f:
            return ProjectVersion.from_dict(json.load(f))

    def list_versions(self, project_id: str) -> list[ProjectVersion]:
        """List all versions of a project."""
        versions_dir = self._versions_dir(project_id)
        if not versions_dir.exists():
            return []

        version_files = list(versions_dir.glob("v*.json"))
        result = []
        for vf in version_files:
            try:
                with open(vf, encoding="utf-8") as f:
                    data = json.load(f)
                result.append(ProjectVersion.from_dict(data))
            except (ValueError, OSError):
                continue

        return sorted(result, key=lambda x: x.version, reverse=True)


_REGISTRY_INSTANCE: ProjectRegistry | None = None


def get_project_registry() -> ProjectRegistry:
    """Get a cached global project registry instance."""
    global _REGISTRY_INSTANCE
    if _REGISTRY_INSTANCE is None:
        _REGISTRY_INSTANCE = ProjectRegistry()
    return _REGISTRY_INSTANCE
