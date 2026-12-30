# Architecture

[Back to README](../README.md)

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
reporting guidelines, see [SECURITY.md](../SECURITY.md).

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
