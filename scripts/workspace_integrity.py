import argparse
import hashlib
import json
from pathlib import Path

EXCLUDED = {
    ".git",
    ".venv",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
}


def create_snapshot(directory: Path) -> dict:
    snapshot = {}

    for file in sorted(directory.rglob("*")):
        relative_path = file.relative_to(directory)

        if any(part in EXCLUDED for part in relative_path.parts):
            continue

        if file.is_symlink():
            continue

        if file.is_file():
            snapshot[str(relative_path)] = hashlib.sha256(file.read_bytes()).hexdigest()

    return snapshot


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("directory", type=Path)

    args = parser.parse_args()

    snapshot = create_snapshot(args.directory.resolve())

    print(
        json.dumps(
            snapshot,
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
