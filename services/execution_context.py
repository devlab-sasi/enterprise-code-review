import os

from pathlib import Path

from services.workspace_guard import WorkspaceGuard


class ExecutionContext:

    def __init__(self):

        self.mode = os.environ.get(
            "ECR_MODE",
            "normal",
        )

        if self.mode not in {
            "normal",
            "review",
            "remediation",
        }:
            raise PermissionError("Invalid execution mode.")

        target = os.environ.get("ECR_TARGET_WORKSPACE")

        if not target:
            raise PermissionError("Target workspace is not configured.")

        self.workspace = Path(target).resolve(strict=True)

        if self.mode == "review":

            review_workspace = Path(os.environ["ECR_REVIEW_WORKSPACE"]).resolve(
                strict=True
            )

            if review_workspace != self.workspace:
                raise PermissionError("Review workspace mismatch.")

    def require_remediation(self) -> WorkspaceGuard:

        if self.mode != "remediation":
            raise PermissionError("Tool requires guarded remediation mode.")

        guard = WorkspaceGuard.from_environment()

        guard.verify_base_commit()

        if guard.worktree != self.workspace:
            raise PermissionError(
                "MCP workspace does not match " "approved remediation worktree."
            )

        return guard

    def authorize_file(
        self,
        file_path: str,
    ) -> Path:

        guard = self.require_remediation()

        relative = Path(file_path)

        if relative.is_absolute() or ".." in relative.parts:
            raise PermissionError("Expected a workspace-relative path.")

        return guard.validate(str(self.workspace / relative))
