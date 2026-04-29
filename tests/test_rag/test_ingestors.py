"""Tests for local file ingestor."""

import tempfile
from pathlib import Path

from ai_docgen.rag.ingestors.local_file import LocalFileIngestor


def test_local_file_ingest(tmp_path):
    (tmp_path / "doc.md").write_text("# Hello\nThis is a test document.")
    (tmp_path / "code.py").write_text("def hello(): pass")
    (tmp_path / "skip.bin").write_bytes(b"\x00\x01\x02")

    ingestor = LocalFileIngestor(path=str(tmp_path))
    docs = list(ingestor.ingest())
    assert len(docs) == 2
    titles = {d.title for d in docs}
    assert "doc.md" in titles
    assert "code.py" in titles


def test_local_file_ingest_single_file(tmp_path):
    f = tmp_path / "readme.md"
    f.write_text("# README\nSome content.")
    ingestor = LocalFileIngestor(path=str(f))
    docs = list(ingestor.ingest())
    assert len(docs) == 1
    assert docs[0].title == "readme.md"


def test_local_file_ingest_skips_git(tmp_path):
    (tmp_path / "file.md").write_text("content")
    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    (git_dir / "config").write_text("git config")

    ingestor = LocalFileIngestor(path=str(tmp_path))
    docs = list(ingestor.ingest())
    assert len(docs) == 1
    assert docs[0].title == "file.md"
