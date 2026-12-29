from pathlib import Path

LANGUAGE_EXTENSIONS = {
    ".py": "python",
    ".cs": "csharp",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
}


def detect_language(
    file_path: str | Path,
) -> str | None:

    extension = Path(file_path).suffix.lower()

    return LANGUAGE_EXTENSIONS.get(extension)
