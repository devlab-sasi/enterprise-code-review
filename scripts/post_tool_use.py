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
from services.project_resolver import ProjectResolver
from services.adapter_factory import AdapterFactory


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

        resolver = ProjectResolver(guard.worktree)

        project = resolver.resolve_file(file_path)

        manifest = Path(project.manifest)

        relative_manifest = manifest.relative_to(guard.worktree).as_posix()

        # Authorize the project and operation.
        approved_project = guard.authorize_project(
            relative_manifest,
            "format",
        )

        # Use the authorized project configuration.
        approved_manifest = guard.worktree / approved_project["manifest"]

        adapter = AdapterFactory.create(
            language=approved_project["language"],
            manifest=approved_manifest,
        )

        result = adapter.format_file(
            workspace=approved_manifest.parent,
            file_path=file_path,
        )

        # language = detect_language(file_path)

        # if language != "python":
        #     return 0

        # adapter = AdapterFactory.create(language)

        # result = adapter.format_file(
        #     workspace=guard.worktree,
        #     file_path=file_path,
        # )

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
