# Enterprise Code Review

A Claude Code plugin for enterprise software
code review using hierarchical multi-agent
orchestration.

## Supported Languages

- Python - Supported
- C#/.NET - Planned
- JavaScript - Planned
- TypeScript - Planned

## Features

- Hierarchical multi-agent orchestration
- Security analysis
- Performance analysis
- Code quality analysis
- Test coverage analysis
- Language-specific review guidelines
- Structured JSON findings
- Deterministic report validation
- Read-only code review

## Prerequisites

- Claude Code with nested subagent support
- Python 3.12 or later
- uv or pip for report validation
- Git for development and integrity checks

## Dependency Setup

From the plugin directory:

    uv sync --locked

Alternatively:

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

## Local Plugin Usage

Navigate to the repository being reviewed.

    CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=2 \
    claude --plugin-dir /absolute/path/to/plugin \
        --permission-mode plan

Inside Claude Code:

    /enterprise-code-review:code-review

Review a specific directory:

    /enterprise-code-review:code-review src

## Architecture

Main Claude Agent
-> Code Review Skill
-> Code Review Coordinator
-> Security Reviewer
-> Performance Reviewer
-> Code Quality Reviewer
-> Test Reviewer

## Security

The review workflow is designed to be read-only.

No automatic remediation is performed.

## Roadmap

- Human-approved remediation
- Git worktree isolation
- Formatting hooks
- MCP integration
- Multi-language support
- GitHub marketplace distribution
