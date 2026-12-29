import pytest

from services.adapter_factory import AdapterFactory
from services.adapters.python_adapter import PythonAdapter


def test_create_python_adapter():

    adapter = AdapterFactory.create("python")

    assert isinstance(adapter, PythonAdapter)


@pytest.mark.parametrize(
    "language",
    [
        "csharp",
        "javascript",
        "typescript",
        "unknown",
    ],
)
def test_unsupported_language(language):

    with pytest.raises(NotImplementedError):
        AdapterFactory.create(language)
