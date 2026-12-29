from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectInfo:

    language: str
    root: str
    manifest: str
    supported: bool


EXCLUDED_DIRECTORIES = {
    ".git",
    ".venv",
    "node_modules",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    "bin",
    "obj",
    "dist",
    "build",
    "reports",
}


def detect_projects(workspace: Path) -> list[ProjectInfo]:

    workspace = workspace.resolve(strict=True)

    projects = []

    for directory, folders, files in workspace.walk():

        folders[:] = [
            folder
            for folder in folders
            if folder not in EXCLUDED_DIRECTORIES
            and not (directory / folder).is_symlink()
        ]

        if "pyproject.toml" in files:

            projects.append(
                ProjectInfo(
                    language="python",
                    root=str(directory),
                    manifest=str(directory / "pyproject.toml"),
                    supported=True,
                )
            )

        for file_name in files:

            if file_name.endswith(".csproj"):

                projects.append(
                    ProjectInfo(
                        language="csharp",
                        root=str(directory),
                        manifest=str(directory / file_name),
                        supported=False,
                    )
                )

        if "package.json" in files:

            language = "typescript" if "tsconfig.json" in files else "javascript"

            projects.append(
                ProjectInfo(
                    language=language,
                    root=str(directory),
                    manifest=str(directory / "package.json"),
                    supported=False,
                )
            )

    return projects
