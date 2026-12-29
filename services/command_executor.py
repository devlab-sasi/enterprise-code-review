import subprocess
import time

from dataclasses import dataclass
from pathlib import Path


@dataclass
class CommandResult:

    command: list[str]
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int

    @property
    def success(self) -> bool:
        return self.exit_code == 0


class CommandExecutor:

    def execute(
        self,
        command: list[str],
        workspace: Path,
        timeout: int = 60,
    ) -> CommandResult:

        start = time.monotonic()

        result = subprocess.run(
            command,
            cwd=str(workspace),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            shell=False,
        )

        duration = int((time.monotonic() - start) * 1000)

        return CommandResult(
            command=command,
            exit_code=result.returncode,
            stdout=result.stdout,
            stderr=result.stderr,
            duration_ms=duration,
        )
