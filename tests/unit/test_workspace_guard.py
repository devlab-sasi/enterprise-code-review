import hashlib

import pytest

from services.workspace_guard import WorkspaceGuard


@pytest.fixture
def guard(tmp_path):

    original = tmp_path / "original"
    worktree = tmp_path / "worktree"

    original.mkdir()
    worktree.mkdir()

    report = original / "review.json"
    report.write_text("{}")

    (worktree / "app.py").write_text("value = 1\n")
    (worktree / "main.py").write_text("value = 2\n")

    context = {
        "original_workspace": str(original),
        "worktree": str(worktree),
        "report_path": str(report),
        "report_sha256": hashlib.sha256(report.read_bytes()).hexdigest(),
        "approved_files": ["app.py"],
        "status": "approved",
    }

    return WorkspaceGuard(context)


def test_approved_file(guard):

    target = guard.worktree / "app.py"

    assert guard.validate(str(target)) == target


def test_unapproved_file(guard):

    target = guard.worktree / "main.py"

    with pytest.raises(PermissionError):
        guard.validate(str(target))


def test_original_workspace_blocked(guard):

    target = guard.original_workspace / "app.py"
    target.write_text("value = 1\n")

    with pytest.raises(PermissionError):
        guard.validate(str(target))


def test_relative_path_blocked(guard):

    with pytest.raises(PermissionError):
        guard.validate("app.py")


def test_symlink_escape_blocked(guard):

    outside = guard.original_workspace / "outside.py"
    outside.write_text("value = 1\n")

    target = guard.worktree / "app.py"

    target.unlink()
    target.symlink_to(outside)

    with pytest.raises(PermissionError):
        guard.validate(str(target))


def test_changed_report_blocked(guard):

    report = guard.original_workspace / "review.json"
    report.write_text('{"changed": true}')

    with pytest.raises(PermissionError):
        WorkspaceGuard(guard.context)
