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
![Version](https://img.shields.io/badge/Version-0.8.0--preview-blue)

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

## Technology Stack

| Component             | Technology                           |
| --------------------- | ------------------------------------ |
| AI orchestration      | Claude Code                          |
| Agent architecture    | Hierarchical multi-agent system      |
| Tool integration      | Model Context Protocol (MCP)         |
| MCP server            | Python / FastMCP                     |
| Dependency management | uv                                   |
| Report validation     | JSON Schema                          |
| Workspace separation  | Git worktrees                        |
| Authorization         | Hooks and shared policy services     |
| Audit logging         | Structured JSONL                     |
| Python tooling        | Ruff, pytest                         |
| C# tooling            | .NET CLI, dotnet format, xUnit       |
| JavaScript tooling    | Node.js, ESLint, Prettier, Vitest    |
| TypeScript tooling    | TypeScript, ESLint, Prettier, Vitest |

## System Architecture

```mermaid
flowchart TD
    Developer[Developer] --> Main[Main Claude Agent]

    Main --> Review[Code Review Skill]
    Main --> Remediate[Remediation Skill]
    Main --> Validate[Validation Skill]

    Review --> Coordinator[Code Review Coordinator]

    Coordinator --> Security[Security Reviewer]
    Coordinator --> Performance[Performance Reviewer]
    Coordinator --> Quality[Code Quality Reviewer]
    Coordinator --> Testing[Test Reviewer]

    Security --> References[Language-Specific References]
    Performance --> References
    Quality --> References
    Testing --> References

    Coordinator --> Report[Structured Review Report]
    Report --> Approval[Developer Approval]

    Remediate --> Approval
    Approval --> Session[Remediation Session Manager]
    Session --> Worktree[Git Worktree]

    Worktree --> FixAgent[Remediation Agent]

    FixAgent --> Hooks[Authorization and Formatting Hooks]

    Main --> MCP[MCP Server]
    Validate --> MCP
    Hooks --> Services[Shared Engineering Services]
    MCP --> Services

    Services --> Adapters[Language Adapters]
    Services --> Audit[Audit Logs]

    Adapters --> Python[Python]
    Adapters --> DotNet[C# / .NET]
    Adapters --> Node[JavaScript / TypeScript]
```

## Hierarchical Multi-Agent Orchestration

The plugin uses a three-level orchestration architecture.

```mermaid
flowchart TD
    Main[Level 1: Main Claude Agent]
    Main --> Coordinator[Level 2: Review Coordinator]

    Coordinator --> Security[Level 3: Security Reviewer]
    Coordinator --> Performance[Level 3: Performance Reviewer]
    Coordinator --> Quality[Level 3: Code Quality Reviewer]
    Coordinator --> Testing[Level 3: Test Reviewer]
```

### Agent Responsibilities

| Agent                   | Responsibility                                                                           |
| ----------------------- | ---------------------------------------------------------------------------------------- |
| Code Review Coordinator | Coordinates review scope, project context, reviewer delegation and finding consolidation |
| Security Reviewer       | Identifies vulnerabilities and insecure implementation patterns                          |
| Performance Reviewer    | Identifies inefficient algorithms, resource usage and scalability issues                 |
| Code Quality Reviewer   | Evaluates maintainability, readability and architectural quality                         |
| Test Reviewer           | Evaluates test coverage, test quality and missing test scenarios                         |
| Remediation Agent       | Implements developer-approved fixes within the authorized scope                          |

### Design Decisions

The reviewer agents are language-independent.

Language-specific knowledge is supplied dynamically based
on the detected project language and framework.

This avoids duplicating reviewer agents for every
supported programming language.

The hierarchical architecture is designed to support:

- Separation of review responsibilities.
- Specialized reviewer context.
- Consistent review coordination.
- Finding consolidation and deduplication.
- Extensible language support.

Comparative evaluation against alternative agent
architectures is planned.

## Code Review Workflow

```mermaid
flowchart TD
    Start[Developer Requests Review]
    Start --> Detect[Detect Projects and Languages]
    Detect --> Scope[Determine Review Scope]
    Scope --> Coordinator[Review Coordinator]
    Coordinator --> Reviewers[Specialized Reviewers]
    Reviewers --> Findings[Consolidate Findings]
    Findings --> Deduplicate[Deduplicate Findings]
    Deduplicate --> Report[Generate Structured JSON Report]
    Report --> Validate[Validate Report Schema]
    Validate --> Present[Present Findings to Developer]
```

The review workflow is designed to inspect source code
without modifying application files.

Review reports may be written to the configured report
location.

Remediation requires a separate developer-approved workflow.

## Structured Review Findings

Review findings are represented using structured JSON.

The finding and review report contracts are defined in:

```text
schemas/
├── finding.schema.json
└── review-report.schema.json
```

Findings are designed to capture information such as:

- Finding identifier.
- Review category.
- Severity.
- Affected source file.
- Source location.
- Problem description.
- Supporting evidence.
- Recommended remediation.

The actual JSON contract is defined by the schema files.

Structured reports support:

- Deterministic schema validation.
- Finding deduplication.
- Selective remediation approval.
- Evaluation and benchmarking.
- Future integration with engineering platforms.

## Human-in-the-Loop Remediation

The remediation workflow requires explicit developer
approval before source code changes are performed.

```mermaid
flowchart TD
    Report[Validated Review Report]
    Report --> Select[Select Findings]
    Select --> Scope[Review Proposed Files and Projects]
    Scope --> Approval{Developer Approves?}

    Approval -->|No| Stop[Stop Remediation]
    Approval -->|Yes| Session[Create Approved Session]

    Session --> Worktree[Create Git Worktree]
    Worktree --> Prepare[Prepare Project Dependencies]
    Prepare --> Launch[Launch Guarded Claude Session]
    Launch --> Verify[Verify Execution Context]

    Verify --> Agent[Remediation Agent]
    Agent --> Guard[PreToolUse Authorization]

    Guard -->|Denied| Block[Block Unauthorized Operation]
    Guard -->|Allowed| Edit[Modify Approved File]

    Edit --> Format[PostToolUse Formatting]
    Format --> Validate[Validate Changes]

    Validate --> Inspect[Developer Reviews Git Diff]
    Inspect --> Accept{Developer Accepts?}

    Accept -->|Yes| ManualMerge[Developer-Controlled Merge]
    Accept -->|No| Reject[Reject or Revise Changes]
```

### Remediation Authorization

An approved remediation session records information
including:

- Approved findings.
- Approved source files.
- Approved projects.
- Approved project operations.
- Remediation workspace.
- Base Git commit.
- Automatic formatting preference.

Authorization is enforced through shared services and
configured hooks rather than relying exclusively on
language model instructions.

### Workspace Separation

Remediation is performed in a dedicated Git worktree.

This separates remediation changes from the original
application working directory and allows developers to
inspect changes before accepting them.

Git worktrees are not operating system security sandboxes.

## MCP Integration

The plugin includes a local MCP server named `ecr-tools`.

The MCP server exposes engineering capabilities through
shared services.

```mermaid
flowchart LR
    Claude[Claude Code]
    Claude --> MCP[ecr-tools MCP Server]

    MCP --> Detection[Project Detection]
    MCP --> Context[Execution Context]
    MCP --> Validation[Validation Service]
    MCP --> Git[Git Service]

    Validation --> Factory[Adapter Factory]

    Factory --> Python[Python Adapter]
    Factory --> DotNet[.NET Adapter]
    Factory --> Node[Node Adapter]

    Context --> Guard[Workspace Guard]
    Guard --> Audit[Audit Logger]
```

### MCP Tool Capabilities

| Tool                      | Purpose                                   |
| ------------------------- | ----------------------------------------- |
| `ping`                    | Check MCP server availability             |
| `detect_projects`         | Detect projects and programming languages |
| `get_remediation_context` | Inspect the approved remediation context  |
| `get_changed_files`       | Inspect tracked and untracked Git changes |
| `check_formatting`        | Check formatting in an approved project   |
| `format_file`             | Format an approved existing source file   |
| `lint_project`            | Run project-specific static analysis      |
| `build_project`           | Build an approved project                 |
| `test_project`            | Execute approved project tests            |
| `type_check_project`      | Execute configured type checking          |
| `validate_project`        | Validate one or all approved projects     |

Project validation uses the language adapter associated
with the selected project.

When a project manifest is supplied, validation is
restricted to that approved project.

When no manifest is supplied, validation covers the
projects recorded in the approved remediation context.

Only approved project operations may be executed.

Workspace integrity is verified before and after
individual validation operations.

Tool availability depends on the execution mode,
language adapter, project configuration and approved
remediation scope.

The MCP server is configured through `.mcp.json`.

The tool names and input contracts are defined in
`mcp_server/server.py`.

## Pluggable Language Adapter Architecture

Language-specific engineering operations are implemented
through a shared adapter abstraction.

```mermaid
classDiagram
    class BaseAdapter {
        +format_file()
        +check_formatting()
        +lint()
        +test()
        +build()
        +type_check()
    }

    class PythonAdapter
    class DotNetAdapter
    class NodeAdapter

    BaseAdapter <|-- PythonAdapter
    BaseAdapter <|-- DotNetAdapter
    BaseAdapter <|-- NodeAdapter

    class AdapterFactory {
        +create()
    }

    AdapterFactory --> PythonAdapter
    AdapterFactory --> DotNetAdapter
    AdapterFactory --> NodeAdapter
```

Not every adapter implements every optional operation.

### Language-Specific Tooling

| Operation     | Python                  | C#/.NET        | JavaScript        | TypeScript        |
| ------------- | ----------------------- | -------------- | ----------------- | ----------------- |
| Formatting    | Ruff                    | dotnet format  | Prettier          | Prettier          |
| Linting       | Ruff                    | .NET analyzers | ESLint            | ESLint            |
| Build         | Not required for sample | dotnet build   | Project dependent | Project dependent |
| Testing       | pytest                  | dotnet test    | Vitest            | Vitest            |
| Type checking | Not configured          | Compiler       | Not configured    | tsc               |

## Security Architecture

Enterprise Code Review implements application-level
security controls for guarded remediation.

These include:

- Explicit developer approval.
- Approved finding boundaries.
- Approved file boundaries.
- Approved project boundaries.
- Approved operation boundaries.
- Workspace path validation.
- Remediation session management.
- Git workspace integrity checks.
- PreToolUse authorization hooks.
- PostToolUse formatting controls.
- Structured audit logging.
- Post-remediation validation.

### Defense-in-Depth Approach

```mermaid
flowchart TD
    Approval[Developer Approval]
    Approval --> Session[Approved Session Context]
    Session --> Workspace[Worktree Boundary]
    Workspace --> Files[File Authorization]
    Files --> Projects[Project Authorization]
    Projects --> Operations[Operation Authorization]
    Operations --> Execution[Controlled Tool Execution]
    Execution --> Audit[Audit Logging]
    Audit --> Validation[Final Validation]
    Validation --> Human[Developer Acceptance]
```

These controls reduce the risk of unintended modifications
but do not constitute comprehensive process isolation.

For detailed security limitations and vulnerability
reporting guidelines, see [SECURITY.md](SECURITY.md).

## Repository Structure

```text
enterprise-code-review/
├── .claude-plugin/
│   └── plugin.json
├── .claude/
│   └── settings.json
├── .mcp.json
├── agents/
├── config/
│   ├── language-policy.json
│   ├── remediation-policy.json
│   └── review-policy.json
├── docs/
├── hooks/
│   └── hooks.json
├── mcp_server/
│   └── server.py
├── references/
├── samples/
│   ├── python-payment-api/
│   ├── dotnet-payment-api/
│   ├── javascript-payment-api/
│   └── typescript-payment-api/
├── schemas/
├── scripts/
├── services/
│   └── adapters/
├── skills/
│   ├── code-review/
│   ├── remediate/
│   └── validate/
├── tests/
│   ├── unit/
│   └── evaluation/
├── pyproject.toml
├── uv.lock
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
└── SECURITY.md
```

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

### Local Plugin Installation

Clone the repository:

```bash
git clone https://github.com/devlab-sasi/enterprise-code-review.git
cd enterprise-code-review
```

Install locked plugin dependencies:

```bash
uv sync --locked
```

Validate the plugin:

```bash
claude plugin validate .
```

Store the absolute plugin path:

```bash
export PLUGIN_ROOT="$(pwd -P)"
```

The current MCP configuration uses uv to launch the
local MCP server.

The plugin environment must be prepared before launching
Claude Code with the plugin.

### Marketplace Installation

Claude Code marketplace distribution is planned as part
of the release process.

Until marketplace installation has been published and
verified, use the local plugin installation method.

## Quick Start

### Step 1 - Navigate to the Target Repository

```bash
cd /absolute/path/to/target-repository
```

### Step 2 - Launch Claude Code

```bash
ECR_MODE=review \
ECR_REVIEW_WORKSPACE="$(pwd -P)" \
CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=2 \
claude --plugin-dir "$PLUGIN_ROOT" \
    --permission-mode plan
```

### Step 3 - Verify MCP Connectivity

Inside Claude Code:

```text
/mcp
```

Confirm that the `ecr-tools` MCP server is connected.

### Step 4 - Detect Projects

Ask Claude:

```text
Use detect_projects to identify the projects
and programming languages in this repository.
```

### Step 5 - Execute Code Review

```text
/enterprise-code-review:code-review
```

Review a specific directory:

```text
/enterprise-code-review:code-review src
```

The review workflow generates structured findings
and presents them to the developer.

## Executing Guarded Remediation

After reviewing the generated findings, select the
findings that should be remediated.

Invoke the remediation skill:

```text
/enterprise-code-review:remediate
```

Provide the generated report path and selected finding
identifiers as required by the remediation skill.

The workflow will guide the developer through:

1. Selecting findings.
2. Reviewing proposed source files.
3. Reviewing proposed projects and operations.
4. Providing explicit approval.
5. Creating the remediation session.
6. Creating the remediation worktree.
7. Preparing the target project environment.
8. Launching a separate guarded Claude Code session.
9. Executing the approved remediation.
10. Validating the resulting changes.

The guarded Claude session must be launched using the
command generated by the remediation session manager.

Do not reuse the original review session for guarded
source code modifications.

## Preparing Project Dependencies

Execute dependency preparation commands manually
inside the intended target project or remediation
worktree.

Only prepare dependencies for trusted projects.

### Python

```bash
uv sync --locked
```

### C#/.NET

For projects with NuGet lock files:

```bash
dotnet restore --locked-mode
```

For repositories containing multiple projects, specify
the appropriate solution or project manifest.

### JavaScript and TypeScript

```bash
npm ci
```

Dependency installation should not be performed
automatically by the remediation agent.

## Validation

After remediation, invoke the validation skill:

```text
/enterprise-code-review:validate
```

Applicable validation operations may include:

- Formatting checks.
- Linting.
- Compilation.
- Type checking.
- Unit testing.
- Workspace integrity checks.
- Approved file scope verification.
- Review finding resolution verification.

Inspect the resulting Git diff before accepting changes.

```bash
git status --short

git diff --stat

git diff
```

The developer remains responsible for accepting,
committing and merging remediation changes.

## Audit Logging

Remediation sessions and audit logs are stored locally
under the Enterprise Code Review application directory.

```text
~/.enterprise-code-review/
├── sessions/
└── audit/
```

Audit information supports investigation of:

- Approved remediation context.
- Allowed and denied file operations.
- Formatting operations.
- Engineering tool execution.
- Validation outcomes.
- Authorization failures.

Audit logs may contain sensitive engineering context.

Review and sanitize logs before sharing them.

Local audit logs are not inherently immutable or
tamper-proof.

## Sample Applications

The repository includes sample payment applications
for each implemented language.

| Sample     | Location                         |
| ---------- | -------------------------------- |
| Python     | `samples/python-payment-api`     |
| C#/.NET    | `samples/dotnet-payment-api`     |
| JavaScript | `samples/javascript-payment-api` |
| TypeScript | `samples/typescript-payment-api` |

The sample applications contain intentionally seeded
code review issues.

They are intended for demonstrations, testing and
evaluation, not production deployment.

### Python Sample Setup

From the plugin root:

```bash
cd samples/python-payment-api

uv sync --locked

uv run --locked python -m pytest -v
```

### C# Sample Setup

From the plugin root:

```bash
cd samples/dotnet-payment-api

dotnet restore PaymentApi.slnx --locked-mode

dotnet build PaymentApi.slnx --no-restore

dotnet test PaymentApi.slnx --no-restore
```

### JavaScript Sample Setup

From the plugin root:

```bash
cd samples/javascript-payment-api

npm ci

npm test
```

### TypeScript Sample Setup

From the plugin root:

```bash
cd samples/typescript-payment-api

npm ci

npm test
```

JavaScript and TypeScript setup instructions are
provided for development purposes.

Their complete plugin workflows have not yet
completed end-to-end validation.

## Development and Testing

From the plugin root, synchronize dependencies:

```bash
uv sync --locked
```

Run the plugin unit tests:

```bash
uv run --locked --no-sync python -m pytest tests/unit -v
```

Validate the Claude Code plugin:

```bash
claude plugin validate .
```

Check Git whitespace errors:

```bash
git diff --check

git diff --cached --check
```

The unit test suite includes modules covering:

- Language detection.
- Project detection.
- Project resolution.
- Adapter creation.
- Language adapters.
- Project authorization.
- Workspace authorization.
- Remediation session management.
- Git worktree management.
- PreToolUse hooks.
- PostToolUse hooks.
- MCP server behavior.
- Multi-language validation.
- Structured report validation.

## Evaluation Framework

The evaluation framework is being developed as part
of the release preparation process.

### Review Evaluation Metrics

| Metric               | Description                                   |
| -------------------- | --------------------------------------------- |
| Precision            | Correct findings divided by reported findings |
| Recall               | Detected defects divided by known defects     |
| F1 Score             | Harmonic mean of precision and recall         |
| False Positive Count | Number of incorrectly reported findings       |
| Duplicate Findings   | Redundant findings across reviewers           |
| Review Latency       | End-to-end review execution time              |
| Token Consumption    | Model token usage where available             |

### Remediation Evaluation Metrics

| Metric                  | Description                                         |
| ----------------------- | --------------------------------------------------- |
| Finding Resolution Rate | Approved findings successfully resolved             |
| Build Success Rate      | Remediation attempts resulting in successful builds |
| Test Pass Rate          | Remediation attempts passing applicable tests       |
| Regression Rate         | Remediation attempts introducing regressions        |
| Scope Violation Rate    | Remediation attempts with unauthorized changes      |
| Human Acceptance Rate   | Remediation attempts accepted by developers         |

### Architecture Evaluation

The planned benchmark will compare:

- Single-agent code review.
- Flat multi-agent code review.
- Hierarchical multi-agent code review.

The initial evaluation will focus on Python and C#.

Benchmark results will be published after the evaluation
framework has been implemented and executed.

No quantitative performance or accuracy claims are
made before measurements are available.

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
- Marketplace distribution is pending.

Use trusted target repositories or appropriately
isolated execution environments.

All generated findings and remediation changes
should be independently reviewed by developers.

## Project Roadmap

| Phase | Description                            | Status      |
| ----- | -------------------------------------- | ----------- |
| 1     | Python foundation                      | Completed   |
| 2     | Hierarchical multi-agent orchestration | Completed   |
| 3     | Skills and plugin packaging            | Completed   |
| 4     | Structured review and remediation      | Completed   |
| 5     | Guarded remediation and hooks          | Completed   |
| 6     | MCP integration and shared services    | Completed   |
| 7     | Multi-language implementation          | Completed   |
| 8     | Distribution, evaluation and release   | In Progress |

### Future Enhancements

- JavaScript end-to-end validation.
- TypeScript end-to-end validation.
- Polyglot integration testing.
- Containerized execution isolation.
- Continuous integration and automated release gates.
- Pull request integration.
- Expanded benchmark datasets.
- Centralized enterprise policy management.
- Tamper-resistant audit storage.
- Additional programming language adapters.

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
