import json

from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]

POLICY_PATH = PLUGIN_ROOT / "config" / "language-policy.json"


def detect_language(
    file_path: str | Path,
) -> str | None:

    suffix = Path(file_path).suffix.lower()

    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))

    for language, configuration in policy["languages"].items():

        if not configuration["enabled"]:
            continue

        if suffix in configuration["extensions"]:
            return language

    return None
