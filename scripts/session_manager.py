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
from services.language_detector import detect_language

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SESSION_ROOT = Path.home() / ".enterprise-code-review"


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


if __name__ == "__main__":
    sys.exit(main())
