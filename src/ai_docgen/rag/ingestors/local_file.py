"""Local file system ingestor."""

from __future__ import annotations

import fnmatch
from pathlib import Path
from typing import Iterator

from ai_docgen.rag.ingestors.base import Document

# File extensions we can parse as text
TEXT_EXTENSIONS = {
    ".md", ".txt", ".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs",
    ".java", ".kt", ".c", ".cpp", ".h", ".hpp", ".cs", ".rb", ".php",
    ".sh", ".bash", ".zsh", ".yaml", ".yml", ".toml", ".json", ".xml",
    ".html", ".css", ".scss", ".less", ".sql", ".graphql", ".proto",
    ".tf", ".hcl", ".dockerfile", ".env", ".cfg", ".ini", ".conf",
    ".r", ".m", ".swift", ".dart", ".lua", ".pl", ".ex", ".exs",
}

SKIP_DIRS = {
    ".git", "node_modules", "__pycache__", ".venv", "venv",
    "dist", "build", ".tox", ".mypy_cache", ".pytest_cache",
}


class LocalFileIngestor:
    """Ingests files from a local directory."""

    def __init__(self, path: str, patterns: list[str] | None = None,
                 recursive: bool = True):
        self._path = Path(path)
        self._patterns = patterns or ["*"]
        self._recursive = recursive

    def ingest(self) -> Iterator[Document]:
        if self._path.is_file():
            doc = self._read_file(self._path)
            if doc:
                yield doc
            return

        if not self._path.is_dir():
            return

        if self._recursive:
            files = self._walk_directory()
        else:
            files = [
                f for f in self._path.iterdir()
                if f.is_file() and self._matches(f)
            ]

        for file_path in sorted(files):
            doc = self._read_file(file_path)
            if doc:
                yield doc

    def _walk_directory(self) -> Iterator[Path]:
        for root, dirs, files in self._path.walk(top_down=True):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fname in sorted(files):
                fpath = root / fname
                if self._matches(fpath):
                    yield fpath

    def _matches(self, path: Path) -> bool:
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            return False
        return True

    def _read_file(self, path: Path) -> Document | None:
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None
        if not content.strip():
            return None
        rel_path = str(path.relative_to(self._path)) if self._path.is_dir() else path.name
        return Document(
            content=content,
            source=str(path),
            title=rel_path,
            metadata={
                "source": str(path),
                "title": rel_path,
                "file_type": path.suffix,
                "size": len(content),
            },
        )
