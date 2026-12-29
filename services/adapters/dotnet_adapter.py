from pathlib import Path

from services.adapters.base_adapter import LanguageAdapter
from services.command_executor import (
    CommandExecutor,
    CommandResult,
)


class DotNetAdapter(LanguageAdapter):

    def __init__(
        self,
        manifest: Path,
        test_manifest: Path | None = None,
    ):

        self.manifest = manifest
        self.test_manifest = test_manifest
        self.executor = CommandExecutor()

    def _run(
        self,
        workspace: Path,
        *args: str,
        timeout: int = 120,
    ) -> CommandResult:

        assets = self.manifest.parent / "obj" / "project.assets.json"

        if not assets.is_file():
            raise RuntimeError(
                "NuGet dependencies are not restored. "
                "Ask the developer to restore the project."
            )

        return self.executor.execute(
            ["dotnet", *args],
            workspace=workspace,
            timeout=timeout,
        )

    def format_file(
        self,
        workspace: Path,
        file_path: Path,
    ) -> CommandResult:

        relative = file_path.relative_to(workspace)

        return self._run(
            workspace,
            "format",
            "whitespace",
            str(self.manifest),
            "--include",
            str(relative),
            "--no-restore",
        )

    def check_formatting(
        self,
        workspace: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "format",
            "whitespace",
            str(self.manifest),
            "--verify-no-changes",
            "--no-restore",
        )

    def lint(
        self,
        workspace: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "format",
            "analyzers",
            str(self.manifest),
            "--verify-no-changes",
            "--no-restore",
        )

    def build(
        self,
        workspace: Path,
    ) -> CommandResult:

        return self._run(
            workspace,
            "build",
            str(self.manifest),
            "--no-restore",
            timeout=300,
        )

    def test(
        self,
        workspace: Path,
    ) -> CommandResult:

        if self.test_manifest is None:
            raise RuntimeError("An approved test project is required.")

        return self._run(
            workspace,
            "test",
            str(self.test_manifest),
            "--no-restore",
            timeout=300,
        )
