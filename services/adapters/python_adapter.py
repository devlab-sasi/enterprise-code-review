from pathlib import Path

from services.adapters.base_adapter import LanguageAdapter
from services.command_executor import CommandExecutor


class PythonAdapter(LanguageAdapter):

    def __init__(self):
        self.executor = CommandExecutor()

    def _run(
        self,
        workspace: Path,
        *args: str,
        timeout: int = 60,
    ):

        if not (workspace / "pyproject.toml").is_file():
            raise RuntimeError(f"pyproject.toml not found in {workspace}")

        if not (workspace / "uv.lock").is_file():
            raise RuntimeError(f"uv.lock not found in {workspace}")

        if not (workspace / ".venv").is_dir():
            raise RuntimeError(
                f"Python environment is not prepared in {workspace}. "
                "Run 'uv sync --locked' in the target worktree "
                "before invoking this tool."
            )

        return self.executor.execute(
            command=[
                "uv",
                "run",
                "--offline",
                "--no-sync",
                "--project",
                str(workspace),
                *args,
            ],
            workspace=workspace,
            timeout=timeout,
        )

    def format_file(
        self,
        workspace: Path,
        file_path: Path,
    ):
        return self._run(
            workspace,
            "ruff",
            "format",
            str(file_path),
        )

    def check_formatting(self, workspace: Path):
        return self._run(
            workspace,
            "ruff",
            "format",
            "--check",
            ".",
        )

    def lint(self, workspace: Path):
        return self._run(
            workspace,
            "ruff",
            "check",
            ".",
        )

    def test(self, workspace: Path):
        return self._run(
            workspace,
            "python",
            "-m",
            "pytest",
            "-q",
            timeout=300,
        )
