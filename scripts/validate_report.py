import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "schemas"

SEVERITIES = [
    "critical",
    "high",
    "medium",
    "low",
    "info",
]

REVIEWER_CATEGORIES = {
    "security-reviewer": ("security", "SEC"),
    "performance-reviewer": ("performance", "PERF"),
    "code-quality-reviewer": ("quality", "QUAL"),
    "test-reviewer": ("testing", "TEST"),
}


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def validate_schema(report: dict) -> list[str]:
    finding_schema = load_json(SCHEMA_DIR / "finding.schema.json")

    report_schema = load_json(SCHEMA_DIR / "review-report.schema.json")

    Draft202012Validator.check_schema(finding_schema)
    Draft202012Validator.check_schema(report_schema)

    registry = Registry().with_resource(
        "finding.schema.json",
        Resource.from_contents(finding_schema),
    )

    validator = Draft202012Validator(
        report_schema,
        registry=registry,
    )

    errors = []

    for error in validator.iter_errors(report):
        path = ".".join(str(part) for part in error.absolute_path)

        errors.append(f"{path or 'report'}: {error.message}")

    return errors


def validate_business_rules(
    report: dict,
    workspace: Path,
    expected_scope: str,
) -> list[str]:

    errors = []
    findings = report["findings"]
    summary = report["summary"]

    workspace = workspace.resolve()
    scope = (workspace / expected_scope).resolve()

    reported_scope = (workspace / report["scope"]["path"]).resolve()

    if not scope.is_relative_to(workspace):
        return ["Expected scope is outside the workspace"]

    if not scope.exists():
        return ["Expected review scope does not exist"]

    if reported_scope != scope:
        errors.append("Reported scope differs from requested scope")

    # Rule 1: Validate total findings count.

    if summary["total"] != len(findings):
        errors.append("Summary total does not match findings count")

    # Rule 2: Validate severity counts.

    counts = Counter(finding["severity"] for finding in findings)

    for severity in SEVERITIES:
        if summary[severity] != counts[severity]:
            errors.append(f"Incorrect severity count: {severity}")

    # Rule 3: Validate unique finding IDs.

    ids = [finding["finding_id"] for finding in findings]

    if len(ids) != len(set(ids)):
        errors.append("Duplicate finding IDs detected")

    # Rule 4: Validate reviewer execution status.

    completed = sum(status == "completed" for status in report["reviewers"].values())

    expected_status = (
        "completed" if completed == 4 else "partial" if completed > 0 else "failed"
    )

    if report["review_status"] != expected_status:
        errors.append("Incorrect overall review status")

    for finding in findings:
        finding_id = finding["finding_id"]

        # Rule 5: Validate reviewer/category consistency.

        category, prefix = REVIEWER_CATEGORIES[finding["reviewer"]]

        if finding["category"] != category:
            errors.append(f"{finding_id}: incorrect category")

        if not finding_id.startswith(f"{prefix}-"):
            errors.append(f"{finding_id}: incorrect ID prefix")

        if report["reviewers"][finding["reviewer"]] != "completed":
            errors.append(f"{finding_id}: reviewer did not complete")

        if finding["status"] != "open":
            errors.append(f"{finding_id}: initial status must be open")

        if finding["language"] not in report["scope"]["languages"]:
            errors.append(f"{finding_id}: language outside report scope")

        # Rule 6: Validate file path and scope.

        relative_path = Path(finding["file"])

        if relative_path.is_absolute():
            errors.append(f"{finding_id}: absolute path is not allowed")
            continue

        file_path = (workspace / relative_path).resolve()

        if not file_path.is_relative_to(scope):
            errors.append(f"{finding_id}: file outside review scope")
            continue

        if not file_path.is_file():
            errors.append(f"{finding_id}: file does not exist")
            continue

        # Rule 7: Validate source line number.

        line = finding["line"]

        if line is not None:
            try:
                line_count = len(file_path.read_text(encoding="utf-8").splitlines())
            except (OSError, UnicodeError):
                errors.append(f"{finding_id}: unable to read source")
                continue

            if line > line_count:
                errors.append(f"{finding_id}: invalid line number")

    return errors


def validate_report(
    report: dict,
    workspace: Path,
    expected_scope: str,
) -> list[str]:

    errors = validate_schema(report)

    if errors:
        return errors

    return validate_business_rules(
        report,
        workspace,
        expected_scope,
    )


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("report", type=Path)
    parser.add_argument(
        "--workspace",
        type=Path,
        default=ROOT,
    )
    parser.add_argument(
        "--scope",
        required=True,
    )

    args = parser.parse_args()

    try:
        report = load_json(args.report)

        errors = validate_report(
            report,
            args.workspace,
            args.scope,
        )

    except (OSError, ValueError) as error:
        print(f"Unable to validate report: {error}")
        return 1

    if errors:
        print("Report validation FAILED")

        for error in errors:
            print(f"- {error}")

        return 1

    print("Report validation PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
