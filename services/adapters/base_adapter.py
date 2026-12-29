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
