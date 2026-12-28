from copy import deepcopy

import pytest

from scripts.validate_report import validate_report


@pytest.fixture
def valid_report():
    return {
        "review_id": "review-001",
        "scope": {
            "path": "app",
            "languages": ["python"],
        },
        "review_status": "completed",
        "reviewers": {
            "security-reviewer": "completed",
            "performance-reviewer": "completed",
            "code-quality-reviewer": "completed",
            "test-reviewer": "completed",
        },
        "summary": {
            "total": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0,
        },
        "findings": [],
    }


@pytest.fixture
def workspace(tmp_path):
    (tmp_path / "app").mkdir()
    return tmp_path


def test_valid_report(valid_report, workspace):
    errors = validate_report(valid_report, workspace, "app")

    assert errors == []


def test_invalid_summary(valid_report, workspace):
    report = deepcopy(valid_report)
    report["summary"]["total"] = 10

    errors = validate_report(report, workspace, "app")

    assert any("Summary total" in error for error in errors)


def test_missing_required_field(valid_report, workspace):
    report = deepcopy(valid_report)
    del report["review_id"]

    errors = validate_report(report, workspace, "app")

    assert errors


def test_partial_review_status(valid_report, workspace):
    report = deepcopy(valid_report)

    report["reviewers"]["security-reviewer"] = "failed"

    errors = validate_report(report, workspace, "app")

    assert any("Incorrect overall review status" in error for error in errors)


def test_scope_mismatch(valid_report, workspace):
    report = deepcopy(valid_report)
    report["scope"]["path"] = "other"

    errors = validate_report(report, workspace, "app")

    assert any("Reported scope differs" in error for error in errors)
