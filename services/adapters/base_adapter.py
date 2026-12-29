from abc import ABC, abstractmethod
from pathlib import Path

from services.command_executor import CommandResult


class LanguageAdapter(ABC):

    @abstractmethod
    def format_file(
        self,
        workspace: Path,
        file_path: Path,
    ) -> CommandResult:
        pass

    @abstractmethod
    def check_formatting(
        self,
        workspace: Path,
    ) -> CommandResult:
        pass

    @abstractmethod
    def lint(
        self,
        workspace: Path,
    ) -> CommandResult:
        pass

    @abstractmethod
    def test(
        self,
        workspace: Path,
    ) -> CommandResult:
        pass

    def build(
        self,
        workspace: Path,
    ) -> CommandResult:

        raise NotImplementedError("Build is not supported by this adapter.")

    def type_check(
        self,
        workspace: Path,
    ) -> CommandResult:

        raise NotImplementedError("Type checking is not configured.")
