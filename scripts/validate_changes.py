import argparse
import json
import sys

from dataclasses import asdict
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN_ROOT))

from services.adapters.python_adapter import PythonAdapter


def validate(workspace: Path) -> dict:

    adapter = PythonAdapter()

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
        "language": "python",
        "status": overall,
        "results": results,
    }


def main() -> int:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--workspace",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    workspace = args.workspace.resolve(strict=True)

    result = validate(workspace)

    print(json.dumps(result, indent=2))

    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
