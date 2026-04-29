"""Background task manager — tracks pipeline execution status with disk persistence."""

from __future__ import annotations

import json
import uuid
import threading
import atexit
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Task:
    id: str
    status: TaskStatus = TaskStatus.PENDING
    progress: str = ""
    step: int = 0
    total_steps: int = 0
    outputs: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    output_dir: str = ""
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    # Project association (set when task is created via project generation)
    project_id: str = ""
    project_name: str = ""
    version: int = 0
    model: str = ""


def _task_to_dict(t: Task) -> dict:
    d = asdict(t)
    d["status"] = t.status.value
    return d


def _dict_to_task(d: dict) -> Task:
    d = dict(d)
    d["status"] = TaskStatus(d.get("status", "pending"))
    return Task(**d)


class TaskManager:
    """In-process task tracker with file-based persistence."""

    _TASKS_FILE = "data/tasks_history.json"

    def __init__(self, max_workers: int = 4):
        self._tasks: dict[str, Task] = {}
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._lock = threading.Lock()
        self._loaded = False
        self._save_pending = False
        # Register shutdown hook
        atexit.register(self._flush)
        # Load persisted tasks on startup
        self._load()

    # ── persistence ────────────────────────────────────────────────

    def _tasks_file(self) -> Path:
        return Path(self._TASKS_FILE)

    def _load(self) -> None:
        """Load tasks from disk on startup."""
        if self._loaded:
            return
        path = self._tasks_file()
        if path.is_file():
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                with self._lock:
                    for d in data:
                        t = _dict_to_task(d)
                        self._tasks[t.id] = t
            except (json.JSONDecodeError, Exception) as exc:
                import logging
                logging.warning(f"Failed to load tasks from {path}: {exc}")
        self._loaded = True

    def _schedule_save(self) -> None:
        """Debounced save: write async after each update."""
        if self._save_pending:
            return
        self._save_pending = True
        threading.Thread(target=self._flush, daemon=True).start()

    def _flush(self) -> None:
        """Synchronously write all tasks to disk."""
        self._save_pending = False
        path = self._tasks_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            tasks = [_task_to_dict(t) for t in self._tasks.values()]
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(tasks, f, ensure_ascii=False, indent=2)
        except Exception as exc:
            import logging
            logging.warning(f"Failed to write tasks to {path}: {exc}")

    # ── task operations ────────────────────────────────────────────

    def create_task(
        self,
        output_dir: str = "./output",
        project_id: str = "",
        project_name: str = "",
        version: int = 0,
        model: str = "",
    ) -> Task:
        task_id = str(uuid.uuid4())[:8]
        task = Task(
            id=task_id,
            output_dir=output_dir,
            project_id=project_id,
            project_name=project_name,
            version=version,
            model=model,
        )
        with self._lock:
            self._tasks[task_id] = task
        self._schedule_save()
        return task

    def get_task(self, task_id: str) -> Task | None:
        return self._tasks.get(task_id)

    def run_pipeline(self, task_id: str, fn: Callable[[Task], Any]) -> None:
        """Run a function in a background thread, updating task status."""
        task = self._tasks.get(task_id)
        if not task:
            return

        def _run():
            with self._lock:
                task.status = TaskStatus.RUNNING
                task.progress = "Starting"
            self._schedule_save()
            try:
                result = fn(task)
                with self._lock:
                    task.status = TaskStatus.COMPLETED
                    task.progress = "Complete"
                    task.outputs = result if isinstance(result, dict) else {}
            except Exception as e:
                with self._lock:
                    task.status = TaskStatus.FAILED
                    task.error = str(e)
            self._schedule_save()

        self._executor.submit(_run)

    def update_progress(self, task_id: str, agent_name: str, step: int, total: int):
        task = self._tasks.get(task_id)
        if task:
            task.step = step
            task.total_steps = total
            task.progress = f"{agent_name} ({step}/{total})"
            self._schedule_save()

    def list_tasks(self) -> list[Task]:
        return list(self._tasks.values())

    def delete_task(self, task_id: str) -> bool:
        """Remove a task from history."""
        with self._lock:
            if task_id in self._tasks:
                del self._tasks[task_id]
                self._schedule_save()
                return True
        return False


# Global singleton
_manager = TaskManager()


def get_task_manager() -> TaskManager:
    return _manager
