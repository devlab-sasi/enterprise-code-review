import argparse
import json
import sys

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PLUGIN_ROOT))

from services.validation_service import ValidationService


def main() -> int:

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--workspace",
        type=Path,
        required=True,
    )

    args = parser.parse_args()

    workspace = args.workspace.resolve(strict=True)

    service = ValidationService()

    result = service.validate(
        workspace=workspace,
        language="python",
    )

    print(json.dumps(result, indent=2))

    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
