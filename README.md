# Enterprise Code Review

An AI-powered Claude Code plugin for enterprise software
code review and human-approved remediation using
hierarchical multi-agent orchestration.

Enterprise Code Review combines specialized AI reviewers,
language-specific engineering knowledge, deterministic
validation, MCP-based engineering tools and application-level
security controls to provide a structured code review
and remediation workflow.

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![Claude Code](https://img.shields.io/badge/Claude-Code-orange)
![MCP](https://img.shields.io/badge/MCP-Enabled-green)
![License](https://img.shields.io/badge/License-MIT-green)
![Version](https://img.shields.io/badge/Version-0.8.1--preview-blue)

## Documentation

| Guide | Purpose |
| --- | --- |
| [Setup](docs/SETUP.md) | Install, update and verify the plugin |
| [Usage](docs/USAGE.md) | Review, approve, prepare, remediate, validate and accept changes |
| [Architecture](docs/ARCHITECTURE.md) | Agents, MCP, adapters, authorization and security design |
| [Development](docs/DEVELOPMENT.md) | Local development, samples, tests, evaluation and roadmap |

**Start with [Setup](docs/SETUP.md), then follow [Usage](docs/USAGE.md).**

## Quick installation

From a terminal with Claude Code, Git and uv installed:

```bash
claude plugin marketplace add devlab-sasi/enterprise-code-review
claude plugin install enterprise-code-review@enterprise-code-review-marketplace
```

See the setup guide for prerequisites and runtime initialization.

## Problem Statement

Traditional code review tools are effective at detecting
predefined patterns but may lack the contextual understanding
required to identify complex security, performance,
maintainability and testing issues.

General-purpose AI coding assistants provide contextual
analysis but may produce inconsistent findings, duplicate
recommendations or uncontrolled source code modifications.

Enterprise Code Review addresses these challenges through:

- Specialized AI reviewer agents.
- Hierarchical multi-agent orchestration.
- Language-specific engineering guidance.
- Structured and validated review findings.
- Explicit developer approval.
- Guarded remediation.
- Deterministic engineering validation.
- Auditable execution workflows.

## Key Features

### AI-Powered Code Review

- Hierarchical multi-agent orchestration.
- Security vulnerability analysis.
- Performance analysis.
- Code quality and maintainability analysis.
- Test coverage and test quality analysis.
- Language-specific review guidelines.
- Cross-project review coordination.
- Finding deduplication.
- Structured JSON review reports.
- Deterministic report schema validation.
- Read-only review workflow by design.

### Human-in-the-Loop Remediation

- Explicit developer approval before remediation.
- Finding-level approval.
- File-level authorization.
- Project-level authorization.
- Operation-level authorization.
- Git worktree-based remediation.
- Dedicated remediation agent.
- Automatic formatting when approved.
- Post-remediation validation.
- Developer-controlled acceptance and merging.

### Engineering Tool Integration

- Model Context Protocol (MCP) server.
- Project and language detection.
- Project resolution.
- Pluggable language adapters.
- Formatting and linting.
- Build and test execution.
- Type checking.
- Git workspace inspection.
- Remediation context inspection.
- Audit logging.

## Supported Languages

| Language              | Implementation | End-to-End Validation |
| --------------------- | -------------- | --------------------- |
| Python                | Implemented    | Completed             |
| C# / .NET             | Implemented    | Completed             |
| JavaScript            | Implemented    | Deferred              |
| TypeScript            | Implemented    | Deferred              |
| Polyglot repositories | Implemented    | Deferred              |

Python and C# have completed initial end-to-end validation.

JavaScript and TypeScript language adapters, review
references and sample applications are included.
Comprehensive end-to-end testing is deferred.

Polyglot project detection and language-aware review
coordination are implemented, with integration testing
deferred.

## Known Limitations

- Git worktrees do not provide operating system
  or process-level isolation.
- Build and test commands may execute target
  project code.
- Plugin hooks are application-level controls,
  not comprehensive security sandboxes.
- Local remediation sessions and audit logs are
  not inherently tamper-proof.
- AI-generated findings may contain false positives
  or miss actual defects.
- AI-generated fixes may introduce regressions.
- JavaScript end-to-end testing is deferred.
- TypeScript end-to-end testing is deferred.
- Polyglot repository integration testing is deferred.
- Comparative architecture evaluation is pending.
- v0.8.1 is a preview release. Marketplace-installed C# remediation
  and the generated launch command have been smoke-tested.
- Automatic PostToolUse formatting requires a successful retest;
  MCP file formatting passed after dependency restoration.
- Human acceptance is not persisted in the session or audit log.
- Capture baseline validation before editing; passing existing tests
  does not independently establish that a vulnerability is resolved.
- Initial runtime initialization may require internet
  access to download locked Python dependencies.
- The guarded remediation workflow requires launching
  a separate Claude Code session.

Use trusted target repositories or appropriately
isolated execution environments.

All generated findings and remediation changes
should be independently reviewed by developers.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for development
setup, architectural guidelines and contribution
requirements.

## Security

See [SECURITY.md](SECURITY.md) for the security model,
trust boundaries, known limitations and vulnerability
reporting guidelines.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for version history
and implementation milestones.

## License

This project is licensed under the MIT License.

See [LICENSE](LICENSE) for details.

## Disclaimer

Enterprise Code Review is an AI-assisted software
engineering tool.

It does not replace independent code review,
professional security assessments or organizational
engineering controls.

Developers remain responsible for validating and
accepting all generated findings and source code changes.
