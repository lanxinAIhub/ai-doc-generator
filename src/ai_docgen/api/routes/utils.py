"""Shared utilities for API route handlers."""

from __future__ import annotations

from pathlib import Path


def safe_path(file_path: Path, base_path: Path) -> bool:
    """Check if file_path is a file within base_path (prevents path traversal).

    Returns True if safe, False otherwise.
    """
    try:
        return file_path.is_file() and file_path.resolve().is_relative_to(base_path.resolve())
    except (ValueError, OSError):
        return False
