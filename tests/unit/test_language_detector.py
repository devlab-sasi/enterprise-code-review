import pytest

from services.language_detector import detect_language


@pytest.mark.parametrize(
    "file_path, expected",
    [
        ("app.py", "python"),
        ("Service.cs", "csharp"),
        ("index.js", "javascript"),
        ("component.jsx", "javascript"),
        ("index.ts", "typescript"),
        ("component.tsx", "typescript"),
        ("README.md", None),
    ],
)
def test_detect_language(file_path, expected):

    assert detect_language(file_path) == expected
