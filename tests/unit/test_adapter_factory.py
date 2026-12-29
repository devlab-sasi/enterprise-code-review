import pytest

from services.adapter_factory import AdapterFactory
from services.adapters.dotnet_adapter import DotNetAdapter
from services.adapters.node_adapter import NodeAdapter
from services.adapters.python_adapter import PythonAdapter


def test_create_python_adapter():

    adapter = AdapterFactory.create("python")

    assert isinstance(adapter, PythonAdapter)


@pytest.mark.parametrize("language", ["javascript", "typescript"])
def test_create_node_adapter(language):

    adapter = AdapterFactory.create(language)

    assert isinstance(adapter, NodeAdapter)
    assert adapter.language == language


def test_create_csharp_adapter(tmp_path):

    manifest = tmp_path / "Demo.csproj"
    test_manifest = tmp_path / "Demo.Tests.csproj"

    adapter = AdapterFactory.create(
        "csharp", manifest=manifest, test_manifest=test_manifest
    )

    assert isinstance(adapter, DotNetAdapter)
    assert adapter.manifest == manifest
    assert adapter.test_manifest == test_manifest


def test_csharp_requires_manifest():

    with pytest.raises(ValueError, match="C# project manifest is required"):
        AdapterFactory.create("csharp")


def test_unsupported_language():

    with pytest.raises(NotImplementedError):
        AdapterFactory.create("unknown")
