import json
import subprocess

import pytest

from scripts import session_manager


def git(repo, *args):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


@pytest.fixture
def session_args(tmp_path, monkeypatch):

    monkeypatch.setattr(
        session_manager,
        "SESSION_ROOT",
        tmp_path / "runtime",
    )

    original = tmp_path / "original"
    original.mkdir()

    git(original, "init")
    git(original, "config", "user.name", "Test")
    git(original, "config", "user.email", "test@example.com")

    (original / "app.py").write_text("value = 1\n")
    (original / "pyproject.toml").write_text("[project]\nname = 'demo'\n")
    (original / ".gitignore").write_text("/reports/\n")

    git(original, "add", ".")
    git(original, "commit", "-m", "Initial commit")

    base_commit = git(original, "rev-parse", "HEAD")

    worktree = tmp_path / "worktree"

    git(
        original,
        "worktree",
        "add",
        "--detach",
        str(worktree),
        base_commit,
    )

    reports = original / "reports"
    reports.mkdir()

    report = reports / "review-001.json"

    report.write_text(
        json.dumps(
            {
                "findings": [
                    {
                        "finding_id": "SEC-001",
                        "file": "app.py",
                        "status": "open",
                    }
                ]
            }
        )
    )

    yield {
        "remediation_id": "test-001",
        "original_workspace": original,
        "worktree": worktree,
        "base_commit": base_commit,
        "report_path": report,
        "approved_findings": ["SEC-001"],
        "approved_files": ["app.py"],
        "approved_projects": [
            {
                "language": "python",
                "manifest": "pyproject.toml",
                "test_manifest": None,
                "allowed_operations": ["format", "check_formatting", "lint", "test"],
            }
        ],
        "auto_format": True,
    }

    git(
        original,
        "worktree",
        "remove",
        "--force",
        str(worktree),
    )


def test_automatic_session_creation(session_args):

    result = session_manager.create_session(**session_args)

    root = session_manager.SESSION_ROOT

    assert (root / "sessions").is_dir()
    assert (root / "audit").is_dir()

    session_file = root / "sessions/test-001.json"

    assert session_file.exists()

    context = json.loads(session_file.read_text())

    assert context["status"] == "approved"
    assert context["approved_files"] == ["app.py"]
    assert context["approved_projects"] == session_args["approved_projects"]
    assert context["auto_format"] is True
    assert "launch_command" in result


def test_duplicate_session_rejected(session_args):

    session_manager.create_session(**session_args)

    with pytest.raises(FileExistsError):
        session_manager.create_session(**session_args)


def test_unknown_finding_rejected(session_args):

    session_args["approved_findings"] = ["SEC-999"]

    with pytest.raises(ValueError, match="Unknown finding"):
        session_manager.create_session(**session_args)


def test_invalid_file_rejected(session_args):

    session_args["approved_files"] = ["../app.py"]

    with pytest.raises(ValueError):
        session_manager.create_session(**session_args)


def test_commit_mismatch_rejected(session_args):

    session_args["base_commit"] = "invalid-commit"

    with pytest.raises(ValueError):
        session_manager.create_session(**session_args)
