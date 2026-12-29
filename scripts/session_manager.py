import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SESSION_ROOT = Path.home() / ".enterprise-code-review"

sys.path.insert(0, str(PLUGIN_ROOT))

from services.language_detector import detect_language
from services.project_detector import detect_projects
from services.project_resolver import ProjectResolver

SUPPORTED_OPERATIONS = {
    "python": {
        "format",
        "check_formatting",
        "lint",
        "test",
    },
    "csharp": {
        "format",
        "check_formatting",
        "lint",
        "build",
        "test",
    },
    "javascript": {
        "format",
        "check_formatting",
        "lint",
        "build",
        "test",
    },
    "typescript": {
        "format",
        "check_formatting",
        "lint",
        "build",
        "type_check",
        "test",
    },
}


def git(workspace: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(workspace), *args],
        capture_output=True,
        text=True,
        check=True,
        timeout=15,
    )
    return result.stdout.strip()


def create_session(
    remediation_id: str,
    original_workspace: Path,
    worktree: Path,
    base_commit: str,
    report_path: Path,
    approved_findings: list[str],
    approved_files: list[str],
    approved_projects: list[dict],
    auto_format: bool = False,
) -> dict:

    if not re.fullmatch(r"[a-zA-Z0-9-]+", remediation_id):
        raise ValueError("Invalid remediation ID.")

    original = original_workspace.resolve(strict=True)
    worktree = worktree.resolve(strict=True)
    report = report_path.resolve(strict=True)

    if (
        worktree == original
        or worktree.is_relative_to(original)
        or original.is_relative_to(worktree)
    ):
        raise ValueError("Invalid isolated worktree.")

    reports = original / "reports"

    if reports.is_symlink() or not report.is_relative_to(reports):
        raise ValueError("Invalid report location.")

    if not approved_findings or not approved_files:
        raise ValueError("Approved findings and files are required.")

    # Verify Git repository identity.
    original_git_dir = git(
        original,
        "rev-parse",
        "--path-format=absolute",
        "--git-common-dir",
    )

    worktree_git_dir = git(
        worktree,
        "rev-parse",
        "--path-format=absolute",
        "--git-common-dir",
    )

    if Path(original_git_dir).resolve() != Path(worktree_git_dir).resolve():
        raise ValueError("Worktree belongs to another repository.")

    if Path(git(worktree, "rev-parse", "--show-toplevel")).resolve() != worktree:
        raise ValueError("Invalid worktree root.")

    if git(worktree, "rev-parse", "HEAD") != base_commit:
        raise ValueError("Worktree commit mismatch.")

    if git(original, "rev-parse", "HEAD") != base_commit:
        raise ValueError("Original repository has changed.")

    if git(worktree, "status", "--porcelain"):
        raise ValueError("Worktree must initially be clean.")

    # Load the validated review report.
    report_bytes = report.read_bytes()
    review = json.loads(report_bytes)

    findings = {finding["finding_id"]: finding for finding in review["findings"]}

    if len(findings) != len(review["findings"]):
        raise ValueError("Duplicate finding IDs.")

    for finding_id in approved_findings:
        if finding_id not in findings:
            raise ValueError(f"Unknown finding: {finding_id}")

        if findings[finding_id]["status"] != "open":
            raise ValueError(f"Finding is not eligible: {finding_id}")

    # Validate the exact approved file scope.
    normalized_files = set()

    for file_path in approved_files:
        relative = Path(file_path)

        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError(f"Invalid approved path: {file_path}")

        target = worktree / relative

        if target.resolve() != target:
            raise ValueError(f"Symlink paths are not allowed: {file_path}")

        if not target.is_relative_to(worktree):
            raise ValueError("Path escapes worktree.")

        if detect_language(target) is None:
            raise ValueError(f"Unsupported source file: {target}")

        if not target.is_file():
            raise ValueError(f"Approved file must exist: {file_path}")

        normalized_files.add(relative.as_posix())

    for finding_id in approved_findings:
        finding_file = Path(findings[finding_id]["file"]).as_posix()

        if finding_file not in normalized_files:
            raise ValueError(f"Finding file not approved: {finding_id}")

    # Validate approved projects.
    validated_projects = validate_approved_projects(
        worktree=worktree,
        approved_projects=approved_projects,
        approved_files=sorted(normalized_files),
    )

    # Automatically create runtime directories.
    sessions_dir = SESSION_ROOT / "sessions"
    audit_dir = SESSION_ROOT / "audit"

    for directory in (
        SESSION_ROOT,
        sessions_dir,
        audit_dir,
    ):
        if directory.is_symlink():
            raise ValueError("Runtime directory cannot be a symlink.")

        directory.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700,
        )

    session_path = sessions_dir / f"{remediation_id}.json"
    audit_path = audit_dir / f"{remediation_id}.jsonl"

    context = {
        "remediation_id": remediation_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "original_workspace": str(original),
        "worktree": str(worktree),
        "base_commit": base_commit,
        "report_path": str(report),
        "report_sha256": hashlib.sha256(report_bytes).hexdigest(),
        "approved_findings": sorted(set(approved_findings)),
        "approved_files": sorted(normalized_files),
        "approved_projects": validated_projects,
        "status": "approved",
        "auto_format": auto_format,
        "audit_log": str(audit_path),
    }

    # Exclusive creation prevents overwriting sessions.
    fd = os.open(
        session_path,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL,
        0o600,
    )

    with os.fdopen(fd, "w", encoding="utf-8") as file:
        json.dump(context, file, indent=2)

    # Generate a shell-safe launch command.
    launch_command = (
        f"cd {shlex.quote(str(worktree))} && "
        f"ECR_MODE=remediation "
        f"ECR_REMEDIATION_CONTEXT="
        f"{shlex.quote(str(session_path))} "
        f"ECR_AUDIT_LOG="
        f"{shlex.quote(str(audit_path))} "
        f"claude --plugin-dir "
        f"{shlex.quote(str(PLUGIN_ROOT))}"
    )

    return {
        "status": "created",
        "remediation_id": remediation_id,
        "session_path": str(session_path),
        "audit_log": str(audit_path),
        "worktree": str(worktree),
        "auto_format": auto_format,
        "launch_command": launch_command,
    }


