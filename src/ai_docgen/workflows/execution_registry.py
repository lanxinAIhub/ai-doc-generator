"""Workflow execution registry - stores execution history/versions."""

from __future__ import annotations

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Default base directory for workflow data
DEFAULT_WORKFLOW_DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "workflows"


class WorkflowExecutionRegistry:
    """Manages workflow execution history/versions.

    Storage structure:
        data/workflows/
            executions/
                {execution_id}.json   # Execution result with all outputs
            registry.json           # Index of all executions

    Each execution represents a "version" - the result of running a workflow.
    """

    def __init__(self, base_dir: Path | None = None):
        self.base_dir = base_dir or DEFAULT_WORKFLOW_DATA_DIR
        self.executions_dir = self.base_dir / "executions"
        self.executions_dir.mkdir(parents=True, exist_ok=True)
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

    def create_execution(
        self,
        workflow_id: str,
        project_id: str,
        workflow_name: str,
        workflow_version: int,
        idea: str,
        language: str,
        node_outputs: dict[str, str] | None = None,
        status: str = "pending",
        errors: list[str] | None = None,
        mode: str = "full",
        previous_execution_id: str | None = None,
        execution_params: dict[str, str] | None = None,
    ) -> str:
        """Create a new execution record."""
        execution_id = uuid.uuid4().hex[:8]
        now = datetime.now(timezone.utc).isoformat()

        execution = {
            "id": execution_id,
            "workflow_id": workflow_id,
            "project_id": project_id,
            "workflow_name": workflow_name,
            "workflow_version": workflow_version,
            "idea": idea,
            "language": language,
            "mode": mode,
            "status": status,
            "created_at": now,
            "completed_at": "",
            "node_outputs": node_outputs or {},
            "node_logs": [],
            "execution_params": execution_params or {},
            "errors": errors or [],
            "success": True,
            "previous_execution_id": previous_execution_id,
        }

        # Save execution data
        execution_path = self.executions_dir / f"{execution_id}.json"
        with open(execution_path, "w", encoding="utf-8") as f:
            json.dump(execution, f, ensure_ascii=False, indent=2)

        # Update registry
        registry = self._registry()
        registry[execution_id] = {
            "id": execution_id,
            "workflow_id": workflow_id,
            "project_id": project_id,
            "workflow_name": workflow_name,
            "workflow_version": workflow_version,
            "idea": idea[:100] + "..." if len(idea) > 100 else idea,
            "status": status,
            "created_at": now,
            "success": True,
            "duration": 0,
        }
        self._save_registry(registry)

        logger.info("Created execution %s for workflow %s", execution_id, workflow_id)
        return execution_id

    def get_execution(self, execution_id: str) -> dict[str, Any] | None:
        """Get full execution details."""
        execution_path = self.executions_dir / f"{execution_id}.json"
        if not execution_path.is_file():
            return None

        with open(execution_path, encoding="utf-8") as f:
            return json.load(f)

    def update_execution(
        self,
        execution_id: str,
        status: str | None = None,
        node_outputs: dict[str, str] | None = None,
        node_logs: list[dict[str, Any]] | None = None,
        execution_params: dict[str, str] | None = None,
        errors: list[str] | None = None,
        success: bool | None = None,
    ) -> bool:
        """Update execution result."""
        execution = self.get_execution(execution_id)
        if not execution:
            return False

        if status is not None:
            execution["status"] = status
        if node_outputs is not None:
            execution["node_outputs"] = node_outputs
        if node_logs is not None:
            execution["node_logs"] = node_logs
        if execution_params is not None:
            execution["execution_params"] = execution_params
        if errors is not None:
            execution["errors"] = errors
        if success is not None:
            execution["success"] = success

        if status in ("completed", "failed", "completed_with_errors"):
            execution["completed_at"] = datetime.now(timezone.utc).isoformat()
            # Calculate duration
            if execution.get("started_at"):
                start = datetime.fromisoformat(execution["started_at"].replace("Z", "+00:00"))
                end = datetime.fromisoformat(execution["completed_at"].replace("Z", "+00:00"))
                duration = (end - start).total_seconds()
                execution["duration"] = duration

        # Save updated execution
        execution_path = self.executions_dir / f"{execution_id}.json"
        with open(execution_path, "w", encoding="utf-8") as f:
            json.dump(execution, f, ensure_ascii=False, indent=2)

        # Update registry
        registry = self._registry()
        if execution_id in registry:
            registry[execution_id]["status"] = execution["status"]
            registry[execution_id]["success"] = execution["success"]
            if execution.get("completed_at"):
                registry[execution_id]["completed_at"] = execution["completed_at"]
            if execution.get("duration"):
                registry[execution_id]["duration"] = execution["duration"]
            self._save_registry(registry)

        return True

    def pause_execution(self, execution_id: str) -> bool:
        """Pause a running execution."""
        return self.update_execution(execution_id, status="paused")

    def resume_execution(self, execution_id: str) -> bool:
        """Resume a paused execution."""
        return self.update_execution(execution_id, status="running")

    def cancel_execution(self, execution_id: str) -> bool:
        """Cancel an execution."""
        return self.update_execution(execution_id, status="cancelled", success=False)

    def list_executions(
        self,
        workflow_id: str | None = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """List executions, optionally filtered by workflow_id."""
        registry = self._registry()
        executions = []

        for exec_id, meta in registry.items():
            if workflow_id and meta.get("workflow_id") != workflow_id:
                continue
            executions.append(meta)

        # Sort by created_at descending
        executions.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return executions[:limit]

    def get_latest_execution(self, workflow_id: str) -> dict[str, Any] | None:
        """Get the latest execution for a workflow."""
        executions = self.list_executions(workflow_id=workflow_id, limit=1)
        if not executions:
            return None

        # Get full execution details
        exec_id = executions[0]["id"]
        return self.get_execution(exec_id)

    def get_previous_execution(self, workflow_id: str, current_execution_id: str) -> dict[str, Any] | None:
        """Get the previous execution for a workflow (for incremental mode)."""
        executions = self.list_executions(workflow_id=workflow_id)
        for i, exec in enumerate(executions):
            if exec["id"] == current_execution_id and i + 1 < len(executions):
                return self.get_execution(executions[i + 1]["id"])
        return None

    def delete_execution(self, execution_id: str) -> bool:
        """Delete an execution."""
        execution_path = self.executions_dir / f"{execution_id}.json"
        if execution_path.is_file():
            execution_path.unlink()

        registry = self._registry()
        if execution_id in registry:
            del registry[execution_id]
            self._save_registry(registry)

        logger.info("Deleted execution %s", execution_id)
        return True

    def compare_executions(self, exec_a_id: str, exec_b_id: str) -> dict[str, Any]:
        """Compare two executions and return diff."""
        exec_a = self.get_execution(exec_a_id)
        exec_b = self.get_execution(exec_b_id)

        if not exec_a or not exec_b:
            return {"error": "Execution not found"}

        diffs = []
        all_nodes = set(exec_a.get("node_outputs", {}).keys()) | set(exec_b.get("node_outputs", {}).keys())

        for node_id in all_nodes:
            output_a = exec_a.get("node_outputs", {}).get(node_id, "")
            output_b = exec_b.get("node_outputs", {}).get(node_id, "")

            # Simple text diff
            from difflib import SequenceMatcher
            matcher = SequenceMatcher(None, output_a, output_b)
            similarity = matcher.ratio()

            diffs.append({
                "node_id": node_id,
                "in_a": bool(output_a),
                "in_b": bool(output_b),
                "changed": output_a != output_b,
                "similarity": similarity,
            })

        return {
            "execution_a": exec_a_id,
            "execution_b": exec_b_id,
            "workflow_id": exec_a.get("workflow_id"),
            "project_id": exec_a.get("project_id"),
            "workflow_name": exec_a.get("workflow_name"),
            "diffs": diffs,
        }

    def get_workflow_stats(self, workflow_id: str) -> dict[str, Any]:
        """Get statistics for a workflow."""
        executions = self.list_executions(workflow_id=workflow_id, limit=100)

        if not executions:
            return {
                "total_executions": 0,
                "success_rate": 0,
                "avg_duration": 0,
                "avg_nodes": 0,
            }

        total = len(executions)
        successes = sum(1 for e in executions if e.get("success", False))
        durations = [e.get("duration", 0) for e in executions if e.get("duration", 0) > 0]
        avg_duration = sum(durations) / len(durations) if durations else 0

        return {
            "total_executions": total,
            "success_count": successes,
            "failure_count": total - successes,
            "success_rate": round((successes / total) * 100, 1) if total > 0 else 0,
            "avg_duration": round(avg_duration, 1),
            "min_duration": min(durations) if durations else 0,
            "max_duration": max(durations) if durations else 0,
        }

    def get_project_stats(self, project_id: str) -> dict[str, Any]:
        """Get aggregated statistics for a project."""
        registry = self._registry()
        project_executions = [
            meta for exec_id, meta in registry.items()
            if meta.get("project_id") == project_id
        ]

        if not project_executions:
            return {
                "total_executions": 0,
                "workflows_executed": 0,
                "success_rate": 0,
            }

        total = len(project_executions)
        successes = sum(1 for e in project_executions if e.get("success", False))
        workflows = set(e.get("workflow_id") for e in project_executions)

        return {
            "total_executions": total,
            "workflows_executed": len(workflows),
            "success_count": successes,
            "failure_count": total - successes,
            "success_rate": round((successes / total) * 100, 1) if total > 0 else 0,
        }
