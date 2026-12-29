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
) -> dict:

    try:

        context = ExecutionContext()

        require_valid_scope(context)

        adapter = AdapterFactory.create("python")

        operations = {
            "formatting": adapter.check_formatting,
            "lint": adapter.lint,
            "tests": adapter.test,
        }

        audit_tool(tool, "started")

        result = operations[operation](context.workspace)

        response = command_result(result)

        # Detect unexpected changes caused by execution.
        require_valid_scope(context)

        audit_tool(
            tool,
            response["status"],
            {
                "exit_code": result.exit_code,
                "duration_ms": result.duration_ms,
            },
        )

        return response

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
            "auto_format": approved["auto_format"],
        }

    except Exception as exc:
        return error_result(
            "get_remediation_context",
            exc,
        )


@mcp.tool
def check_formatting() -> dict:
    """Check Python formatting without modifying files."""

    return execute_project_operation(
        "check_formatting",
        "formatting",
    )


@mcp.tool
def lint_project() -> dict:
    """Run Python lint checks without applying fixes."""

    return execute_project_operation(
        "lint_project",
        "lint",
    )


@mcp.tool
def test_project() -> dict:
    """Run pytest in the approved remediation worktree.

    This executes target repository code.
    Obtain developer permission before invoking.
    """

    return execute_project_operation(
        "test_project",
        "tests",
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

        adapter = AdapterFactory.create("python")

        audit_tool(
            "format_file",
            "started",
            {"file": file_path},
        )

        result = adapter.format_file(
            workspace=context.workspace,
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


if __name__ == "__main__":
    mcp.run(transport="stdio")
