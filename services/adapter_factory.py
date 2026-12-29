from services.adapters.base_adapter import LanguageAdapter
from services.adapters.python_adapter import PythonAdapter


class AdapterFactory:

    @staticmethod
    def create(language: str) -> LanguageAdapter:

        if language == "python":
            return PythonAdapter()

        raise NotImplementedError(f"Language adapter is not supported: {language}")
