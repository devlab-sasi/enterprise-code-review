# Contributing to Enterprise Code Review

Thank you for your interest in contributing to Enterprise
Code Review.

## Development Prerequisites

- Git
- Claude Code
- Python
- uv
- .NET SDK for C# development
- Node.js and npm for JavaScript and TypeScript development

Use the Python version specified in pyproject.toml.

## Development Setup

Clone the repository and install the locked dependencies.

```bash
git clone <repository-url>
cd enterprise-code-review
uv sync --locked
```

## Architecture Guidelines

Preserve the separation between:

- Agent orchestration.
- Skills and review instructions.
- MCP tools.
- Shared engineering services.
- Language adapters.
- Security and authorization policies.

Avoid duplicating business logic across MCP tools,
CLI scripts and hooks.

Shared functionality should reside in the services layer.

## Adding Language Support

New language support should include:

1. Language detection.
2. Project manifest detection.
3. Project resolution.
4. Language adapter implementation.
5. Language-specific review references.
6. Sample application.
7. Unit tests.
8. End-to-end validation.

Preserve the existing language-independent reviewer
architecture.

Do not create separate reviewer agents for each language
unless there is a documented architectural requirement.

## Security Requirements

Contributions must preserve:

- Explicit developer approval.
- Approved file boundaries.
- Approved project boundaries.
- Approved operation boundaries.
- Remediation worktree separation.
- Audit logging.
- Fail-closed authorization behavior.

Do not bypass authorization checks to simplify implementation.

## Testing

Synchronize dependencies:

```bash
uv sync --locked
```

Run the unit tests:

```bash
uv run --locked --no-sync python -m pytest tests/unit -v
```

Validate the plugin:

```bash
claude plugin validate .
```

New functionality should include relevant unit tests
and negative security test cases.

## Pull Requests

Pull requests should describe:

- The problem being addressed.
- The proposed implementation.
- Architectural changes.
- Security implications.
- Test results.
- Known limitations.

## Coding Guidelines

- Prefer small, focused changes.
- Use descriptive names.
- Maintain clear service boundaries.
- Avoid hardcoded credentials and machine-specific paths.
- Preserve structured finding and report contracts.
- Document changes to public interfaces.
- Preserve backward compatibility where practical.

## Language Validation Status

Python and C# have completed initial end-to-end validation.

JavaScript and TypeScript implementations are available,
but their end-to-end testing remains deferred.

Polyglot repository integration testing remains deferred.
