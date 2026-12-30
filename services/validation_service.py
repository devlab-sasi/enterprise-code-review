from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path

from services.adapter_factory import AdapterFactory


class ValidationService:

    def validate(
        self,
        workspace: Path,
        language: str = "python",
        manifest: Path | None = None,
        test_manifest: Path | None = None,
        allowed_operations: set[str] | None = None,
        before_operation: Callable[[str], None] | None = None,
        after_operation: Callable[[str], None] | None = None,
    ) -> dict:

        if allowed_operations is None:
            raise PermissionError("Explicit operation approval is required.")

        adapter = AdapterFactory.create(
            language=language,
            manifest=manifest,
            test_manifest=test_manifest,
        )

        operations = {
            "check_formatting": adapter.check_formatting,
            "lint": adapter.lint,
            "type_check": adapter.type_check,
            "build": adapter.build,
            "test": adapter.test,
        }

        required = {
            "check_formatting",
            "lint",
            "test",
        }

        if language == "csharp":
            required.add("build")

        if language == "typescript":
            required.add("type_check")

        results = {}

        for name, operation in operations.items():

            if name not in allowed_operations:

                results[name] = {
                    "status": ("blocked" if name in required else "skipped"),
                    "reason": "Operation not approved.",
                }

                continue

            if before_operation is not None:
                before_operation(name)

            try:

                result = operation(workspace)

                results[name] = {
                    **asdict(result),
                    "status": ("passed" if result.success else "failed"),
                }

            except NotImplementedError as exc:

                results[name] = {
                    "status": ("blocked" if name in required else "skipped"),
                    "reason": str(exc),
                }

            except Exception as exc:

                results[name] = {
                    "status": "blocked",
                    "error": str(exc),
                }

            finally:

                if after_operation is not None:
                    after_operation(name)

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
            "manifest": (str(manifest) if manifest is not None else None),
            "status": overall,
            "results": results,
        }
