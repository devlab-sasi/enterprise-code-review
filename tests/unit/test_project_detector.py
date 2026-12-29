from services.project_detector import detect_projects


def test_detect_python_project(tmp_path):

    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n")

    projects = detect_projects(tmp_path)

    assert len(projects) == 1
    assert projects[0].language == "python"
    assert projects[0].supported is True


def test_detect_csharp_project(tmp_path):

    (tmp_path / "Demo.csproj").write_text("<Project />")

    projects = detect_projects(tmp_path)

    assert len(projects) == 1
    assert projects[0].language == "csharp"
    assert projects[0].supported is True
    assert projects[0].manifest == str(tmp_path / "Demo.csproj")


def test_detect_typescript_project(tmp_path):

    (tmp_path / "package.json").write_text("{}")
    (tmp_path / "tsconfig.json").write_text("{}")

    projects = detect_projects(tmp_path)

    assert len(projects) == 1
    assert projects[0].language == "typescript"


def test_ignore_virtual_environment(tmp_path):

    venv = tmp_path / ".venv"
    venv.mkdir()

    (venv / "pyproject.toml").write_text("")

    assert detect_projects(tmp_path) == []


def test_detect_multiple_projects(tmp_path):

    api = tmp_path / "api"
    api.mkdir()

    (api / "pyproject.toml").write_text("")

    frontend = tmp_path / "frontend"
    frontend.mkdir()

    (frontend / "package.json").write_text("{}")

    projects = detect_projects(tmp_path)

    languages = {project.language for project in projects}

    assert languages == {"python", "javascript"}