def main() -> int:
    parser = argparse.ArgumentParser()

    parser.add_argument("--remediation-id", required=True)
    parser.add_argument("--original-workspace", type=Path, required=True)
    parser.add_argument("--worktree", type=Path, required=True)
    parser.add_argument("--base-commit", required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--findings", nargs="+", required=True)
    parser.add_argument("--files", nargs="+", required=True)
    parser.add_argument("--approved-projects-json", required=True)
    parser.add_argument("--auto-format", action="store_true")

    args = parser.parse_args()

    try:
        result = create_session(
            remediation_id=args.remediation_id,
            original_workspace=args.original_workspace,
            worktree=args.worktree,
            base_commit=args.base_commit,
            report_path=args.report,
            approved_findings=args.findings,
            approved_files=args.files,
            approved_projects=json.loads(args.approved_projects_json),
            auto_format=args.auto_format,
        )

        print(json.dumps(result, indent=2))
        return 0

    except Exception as exc:
        print(
            f"Session creation failed: {exc}",
            file=sys.stderr,
        )
        return 1


def validate_manifest_path(
    worktree: Path,
    manifest: str,
) -> Path:

    relative = Path(manifest)

    if (
        relative.is_absolute()
        or ".." in relative.parts
        or relative.as_posix() != manifest
    ):
        raise ValueError(f"Invalid manifest path: {manifest}")

    target = worktree / relative

    if (
        target.resolve() != target
        or not target.is_relative_to(worktree)
        or not target.is_file()
    ):
        raise ValueError(f"Invalid manifest file: {manifest}")

    return target


def is_dotnet_test_project(manifest: Path) -> bool:

    root = ET.parse(manifest).getroot()

    return any(
        (
            element.tag.split("}")[-1] == "IsTestProject"
            and (element.text or "").strip().lower() == "true"
        )
        or (
            element.tag.split("}")[-1] == "PackageReference"
            and element.get("Include", "").lower() == "microsoft.net.test.sdk"
        )
        for element in root.iter()
    )


def validate_approved_projects(
    worktree: Path,
    approved_projects: list[dict],
    approved_files: list[str],
) -> list[dict]:

    if not isinstance(approved_projects, list) or not approved_projects:
        raise ValueError("Approved projects are required.")

    discovered = {
        Path(project.manifest): project for project in detect_projects(worktree)
    }

    resolver = ProjectResolver(worktree)

    validated = {}

    for approval in approved_projects:

        language = approval["language"]
        manifest = approval["manifest"]
        test_manifest = approval.get("test_manifest")
        operations = approval["allowed_operations"]

        # Validate project manifest.
        manifest_path = validate_manifest_path(
            worktree,
            manifest,
        )

        project = discovered.get(manifest_path)

        if project is None or not project.supported:
            raise ValueError(f"Unsupported project: {manifest}")

        # Validate project language.
        if project.language != language:
            raise ValueError(f"Language mismatch: {manifest}")

        # Validate allowed operations.
        if (
            not isinstance(operations, list)
            or not all(isinstance(op, str) for op in operations)
            or not set(operations).issubset(SUPPORTED_OPERATIONS.get(language, set()))
        ):
            raise ValueError(f"Unsupported operations: {manifest}")

        # Validate explicitly selected test project.
        if test_manifest is not None:

            if language != "csharp" or "test" not in operations:
                raise ValueError("Invalid test manifest approval.")

            test_path = validate_manifest_path(
                worktree,
                test_manifest,
            )

            test_project = discovered.get(test_path)

            if (
                test_project is None
                or not test_project.supported
                or test_project.language != "csharp"
                or not is_dotnet_test_project(test_path)
            ):
                raise ValueError(f"Invalid test project: {test_manifest}")

        if language == "csharp" and "test" in operations and test_manifest is None:
            raise ValueError(f"Test manifest is required: {manifest}")

        if manifest in validated:
            raise ValueError(f"Duplicate project approval: {manifest}")

        # Persist only recognized configuration fields.
        validated[manifest] = {
            "language": language,
            "manifest": manifest,
            "test_manifest": test_manifest,
            "allowed_operations": operations,
        }

    # Verify that approved files belong to approved projects.
    for file_path in approved_files:

        target = worktree / file_path

        project = resolver.resolve_file(target)

        manifest = Path(project.manifest).relative_to(worktree).as_posix()

        if manifest not in validated:
            raise PermissionError(f"File belongs to an unapproved project: {file_path}")

        file_language = detect_language(target)

        if file_language != project.language and not (
            project.language == "typescript" and file_language == "javascript"
        ):
            raise ValueError(f"Source file language mismatch: {file_path}")

    return list(validated.values())


if __name__ == "__main__":
    sys.exit(main())
