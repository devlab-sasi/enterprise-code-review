# Changelog

All notable changes to Enterprise Code Review are documented
in this file.

## [Unreleased]

### Added

- Automated release validation script.
- Claude Code marketplace manifest.
- Development validation mode for deferred unit test modules.

### Changed

- Synchronized plugin and marketplace metadata for the upcoming
  v0.8.0 distribution preview.
- Expanded plugin metadata to reflect Python, C#, JavaScript
  and TypeScript support.

### Fixed

- Enforced project-scoped authorization during multi-language
  validation.

### Known Limitations

- Four unit test modules remain pending implementation.
- JavaScript and TypeScript end-to-end testing remains pending.
- Marketplace installation and runtime dependency bootstrap
  require verification.

### Planned

- Claude Code marketplace distribution.
- Automated release validation.
- Benchmark-based review evaluation.
- Remediation quality evaluation.
- Enterprise security regression testing.
- Installation and architecture documentation.

### Added

- Independent Python sample dependency configuration.
- Python sample dependency lock file.
- .NET solution file.
- NuGet dependency lock files.

## [0.8.0] - 2026-12-29

### Added

- Multi-language review architecture.
- C# and .NET language adapter.
- JavaScript and TypeScript language adapter.
- Language-specific review references.
- Multi-project detection and resolution.
- Project-level remediation authorization.
- Language-aware formatting and validation.
- Python, C#, JavaScript and TypeScript sample applications.
- Multi-language unit test modules.

### Validation Status

- Python: Initial end-to-end validation completed.
- C#/.NET: Initial end-to-end validation completed.
- JavaScript: End-to-end testing deferred.
- TypeScript: End-to-end testing deferred.
- Polyglot repositories: Integration testing deferred.

## Earlier Development Milestones

### Phase 6 - MCP Integration

- MCP server integration.
- Project detection and validation tools.
- Shared engineering services.
- Remediation context inspection.
- Language adapter integration.
- MCP-based formatting, linting and testing.

### Phase 5 - Guarded Remediation

- Git worktree-based remediation.
- Explicit developer approval.
- Approved file scope enforcement.
- Remediation session management.
- PreToolUse and PostToolUse hooks.
- Automatic formatting policy.
- Audit logging.

### Phase 4 - Structured Review and Remediation

- Structured review reports.
- Finding schema validation.
- Finding deduplication.
- Human-in-the-loop remediation workflow.

### Phase 3 - Skills and Plugin Packaging

- Code review skill.
- Remediation skill.
- Validation skill.
- Reusable review references.
- Configurable review policies.

### Phase 2 - Hierarchical Agent Orchestration

- Code review coordinator.
- Security reviewer.
- Performance reviewer.
- Code quality reviewer.
- Test reviewer.
- Dedicated remediation agent.

### Phase 1 - Python Foundation

- Initial Claude Code plugin structure.
- Python code review capabilities.
- Python sample application.
- Foundational review policies.
