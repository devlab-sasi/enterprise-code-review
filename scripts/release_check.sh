
#!/usr/bin/env bash

set -euo pipefail

PLUGIN_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"

cd "$PLUGIN_ROOT"

echo "========================================"
echo "Enterprise Code Review - Release Check"
echo "========================================"
echo "Plugin root: $PLUGIN_ROOT"
echo ""

# ----------------------------------------
# Step 1: Required development tools
# ----------------------------------------

echo "[1/10] Checking prerequisites"

for command_name in git uv claude; do

    if ! command -v "$command_name" >/dev/null 2>&1; then

        echo "ERROR: Required command not found: $command_name"

        exit 1

    fi

    echo "PASS: $command_name"

done

echo ""

# ----------------------------------------
# Step 2: Locked dependencies
# ----------------------------------------

echo "[2/10] Synchronizing locked dependencies"

uv sync --locked

echo ""

# ----------------------------------------
# Step 3: Required release documentation
# ----------------------------------------

echo "[3/10] Checking release documentation"

for file in \
    README.md \
    LICENSE \
    CHANGELOG.md \
    CONTRIBUTING.md \
    SECURITY.md
do

    if [[ ! -s "$file" ]]; then

        echo "ERROR: Missing or empty file: $file"

        exit 1

    fi

    echo "PASS: $file"

done

echo ""

# ----------------------------------------
# Step 4: Required plugin files
# ----------------------------------------

echo "[4/10] Checking required plugin files"

for file in \
    .claude-plugin/plugin.json \
    .mcp.json \
    hooks/hooks.json \
    pyproject.toml \
    uv.lock \
    mcp_server/server.py \
    schemas/finding.schema.json \
    schemas/review-report.schema.json \
    config/language-policy.json \
    config/review-policy.json \
    config/remediation-policy.json \
    skills/code-review/SKILL.md \
    skills/remediate/SKILL.md \
    skills/validate/SKILL.md \
    services/validation_service.py \
    services/adapter_factory.py \
    services/adapters/base_adapter.py \
    services/adapters/python_adapter.py \
    services/adapters/dotnet_adapter.py \
    services/adapters/node_adapter.py \
    services/workspace_guard.py \
    services/project_resolver.py \
    scripts/session_manager.py \
    scripts/workspace_manager.py \
    scripts/validate_changes.py \
    scripts/pre_tool_use.py \
    scripts/post_tool_use.py
do

    if [[ ! -s "$file" ]]; then

        echo "ERROR: Missing or empty file: $file"

        exit 1

    fi

    echo "PASS: $file"

done

echo ""

# ----------------------------------------
# Step 5: JSON syntax validation
# ----------------------------------------

echo "[5/10] Validating JSON configuration files"

for file in \
    .claude-plugin/plugin.json \
    .mcp.json \
    hooks/hooks.json \
    config/language-policy.json \
    config/review-policy.json \
    config/remediation-policy.json \
    schemas/finding.schema.json \
    schemas/review-report.schema.json
do

    uv run --locked --no-sync \
        python -m json.tool "$file" >/dev/null

    echo "PASS: $file"

done

echo ""

# ----------------------------------------
# Step 6: Empty test module detection
# ----------------------------------------

echo "[6/10] Checking unit test modules"

uv run --locked --no-sync python - <<'PYTHON'

import ast
import os
from pathlib import Path

test_directory = Path("tests/unit")

test_files = sorted(
    test_directory.rglob("test_*.py")
)

if not test_files:
    raise SystemExit(
        "ERROR: No unit test modules found."
    )

invalid_files = []

for file in test_files:

    source = file.read_text(encoding="utf-8")

    tree = ast.parse(
        source,
        filename=str(file),
    )

    test_functions = [
        node
        for node in ast.walk(tree)
        if isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        )
        and node.name.startswith("test_")
    ]

    if not test_functions:

        print(f"WARNING: No test functions: {file}")
        invalid_files.append(file)

    else:

        print(
            f"PASS: {file} "
            f"({len(test_functions)} test functions)"
        )

if invalid_files:

    if os.getenv("ALLOW_EMPTY_TEST_MODULES", "0") == "1":

        print(
            "WARNING: Empty test modules detected. "
            "Continuing with development validation."
        )

        print(
            "WARNING: Missing tests must be implemented "
            "before final release."
        )

    else:

        raise SystemExit(
            "ERROR: One or more test modules "
            "contain no test functions."
        )

print(
    f"PASS: Checked {len(test_files)} test modules."
)

PYTHON

echo ""

# ----------------------------------------
# Step 7: Execute unit tests
# ----------------------------------------

echo "[7/10] Running unit tests"

uv run --locked --no-sync \
    python -m pytest tests/unit -v

echo ""

# ----------------------------------------
# Step 8: Claude Code plugin validation
# ----------------------------------------

echo "[8/10] Validating Claude Code plugin"

claude plugin validate .

echo ""

# ----------------------------------------
# Step 9: Git whitespace checks
# ----------------------------------------

echo "[9/10] Checking Git whitespace errors"

git diff --check

git diff --cached --check

echo "PASS: Git whitespace checks"

echo ""

# ----------------------------------------
# Step 10: Git working tree status
# ----------------------------------------

echo "[10/10] Checking Git working tree"

git status --short

if [[ -n "$(git status --porcelain)" ]]; then

    echo "WARNING: Working tree contains uncommitted changes."

    if [[ "${REQUIRE_CLEAN_TREE:-0}" == "1" ]]; then

        echo "ERROR: Clean working tree is required."

        exit 1

    fi

else

    echo "PASS: Working tree is clean."

fi

echo ""

echo "========================================"
echo "Automated release checks passed."
echo "========================================"
