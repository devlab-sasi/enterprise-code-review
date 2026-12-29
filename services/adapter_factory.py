from pathlib import Path

from services.adapters.base_adapter import LanguageAdapter
from services.adapters.python_adapter import PythonAdapter
from services.adapters.dotnet_adapter import DotNetAdapter
from services.adapters.node_adapter import NodeAdapter


class AdapterFactory:

    @staticmethod
    def create(
        language: str,
        manifest: Path | None = None,
        test_manifest: Path | None = None,
    ) -> LanguageAdapter:

        if language == "python":
            return PythonAdapter()

        if language == "csharp":

            if manifest is None:
                raise ValueError("C# project manifest is required.")

            return DotNetAdapter(
                manifest=manifest,
                test_manifest=test_manifest,
            )

        if language in {
            "javascript",
            "typescript",
        }:
            return NodeAdapter(language)

        raise NotImplementedError(f"Unsupported language: {language}")
