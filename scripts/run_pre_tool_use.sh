
#!/usr/bin/env bash

set -u

# Report a blocking hook failure.
block() {
    echo "Enterprise Code Review blocked: $*" >&2
    exit 2
}

# Preserve ordinary Claude Code operations.
MODE="${ECR_MODE:-normal}"

case "$MODE" in
    normal)
        exit 0
        ;;
    review|remediation)
        ;;
    *)
        block "Invalid execution mode: $MODE"
        ;;
esac

# Resolve the plugin root dynamically.
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)" \
    || block "Unable to resolve script directory."

PLUGIN_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd -P)" \
    || block "Unable to resolve plugin root."

# Prevent unrelated Python environments from being reused.
unset VIRTUAL_ENV
unset UV_PROJECT_ENVIRONMENT
unset PYTHONPATH
unset PYTHONHOME

export UV_PROJECT_ENVIRONMENT="$PLUGIN_ROOT/.venv"

# Verify required runtime components.
command -v uv >/dev/null 2>&1 \
    || block "uv is not installed or unavailable in PATH."

[[ -f "$PLUGIN_ROOT/pyproject.toml" ]] \
    || block "pyproject.toml is missing."

[[ -f "$PLUGIN_ROOT/uv.lock" ]] \
    || block "uv.lock is missing."

[[ -x "$PLUGIN_ROOT/.venv/bin/python" ]] \
    || block "Plugin runtime is not initialized. Run scripts/bootstrap.sh."

[[ -f "$PLUGIN_ROOT/scripts/pre_tool_use.py" ]] \
    || block "PreToolUse implementation is missing."

# Execute the existing Python authorization hook.
# Standard input is inherited from Claude Code.
uv run \
    --project "$PLUGIN_ROOT" \
    --locked \
    --no-sync \
    --offline \
    --no-dev \
    python "$PLUGIN_ROOT/scripts/pre_tool_use.py"

STATUS=$?

# Preserve successful authorization and explicit denials.
case "$STATUS" in
    0)
        exit 0
        ;;
    2)
        exit 2
        ;;
    *)
        block "PreToolUse runtime failed with exit code $STATUS."
        ;;
esac
