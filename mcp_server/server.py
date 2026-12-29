import sys

from dataclasses import asdict
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PLUGIN_ROOT))

from fastmcp import FastMCP

from services.adapter_factory import AdapterFactory
from services.audit_logger import audit_event
from services.execution_context import ExecutionContext
from services.git_service import GitService
from services.project_detector import (
    detect_projects as discover_projects,
)
from services.validation_service import ValidationService
from services.project_resolver import ProjectResolver

mcp = FastMCP("Enterprise Code Review")


def command_result(result) -> dict:

    return {
        **asdict(result),
        "status": ("passed" if result.success else "failed"),
    }


def audit_tool(
    tool: str,
    status: str,
    details: dict | None = None,
):

    audit_event(
        "mcp_tool",
        status,
        {
            "tool": tool,
            **(details or {}),
        },
    )


def error_result(
    tool: str,
    exc: Exception,
) -> dict:

    status = "blocked" if isinstance(exc, PermissionError) else "error"

    try:
        audit_tool(
            tool,
            status,
            {
                "error_type": type(exc).__name__,
            },
        )
    except Exception:
        pass

    return {
        "status": status,
        "tool": tool,
        "error": str(exc),
    }


def require_valid_scope(
    context: ExecutionContext,
):

    guard = context.require_remediation()

    git_service = GitService(context.workspace)

    scope = git_service.validate_scope(guard.context["approved_files"])

    if not scope["scope_valid"]:
        raise PermissionError("Unauthorized workspace changes detected.")

    return guard


def execute_project_operation(
    tool: str,
    operation: str,
    project_manifest: str | None = None,
) -> dict:

    try:

        context = ExecutionContext()

        guard = require_valid_scope(context)

        resolver = ProjectResolver(context.workspace)

        project = resolver.resolve_project(project_manifest)

        manifest = Path(project.manifest)

        relative_manifest = manifest.relative_to(context.workspace).as_posix()

        approval = guard.authorize_project(
            relative_manifest,
            operation,
        )

        test_manifest = approval.get("test_manifest")

        adapter = AdapterFactory.create(
            language=project.language,
            manifest=manifest,
            test_manifest=(
                context.workspace / test_manifest if test_manifest else None
            ),
        )

        operations = {
            "check_formatting": adapter.check_formatting,
            "lint": adapter.lint,
            "test": adapter.test,
            "build": adapter.build,
            "type_check": adapter.type_check,
        }

        audit_tool(
            tool,
            "started",
            {
                "project": relative_manifest,
                "language": project.language,
            },
        )

        result = operations[operation](Path(project.root))

        require_valid_scope(context)

        response = command_result(result)

        audit_tool(
            tool,
            response["status"],
            {
                "project": relative_manifest,
                "exit_code": result.exit_code,
                "duration_ms": result.duration_ms,
            },
        )

        return {
            **response,
            "project": relative_manifest,
            "language": project.language,
        }

    except NotImplementedError as exc:

        return {
            "status": "skipped",
            "reason": str(exc),
        }

    except Exception as exc:

        return error_result(tool, exc)


@mcp.tool
def ping() -> dict:
    """Check whether the MCP server is available."""

    return {
        "status": "healthy",
        "service": "enterprise-code-review",
    }


@mcp.tool
def detect_projects() -> dict:
    """Detect projects inside the configured workspace."""

    try:

        context = ExecutionContext()

        if context.mode == "remediation":
            context.require_remediation()

        projects = discover_projects(context.workspace)

        return {
            "status": "completed",
            "workspace": str(context.workspace),
            "projects": [asdict(project) for project in projects],
        }

    except Exception as exc:
        return error_result("detect_projects", exc)


@mcp.tool
def get_remediation_context() -> dict:
    """Return the current approved remediation scope."""

    try:

        context = ExecutionContext()

        guard = context.require_remediation()

        approved = guard.context

        return {
            "status": "approved",
            "remediation_id": approved["remediation_id"],
            "worktree": str(guard.worktree),
            "base_commit": approved["base_commit"],
            "approved_findings": approved["approved_findings"],
            "approved_files": approved["approved_files"],
            "approved_projects": approved["approved_projects"],
            "auto_format": approved["auto_format"],
        }

    except Exception as exc:
        return error_result(
            "get_remediation_context",
            exc,
        )


