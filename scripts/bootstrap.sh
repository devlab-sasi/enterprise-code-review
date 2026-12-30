
#!/usr/bin/env bash

set -euo pipefail

# Resolve the plugin root independently of the
# current working directory.
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PLUGIN_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"

echo "============================================"
echo "Enterprise Code Review - Runtime Bootstrap"
echo "============================================"
echo
echo "Plugin root: $PLUGIN_ROOT"
echo

# Prevent an unrelated activated virtual environment
# or project environment override from being reused.
unset VIRTUAL_ENV
unset UV_PROJECT_ENVIRONMENT

# Use the plugin's own virtual environment.
export UV_PROJECT_ENVIRONMENT="$PLUGIN_ROOT/.venv"

# Step 1: Verify uv.
echo "[1/5] Checking uv installation..."

if ! command -v uv >/dev/null 2>&1; then
    echo "ERROR: uv is not installed or is not available in PATH." >&2
    echo "Installation instructions:" >&2
    echo "https://docs.astral.sh/uv/getting-started/installation/" >&2
    exit 1
fi

uv --version

# Step 2: Verify required project files.
echo
echo "[2/5] Checking required project files..."

for file in pyproject.toml uv.lock; do
    if [[ ! -f "$PLUGIN_ROOT/$file" ]]; then
        echo "ERROR: Required file missing: $file" >&2
        exit 1
    fi

    echo "Found: $file"
done

# Step 3: Install locked dependencies.
echo
echo "[3/5] Synchronizing runtime dependencies..."

uv sync \
    --project "$PLUGIN_ROOT" \
    --locked \
    --no-dev

# Step 4: Verify Python runtime and dependencies.
echo
echo "[4/5] Verifying Python runtime..."

cd "$PLUGIN_ROOT"

uv run \
    --project "$PLUGIN_ROOT" \
    --locked \
    --no-sync \
    --offline \
    --no-dev \
    python - <<'PY'
import sys
from pathlib import Path
from importlib.metadata import version

if sys.version_info < (3, 12):
    raise RuntimeError("Python 3.12 or later is required.")

import fastapi
import fastmcp
import jsonschema
import uvicorn

from services.workspace_guard import WorkspaceGuard
from services.adapter_factory import AdapterFactory
from services.project_resolver import ProjectResolver
from services.execution_context import ExecutionContext
from services.validation_service import ValidationService

print("Python version:", sys.version.split()[0])
print("Python executable:", sys.executable)
print("Virtual environment:", sys.prefix)

print("\nRuntime dependencies:")

for package in (
    "fastapi",
    "fastmcp",
    "jsonschema",
    "uvicorn",
):
    print(f"  {package}: {version(package)}")

print("\nInternal service imports: PASSED")

expected_environment = (Path.cwd() / ".venv").resolve()
actual_environment = Path(sys.prefix).resolve()

if actual_environment != expected_environment:
    raise RuntimeError(
        f"Unexpected runtime environment: {actual_environment}"
    )

print("Plugin environment verification: PASSED")
PY

# Step 5: Report successful initialization.
echo
echo "[5/5] Runtime initialization completed."
echo
echo "============================================"
echo "BOOTSTRAP SUCCESSFUL"
echo "============================================"
echo
echo "Plugin root: $PLUGIN_ROOT"
echo "Runtime environment: $PLUGIN_ROOT/.venv"
echo
echo "No virtual environment activation is required."
echo "Runtime dependencies are ready."
