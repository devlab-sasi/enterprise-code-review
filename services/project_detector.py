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
    "coverage",
    "reports",
}


def detect_projects(
    workspace: Path,
) -> list[ProjectInfo]:

    workspace = workspace.resolve(strict=True)

    projects = []

    for directory, folders, files in workspace.walk():

        folders[:] = sorted(
            folder
            for folder in folders
            if folder not in EXCLUDED_DIRECTORIES
            and not (directory / folder).is_symlink()
        )

        files = {
            name
            for name in files
            if (directory / name).is_file() and not (directory / name).is_symlink()
        }

        def add_project(language, manifest):

            projects.append(
                ProjectInfo(
                    language=language,
                    root=str(directory),
                    manifest=str(directory / manifest),
                    supported=True,
                )
            )

        if "pyproject.toml" in files:
            add_project("python", "pyproject.toml")

        for name in sorted(files):

            if name.endswith(".csproj"):
                add_project("csharp", name)

        if "package.json" in files:

            language = "typescript" if "tsconfig.json" in files else "javascript"

            add_project(language, "package.json")

    return projects