@mcp.tool
def check_formatting(
    project_manifest: str | None = None,
) -> dict:
    """Check formatting in an approved project."""

    return execute_project_operation(
        "check_formatting",
        "check_formatting",
        project_manifest,
    )


@mcp.tool
def lint_project(
    project_manifest: str | None = None,
) -> dict:
    """Run static analysis in an approved project."""

    return execute_project_operation(
        "lint_project",
        "lint",
        project_manifest,
    )


@mcp.tool
def test_project(
    project_manifest: str | None = None,
) -> dict:
    """Run approved tests. Requires developer permission."""

    return execute_project_operation(
        "test_project",
        "test",
        project_manifest,
    )


@mcp.tool
def format_file(file_path: str) -> dict:
    """Format one approved existing Python source file.

    The path must be relative to the approved worktree.
    Requires approved automatic formatting preference.
    """

    try:

        context = ExecutionContext()

        guard = require_valid_scope(context)

        if guard.context.get("auto_format") is not True:
            raise PermissionError("Formatting is not approved.")

        target = context.authorize_file(file_path)
        project = ProjectResolver(context.workspace).resolve_file(target)
        manifest = Path(project.manifest)
        relative_manifest = manifest.relative_to(context.workspace).as_posix()
        guard.authorize_project(
            relative_manifest,
            "format",
        )

        adapter = AdapterFactory.create(
            project.language,
            manifest=manifest,
        )

        audit_tool(
            "format_file",
            "started",
            {"file": file_path},
        )

        result = adapter.format_file(
            workspace=Path(project.root),
            file_path=target,
        )

        require_valid_scope(context)

        response = command_result(result)

        audit_tool(
            "format_file",
            response["status"],
            {
                "file": file_path,
                "duration_ms": result.duration_ms,
                "exit_code": result.exit_code,
            },
        )

        return response

    except Exception as exc:
        return error_result("format_file", exc)


@mcp.tool
def validate_project() -> dict:
    """Validate approved remediation changes.

    Checks Git scope, formatting, lint and pytest.
    Does not automatically fix validation failures.
    Obtain developer permission before invoking.
    """

    try:

        context = ExecutionContext()

        guard = require_valid_scope(context)

        audit_tool(
            "validate_project",
            "started",
        )

        service = ValidationService()

        result = service.validate(
            workspace=context.workspace,
            language="python",
        )

        # Recheck scope after executing target code.
        context.require_remediation()

        git_service = GitService(context.workspace)

        scope = git_service.validate_scope(guard.context["approved_files"])

        result["scope_validation"] = scope

        if not scope["scope_valid"]:
            result["status"] = "failed"

        audit_tool(
            "validate_project",
            result["status"],
        )

        return result

    except Exception as exc:
        return error_result(
            "validate_project",
            exc,
        )


@mcp.tool
def get_changed_files() -> dict:
    """Inspect tracked and untracked Git changes."""

    try:

        context = ExecutionContext()

        git_service = GitService(context.workspace)

        if context.mode == "remediation":

            guard = context.require_remediation()

            result = git_service.validate_scope(guard.context["approved_files"])

        else:
            result = git_service.get_changed_files()

        return {
            "status": "completed",
            **result,
        }

    except Exception as exc:
        return error_result(
            "get_changed_files",
            exc,
        )


@mcp.tool
def build_project(
    project_manifest: str | None = None,
) -> dict:
    """Build an approved project. Requires permission."""

    return execute_project_operation(
        "build_project",
        "build",
        project_manifest,
    )


@mcp.tool
def type_check_project(
    project_manifest: str | None = None,
) -> dict:
    """Run configured type checking."""

    return execute_project_operation(
        "type_check_project",
        "type_check",
        project_manifest,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
