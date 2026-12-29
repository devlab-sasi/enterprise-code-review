import json
import os
import re
import sys

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT))

from services.audit_logger import audit_event
from services.workspace_guard import WorkspaceGuard


def validate_report_path(file_path: str) -> None:

    workspace = Path(os.environ["ECR_REVIEW_WORKSPACE"]).resolve(strict=True)

    reports = workspace / "reports"

    if reports.is_symlink():
        raise PermissionError("Reports directory cannot be a symlink.")

    requested = Path(file_path)

    if not requested.is_absolute():
        raise PermissionError("Expected an absolute report path.")

    target = requested.resolve()

    if target != requested:
        raise PermissionError("Noncanonical report path denied.")

    if target.parent != reports:
        raise PermissionError("Review mode permits report writes only.")

    if not re.fullmatch(
        r"review-\d{3,}\.json",
        target.name,
    ):
        raise PermissionError("Invalid report filename.")

    if target.exists() or requested.is_symlink():
        raise PermissionError("Existing reports cannot be overwritten.")


def main() -> int:

    file_path = None
    tool_name = None

    try:
        event = json.load(sys.stdin)

        mode = os.environ.get("ECR_MODE", "normal")

        if mode == "normal":
            return 0

        if mode not in {"review", "remediation"}:
            raise PermissionError("Invalid execution mode.")

        tool_name = event["tool_name"]

        if tool_name not in {"Edit", "Write"}:
            return 0

        file_path = event["tool_input"]["file_path"]

        if mode == "review":

            if tool_name != "Write":
                raise PermissionError("Review mode permits new reports only.")

            validate_report_path(file_path)

        elif mode == "remediation":

            guard = WorkspaceGuard.from_environment()

            guard.verify_base_commit()

            guard.validate(file_path)

        audit_event(
            "pre_edit",
            "allowed",
            {
                "tool": tool_name,
                "file": file_path,
            },
        )

        return 0

    except Exception as exc:

        try:
            audit_event(
                "pre_edit",
                "blocked",
                {
                    "tool": tool_name,
                    "file": file_path,
                    "error_type": type(exc).__name__,
                },
            )
        except Exception:
            pass

        print(
            f"Enterprise code review blocked: {exc}",
            file=sys.stderr,
        )

        return 2


if __name__ == "__main__":
    sys.exit(main())
