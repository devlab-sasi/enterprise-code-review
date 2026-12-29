from dataclasses import asdict
from pathlib import Path

from services.adapter_factory import AdapterFactory


class ValidationService:

    def validate(
        self,
        workspace: Path,
        language: str = "python",
    ) -> dict:

        adapter = AdapterFactory.create(language)

        operations = {
            "formatting": adapter.check_formatting,
            "lint": adapter.lint,
            "tests": adapter.test,
        }

        results = {}

        for name, operation in operations.items():

            try:
                result = operation(workspace)

                results[name] = {
                    **asdict(result),
                    "status": ("passed" if result.success else "failed"),
                }

            except Exception as exc:

                results[name] = {
                    "status": "blocked",
                    "error": str(exc),
                }

        statuses = {result["status"] for result in results.values()}

        if "failed" in statuses:
            overall = "failed"

        elif "blocked" in statuses:
            overall = "blocked"

        else:
            overall = "passed"

        return {
            "workspace": str(workspace),
            "language": language,
            "status": overall,
            "results": results,
        }
