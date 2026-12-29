import argparse
import json
import os
import sys

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PLUGIN_ROOT))

from services.validation_service import ValidationService
from services.execution_context import ExecutionContext
from services.project_resolver import ProjectResolver
from services.git_service import GitService


def main() -> int:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--workspace",
        type=Path,
        required=True,
    )

    parser.add_argument(
        "--project-manifest",
        type=str,
        default=None,
    )

    args = parser.parse_args()

    try:

        workspace = args.workspace.resolve(strict=True)

        # Verify guarded execution context.
        os.environ.setdefault(
            "ECR_TARGET_WORKSPACE",
            str(workspace),
        )

        context = ExecutionContext()

        if context.workspace != workspace:
            raise PermissionError("Target workspace mismatch.")

        guard = context.require_remediation()

        # Verify changed-file scope before execution.
        git_service = GitService(workspace)

        scope = git_service.validate_scope(guard.context["approved_files"])

        if not scope["scope_valid"]:
            raise PermissionError("Unauthorized workspace changes.")

        # Resolve the requested project.
        resolver = ProjectResolver(workspace)

        project = resolver.resolve_project(args.project_manifest)

        manifest = Path(project.manifest)

        relative_manifest = manifest.relative_to(workspace).as_posix()

        # Retrieve approved project configuration.
        approved_project = next(
            (
                item
                for item in guard.context.get("approved_projects", [])
                if item["manifest"] == relative_manifest
            ),
            None,
        )

        if approved_project is None:
            raise PermissionError(f"Project is not approved: {relative_manifest}")

        # Determine approved validation operations.
        validation_operations = {
            "check_formatting",
            "lint",
            "type_check",
            "build",
            "test",
        }

        allowed_operations = (
            set(approved_project["allowed_operations"]) & validation_operations
        )

        # Authorize each operation.
        for operation in allowed_operations:
            guard.authorize_project(
                relative_manifest,
                operation,
            )

        # Use the developer-approved configuration.
        approved_manifest = workspace / approved_project["manifest"]

        test_manifest = approved_project.get("test_manifest")

        # Execute shared validation service.
        service = ValidationService()

        result = service.validate(
            workspace=approved_manifest.parent,
            language=approved_project["language"],
            manifest=approved_manifest,
            test_manifest=(workspace / test_manifest if test_manifest else None),
            allowed_operations=allowed_operations,
        )

        # Verify context and scope after execution.
        context.require_remediation()

        scope = git_service.validate_scope(guard.context["approved_files"])

        result["scope_validation"] = scope

        if not scope["scope_valid"]:
            result["status"] = "failed"

        print(json.dumps(result, indent=2))

        return 0 if result["status"] == "passed" else 1

    except Exception as exc:

        print(
            json.dumps(
                {
                    "status": (
                        "blocked" if isinstance(exc, PermissionError) else "error"
                    ),
                    "error": str(exc),
                },
                indent=2,
            )
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())
