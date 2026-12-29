import pytest

from services.adapters.node_adapter import NodeAdapter


def test_missing_node_environment(tmp_path):

    (tmp_path / "package.json").write_text("{}")

    adapter = NodeAdapter("javascript")

    with pytest.raises(RuntimeError):
        adapter.lint(tmp_path)
