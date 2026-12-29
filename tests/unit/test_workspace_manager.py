import subprocess
from pathlib import Path

import pytest

from scripts.workspace_manager import create_worktree


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


@pytest.fixture
def repository(tmp_path):
    repo = tmp_path / "sample-repo"
    repo.mkdir()

    git(repo, "init")
    git(repo, "config", "user.name", "Test User")
    git(repo, "config", "user.email", "test@example.com")

    (repo / "app.py").write_text("value = 1\n")

    git(repo, "add", ".")
    git(repo, "commit", "-m", "Initial commit")

    return repo


def test_create_worktree(repository):
    result = create_worktree(repository)

    worktree = Path(result["worktree"])

    assert worktree.exists()
    assert (worktree / "app.py").exists()
    assert result["status"] == "created"


def test_original_workspace_unchanged(repository):
    result = create_worktree(repository)

    worktree = Path(result["worktree"])

    (worktree / "app.py").write_text("value = 2\n")

    assert (repository / "app.py").read_text() == "value = 1\n"

    assert git(repository, "status", "--porcelain") == ""


def test_reject_dirty_workspace(repository):
    (repository / "app.py").write_text("value = 3\n")

    with pytest.raises(
        RuntimeError,
        match="uncommitted changes",
    ):
        create_worktree(repository)


def test_reject_untracked_files(repository):
    (repository / "untracked.txt").write_text("test")

    with pytest.raises(RuntimeError):
        create_worktree(repository)
