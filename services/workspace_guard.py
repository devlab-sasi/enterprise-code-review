import hashlib
import json
import os
import subprocess

from pathlib import Path
from services.language_detector import detect_language


class WorkspaceGuard:

    def __init__(self, context: dict):

        if context.get("status") != "approved":
            raise PermissionError("Remediation is not approved.")

        self.context = context

        self.worktree = Path(context["worktree"]).resolve(strict=True)

        self.original_workspace = Path(context["original_workspace"]).resolve(
            strict=True
        )

        if (
            self.worktree == self.original_workspace
            or self.worktree.is_relative_to(self.original_workspace)
            or self.original_workspace.is_relative_to(self.worktree)
        ):
            raise PermissionError("Invalid remediation workspace.")

        # Verify the persisted report has not changed.
        report = Path(context["report_path"]).resolve(strict=True)

        actual_hash = hashlib.sha256(report.read_bytes()).hexdigest()

        if actual_hash != context["report_sha256"]:
            raise PermissionError("Review report has changed.")

        self.approved_files = set()

        for file_path in context["approved_files"]:
            relative = Path(file_path)

            if relative.is_absolute() or ".." in relative.parts:
                raise PermissionError("Invalid approved file path.")

            target = self.worktree / relative

            if (
                target.resolve() != target
                or not target.is_relative_to(self.worktree)
                or detect_language(target) is None
                or not target.is_file()
            ):
                raise PermissionError("Invalid approved source file.")

            self.approved_files.add(target)

        if not self.approved_files:
            raise PermissionError("Approved file scope is empty.")

    @classmethod
    def from_environment(cls):

        context_path = os.environ.get("ECR_REMEDIATION_CONTEXT")

        if not context_path:
            raise PermissionError("Remediation context is missing.")

        with open(context_path, encoding="utf-8") as file:
            context = json.load(file)

        return cls(context)

    def verify_base_commit(self) -> None:

        result = subprocess.run(
            [
                "git",
                "-C",
                str(self.worktree),
                "rev-parse",
                "HEAD",
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=5,
        )

        if result.stdout.strip() != self.context["base_commit"]:
            raise PermissionError("Worktree base commit has changed.")

    def validate(self, file_path: str) -> Path:

        requested = Path(file_path)

        if not requested.is_absolute():
            raise PermissionError("Expected an absolute file path.")

        target = requested.resolve(strict=True)

        if requested != target:
            raise PermissionError("Noncanonical or symlink path denied.")

        if not target.is_relative_to(self.worktree):
            raise PermissionError("File is outside the approved worktree.")

        if target not in self.approved_files:
            raise PermissionError("File is not in the approved file list.")

        if not target.is_file():
            raise PermissionError("Only existing source files are allowed.")

        return target

    def authorize_project(
        self,
        manifest: str,
        operation: str,
    ) -> dict:

        for project in self.context.get("approved_projects", []):

            if project["manifest"] != manifest:
                continue

            if operation not in project["allowed_operations"]:
                raise PermissionError(f"Operation is not approved: {operation}")

            return project

        raise PermissionError(f"Project is not approved: {manifest}")
