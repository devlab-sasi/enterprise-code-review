import pytest

from services.project_resolver import ProjectResolver


def test_resolve_python_project(tmp_path):

    workspace = tmp_path.resolve()

    project = workspace / "analytics"
    project.mkdir()

    (project / "pyproject.toml").write_text("")

    resolver = ProjectResolver(workspace)

    result = resolver.resolve_project("analytics/pyproject.toml")

    assert result.language == "python"


def test_ambiguous_projects(tmp_path):

    workspace = tmp_path.resolve()

    (workspace / "pyproject.toml").write_text("")
    (workspace / "package.json").write_text("{}")

    resolver = ProjectResolver(workspace)

    with pytest.raises(ValueError):
        resolver.resolve_project()


def test_path_traversal_blocked(tmp_path):

    resolver = ProjectResolver(tmp_path.resolve())

    with pytest.raises(PermissionError):
        resolver.resolve_project("../package.json")
