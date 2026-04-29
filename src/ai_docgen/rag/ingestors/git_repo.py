"""Git repository ingestor."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Iterator

from ai_docgen.rag.ingestors.base import Document
from ai_docgen.rag.ingestors.local_file import LocalFileIngestor


class GitRepoIngestor:
    """Clones/pulls a Git repository and ingests its files."""

    def __init__(self, url: str, branch: str = "main",
                 clone_dir: str | None = None, patterns: list[str] | None = None):
        self._url = url
        self._branch = branch
        self._clone_dir = clone_dir or tempfile.mkdtemp(prefix="ai_docgen_git_")
        self._patterns = patterns

    def ingest(self) -> Iterator[Document]:
        import git
        repo_name = self._url.rstrip("/").split("/")[-1].replace(".git", "")
        target = Path(self._clone_dir) / repo_name

        if target.exists() and (target / ".git").is_dir():
            # Pull latest
            repo = git.Repo(str(target))
            repo.remotes.origin.pull()
        else:
            # Clone
            git.Repo.clone_from(self._url, str(target), branch=self._branch)

        # Use local file ingestor on the cloned repo
        local_ingestor = LocalFileIngestor(path=str(target), patterns=self._patterns)
        for doc in local_ingestor.ingest():
            doc.metadata["repo"] = self._url
            doc.metadata["branch"] = self._branch
            yield doc
