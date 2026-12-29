from unittest.mock import Mock

from services.adapters.dotnet_adapter import DotNetAdapter


def test_dotnet_format_command(tmp_path):

    manifest = tmp_path / "Demo.csproj"
    manifest.write_text("<Project />")

    obj = tmp_path / "obj"
    obj.mkdir()

    (obj / "project.assets.json").write_text("{}")

    source = tmp_path / "Program.cs"
    source.write_text("class Program {}")

    adapter = DotNetAdapter(manifest)

    adapter.executor = Mock()

    adapter.format_file(tmp_path, source)

    adapter.executor.execute.assert_called_once_with(
        [
            "dotnet",
            "format",
            "whitespace",
            str(manifest),
            "--include",
            "Program.cs",
            "--no-restore",
        ],
        workspace=tmp_path,
        timeout=120,
    )
