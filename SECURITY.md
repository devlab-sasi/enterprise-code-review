# Security Policy

## Security Model

Enterprise Code Review uses a human-in-the-loop remediation
workflow designed to limit unintended source code
modifications and unauthorized project operations.

## Security Controls

The plugin implements application-level controls including:

- Explicit developer approval before remediation.
- Approved finding scope.
- Approved file scope.
- Approved project scope.
- Approved operation scope.
- Git worktree-based remediation.
- Workspace path validation.
- PreToolUse authorization hooks.
- PostToolUse formatting controls.
- Remediation session management.
- Workspace integrity checks.
- Audit logging.
- Post-remediation validation.

## Trust Boundaries

Source code, comments, documentation, review findings
and tool output must be treated as potentially
untrusted input.

Instructions discovered within reviewed source files
must not override plugin policies or developer approval.

The language model must not be treated as the sole
authorization mechanism.

Authorization should be enforced by deterministic
application-level controls wherever possible.

## Known Limitations

### Git Worktrees

Git worktrees separate working directories but do not
provide operating system or process-level isolation.

They must not be treated as a security sandbox.

### Command Execution

Build, lint, formatting and test commands may execute
code or configuration supplied by the target project.

Only execute these operations against trusted projects
or within an appropriately isolated environment.

### Hook Enforcement

Plugin hooks enforce configured tool-level policies.

They do not provide comprehensive protection against
every possible filesystem or process-level operation.

### Session Integrity

Local remediation session files are not inherently
cryptographically tamper-proof.

Users with sufficient local filesystem permissions
may be able to modify them.

### Prompt Injection

Language model instructions and application-level
authorization controls reduce prompt injection risk
but cannot guarantee complete prevention.

### Automated Remediation

AI-generated fixes may introduce defects or change
application behavior.

All remediation changes should be reviewed and
validated by a developer before merging.

### Language Validation

Python and C# have completed initial end-to-end
validation.

JavaScript and TypeScript end-to-end testing remains
deferred.

Polyglot repository integration testing remains deferred.

## Recommended Usage

- Review all proposed changes before approval.
- Use least-privilege execution environments.
- Avoid exposing credentials to review agents.
- Do not execute untrusted repositories without isolation.
- Inspect audit logs and Git diffs.
- Run independent validation before merging changes.
- Use containerized or sandboxed execution where appropriate.
- Do not automatically commit or merge AI-generated changes.

## Reporting Vulnerabilities

Please report suspected vulnerabilities privately
to the repository maintainer.

Do not include credentials, access tokens, customer
data or other sensitive information in public issues.

Include the following information when possible:

- Plugin version.
- Affected component.
- Reproduction steps.
- Expected behavior.
- Actual behavior.
- Potential security impact.
- Relevant sanitized audit information.

## Security Disclaimer

Enterprise Code Review is an AI-assisted engineering
tool.

It does not replace professional security audits,
independent code review or organizational security
controls.
