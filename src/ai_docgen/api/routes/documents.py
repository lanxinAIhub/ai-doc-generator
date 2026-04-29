"""Documents download endpoint."""

from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ai_docgen.api.routes.utils import safe_path
from ai_docgen.task_manager import get_task_manager

router = APIRouter()


def _format_task_time(created_at: str | None) -> str:
    """Format task created_at ISO string to compact datetime like 20260410_143022."""
    if not created_at:
        return "unknown"
    # "2026-04-10T14:30:22+00:00" → "20260410_143022"
    try:
        date_part = created_at[:10].replace("-", "")  # "20260410"
        time_part = created_at[11:19].replace(":", "")  # "143022"
        return f"{date_part}_{time_part}"
    except (IndexError, ValueError):
        return "unknown"


@router.get("/documents/{task_id}/{format}")
async def download_document(task_id: str, format: str):
    """Download the combined document in the specified format."""
    manager = get_task_manager()
    task = manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    if task.status.value != "completed":
        raise HTTPException(status_code=400, detail=f"Task is {task.status.value}, not completed")

    output_dir = Path(task.output_dir)

    # Find the full document file (could be English or Chinese name)
    format_ext_map = {
        "markdown": ".md",
        "md": ".md",
        "html": ".html",
        "pdf": ".pdf",
    }

    if format not in format_ext_map:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}. Use: markdown, html, pdf")

    ext = format_ext_map[format]

    # Try to find the file — could be full_document.ext or 完整文档.ext
    candidates = [f for f in output_dir.iterdir()
                  if f.is_file() and f.suffix == ext and
                  ("full_document" in f.name or "完整文档" in f.name)]

    if not candidates:
        raise HTTPException(status_code=404, detail=f"No {ext} document found for task {task_id}")

    file_path = candidates[0]
    task_time = _format_task_time(task.created_at)
    download_name = f"{task_id}_{task_time}_{file_path.stem}{ext}"

    return FileResponse(
        path=str(file_path),
        filename=download_name,
        media_type={
            ".md": "text/markdown",
            ".html": "text/html",
            ".pdf": "application/pdf",
        }[ext],
    )


@router.get("/tasks/{task_id}/files")
async def list_task_files(task_id: str):
    """List all generated files for a task."""
    manager = get_task_manager()
    task = manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    output_dir = Path(task.output_dir)
    if not output_dir.exists():
        return {"files": []}

    files = []
    for f in sorted(output_dir.iterdir()):
        if f.is_file():
            # Generate a readable display name by stripping the numeric prefix
            display_name = f.stem
            if display_name[:2].isdigit() and display_name[2] == "_":
                display_name = display_name[3:]
            files.append({
                "name": f.name,
                "display_name": display_name,
                "size": f.stat().st_size,
                "format": f.suffix.lstrip("."),
            })

    return {"files": files}


@router.get("/tasks/{task_id}/files/{filename}/content")
async def get_file_content(task_id: str, filename: str):
    """Get file content as plain text for preview."""
    manager = get_task_manager()
    task = manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    output_dir = Path(task.output_dir)
    file_path = output_dir / filename

    if not safe_path(file_path, output_dir):
        raise HTTPException(status_code=404, detail=f"File {filename} not found")

    return FileResponse(
        path=str(file_path),
        media_type="text/plain; charset=utf-8",
    )


@router.get("/tasks/{task_id}/files/{filename}/download")
async def download_single_file(task_id: str, filename: str):
    """Download a single generated file."""
    manager = get_task_manager()
    task = manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task {task_id} not found")

    output_dir = Path(task.output_dir)
    file_path = output_dir / filename

    if not safe_path(file_path, output_dir):
        raise HTTPException(status_code=404, detail=f"File {filename} not found")

    return FileResponse(
        path=str(file_path),
        filename=filename,
    )
