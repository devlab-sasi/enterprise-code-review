import json
import os
import sys

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT))

from services.adapter_factory import AdapterFactory
from services.audit_logger import audit_event
from services.language_detector import detect_language
from services.workspace_guard import WorkspaceGuard


def main() -> int:

    file_path = None

    try:
        event = json.load(sys.stdin)

        if os.environ.get("ECR_MODE") != "remediation":
            return 0

        if event["tool_name"] not in {"Edit", "Write"}:
            return 0

        guard = WorkspaceGuard.from_environment()

        guard.verify_base_commit()

        file_path = guard.validate(event["tool_input"]["file_path"])

        auto_format = guard.context.get("auto_format")

        if auto_format is not True:
            audit_event(
                "post_edit",
                "formatting_skipped",
                {
                    "file": str(file_path),
                    "auto_format": auto_format,
                    "reason": "Automatic formatting not enabled",
                },
            )
            return 0

        language = detect_language(file_path)

        if language != "python":
            return 0

        adapter = AdapterFactory.create(language)

        result = adapter.format_file(
            workspace=guard.worktree,
            file_path=file_path,
        )

        audit_event(
            "post_edit",
            "formatted" if result.success else "failed",
            {
                "file": str(file_path),
                "exit_code": result.exit_code,
                "duration_ms": result.duration_ms,
            },
        )

        if not result.success:
            print(
                "Automatic formatting failed. "
                "The original edit has already occurred.",
                file=sys.stderr,
            )
            return 2

        return 0

    except Exception as exc:

        try:
            audit_event(
                "post_edit",
                "failed",
                {
                    "file": str(file_path),
                    "error_type": type(exc).__name__,
                },
            )
        except Exception:
            pass

        print(
            f"Post-edit formatting error: {exc}",
            file=sys.stderr,
        )

        return 2


if __name__ == "__main__":
    sys.exit(main())
