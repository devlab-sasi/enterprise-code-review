import pytest

from services.execution_context import ExecutionContext


def test_missing_workspace(monkeypatch):

    monkeypatch.setenv("ECR_MODE", "normal")

    monkeypatch.delenv(
        "ECR_TARGET_WORKSPACE",
        raising=False,
    )

    with pytest.raises(PermissionError):
        ExecutionContext()


def test_normal_mode_blocks_remediation(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv(
        "ECR_TARGET_WORKSPACE",
        str(tmp_path),
    )

    monkeypatch.setenv("ECR_MODE", "normal")

    context = ExecutionContext()

    with pytest.raises(PermissionError):
        context.require_remediation()


def test_review_mode_blocks_remediation(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv(
        "ECR_TARGET_WORKSPACE",
        str(tmp_path),
    )

    monkeypatch.setenv(
        "ECR_REVIEW_WORKSPACE",
        str(tmp_path),
    )

    monkeypatch.setenv("ECR_MODE", "review")

    context = ExecutionContext()

    with pytest.raises(PermissionError):
        context.require_remediation()


def test_invalid_execution_mode(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv(
        "ECR_TARGET_WORKSPACE",
        str(tmp_path),
    )

    monkeypatch.setenv("ECR_MODE", "invalid")

    with pytest.raises(PermissionError):
        ExecutionContext()


def test_missing_remediation_session(
    tmp_path,
    monkeypatch,
):

    monkeypatch.setenv(
        "ECR_TARGET_WORKSPACE",
        str(tmp_path),
    )

    monkeypatch.setenv(
        "ECR_MODE",
        "remediation",
    )

    monkeypatch.delenv(
        "ECR_REMEDIATION_CONTEXT",
        raising=False,
    )

    context = ExecutionContext()

    with pytest.raises(PermissionError):
        context.require_remediation()
