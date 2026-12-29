import json
import subprocess
import sys

from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "pre_tool_use.py"


def run_hook(file_path, env, tool="Write"):

    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=json.dumps(
            {
                "tool_name": tool,
                "tool_input": {"file_path": str(file_path)},
            }
        ),
        env=env,
        capture_output=True,
        text=True,
    )


def test_review_report_allowed(tmp_path, monkeypatch):

    import os

    monkeypatch.setenv("ECR_MODE", "review")
    monkeypatch.setenv("ECR_REVIEW_WORKSPACE", str(tmp_path))
    monkeypatch.delenv("ECR_AUDIT_LOG", raising=False)

    result = run_hook(
        tmp_path / "reports/review-001.json",
        os.environ.copy(),
    )

    assert result.returncode == 0


def test_source_write_blocked(tmp_path, monkeypatch):

    import os

    monkeypatch.setenv("ECR_MODE", "review")
    monkeypatch.setenv("ECR_REVIEW_WORKSPACE", str(tmp_path))
    monkeypatch.delenv("ECR_AUDIT_LOG", raising=False)

    result = run_hook(
        tmp_path / "app.py",
        os.environ.copy(),
    )

    assert result.returncode == 2


def test_missing_session_blocked(tmp_path, monkeypatch):

    import os

    monkeypatch.setenv("ECR_MODE", "remediation")
    monkeypatch.delenv("ECR_REMEDIATION_CONTEXT", raising=False)
    monkeypatch.delenv("ECR_AUDIT_LOG", raising=False)

    result = run_hook(
        tmp_path / "app.py",
        os.environ.copy(),
    )

    assert result.returncode == 2
