from pathlib import Path

from services.project_detector import (
    ProjectInfo,
    detect_projects,
)


class ProjectResolver:

    def __init__(self, workspace: Path):

        self.workspace = workspace.resolve(strict=True)

    def _resolve_path(
        self,
        relative_path: str,
    ) -> Path:

        relative = Path(relative_path)

        if relative.is_absolute() or ".." in relative.parts:
            raise PermissionError("Expected a workspace-relative path.")

        requested = self.workspace / relative

        resolved = requested.resolve(strict=True)

        if requested != resolved:
            raise PermissionError("Non-canonical or symlink path.")

        if not resolved.is_relative_to(self.workspace):
            raise PermissionError("Path is outside the workspace.")

        return resolved

    def resolve_project(
        self,
        project_manifest: str | None = None,
    ) -> ProjectInfo:

        projects = detect_projects(self.workspace)

        if project_manifest is not None:

            manifest = self._resolve_path(project_manifest)

            projects = [
                project for project in projects if Path(project.manifest) == manifest
            ]

        if len(projects) != 1:
            raise ValueError(
                "Project selection is ambiguous or missing. "
                "Use detect_projects and select a manifest."
            )

        return projects[0]

    def resolve_file(
        self,
        file_path: Path,
    ) -> ProjectInfo:

        target = file_path.resolve(strict=True)

        if not target.is_relative_to(self.workspace):
            raise PermissionError("File is outside the workspace.")

        candidates = [
            project
            for project in detect_projects(self.workspace)
            if target.is_relative_to(Path(project.root))
        ]

        if not candidates:
            raise ValueError("No owning project found.")

        depth = max(len(Path(project.root).parts) for project in candidates)

        nearest = [
            project for project in candidates if len(Path(project.root).parts) == depth
        ]

        if len(nearest) != 1:
            raise ValueError("Multiple projects own this file.")

        return nearest[0]
