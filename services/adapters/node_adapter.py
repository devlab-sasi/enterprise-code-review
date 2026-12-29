import json

from pathlib import Path

from services.adapters.base_adapter import LanguageAdapter
from services.command_executor import (
    CommandExecutor,
    CommandResult,
)


class NodeAdapter(LanguageAdapter):

    def __init__(self, language: str):

        if language not in {
            "javascript",
            "typescript",
        }:
            raise ValueError(f"Unsupported Node language: {language}")

        self.language = language
        self.executor = CommandExecutor()

    def _run(
        self,
        workspace: Path,
        executable: str,
        *args: str,
        timeout: int = 120,
    ) -> CommandResult:

        if not (workspace / "package.json").is_file():
            raise RuntimeError("package.json is missing.")

        if not (workspace / "node_modules").is_dir():
            raise RuntimeError(
                "Target environment is not prepared. "
                "Ask the developer to run npm ci."
            )

        binary = workspace / "node_modules" / ".bin" / executable

        if not binary.is_file():
            raise RuntimeError(f"Required local tool is missing: " f"{executable}")

        return self.executor.execute(
            [str(binary), *args],
            workspace=workspace,
            timeout=timeout,
        )

    def format_file(
        self,
        workspace: Path,
        file_path: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "prettier",
            "--write",
            str(file_path),
        )

    def check_formatting(
        self,
        workspace: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "prettier",
            "--check",
            ".",
        )

    def lint(
        self,
        workspace: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "eslint",
            ".",
            "--max-warnings",
            "0",
        )

    def test(
        self,
        workspace: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "vitest",
            "run",
            timeout=300,
        )

    def type_check(
        self,
        workspace: Path,
    ) -> CommandResult:

        if self.language != "typescript":
            raise NotImplementedError("Type checking is not configured.")

        return self._run(
            workspace,
            "tsc",
            "--noEmit",
        )

    def build(
        self,
        workspace: Path,
    ) -> CommandResult:

        package = json.loads((workspace / "package.json").read_text())

        if "build" not in package.get("scripts", {}):
            raise NotImplementedError("No build script is configured.")

        return self.executor.execute(
            ["npm", "run", "build"],
            workspace=workspace,
            timeout=300,
        )
