"""Projects module - manages projects and their document generation versions."""

from ai_docgen.projects.models import Project, ProjectVersion
from ai_docgen.projects.registry import ProjectRegistry, get_project_registry

__all__ = ["Project", "ProjectVersion", "ProjectRegistry", "get_project_registry"]
