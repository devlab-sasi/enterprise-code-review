# Setup and Installation

[Back to README](../README.md) · [Usage guide](USAGE.md)

## Prerequisites

### Core Requirements

- Claude Code with nested subagent support.
- Python 3.12 or later, subject to pyproject.toml.
- uv.
- Git.

### Language-Specific Requirements

| Language   | Requirements                                |
| ---------- | ------------------------------------------- |
| Python     | Python, uv and project dependencies         |
| C#/.NET    | .NET SDK compatible with the target project |
| JavaScript | Node.js, npm and project dependencies       |
| TypeScript | Node.js, npm and project dependencies       |

Target project dependencies must be prepared before
executing applicable formatting, linting, build or test
operations.

## Installation

### GitHub Marketplace Installation (Recommended)

Inside Claude Code (version 2.1.275 or later):

```text
/plugin install enterprise-code-review --marketplace devlab-sasi/enterprise-code-review
```

Alternatively, from the terminal:

```bash
claude plugin marketplace add devlab-sasi/enterprise-code-review
claude plugin install enterprise-code-review@enterprise-code-review-marketplace
```

Verify the installation:

```bash
claude plugin list
```

### Runtime Initialization

The plugin automatically creates its Python virtual environment
and synchronizes locked runtime dependencies during MCP startup.

No manual virtual environment creation or activation is required.
Ensure uv is available on PATH. The first launch may require
internet access to download dependencies.

If automatic initialization fails, run the bundled
`scripts/bootstrap.sh` from the installed plugin directory.


## Update an existing installation

Exit running Claude Code sessions, then run:

```bash
claude plugin marketplace update enterprise-code-review-marketplace
claude plugin update enterprise-code-review@enterprise-code-review-marketplace
claude plugin list
```

For a clean reinstall, uninstall the plugin and install it again using the commands above. The marketplace registration can remain in place.

## Next step

Follow the [Usage guide](USAGE.md) from the target application repository. Start with a trusted Python or C# project. The plugin is a preview, not a security sandbox.
