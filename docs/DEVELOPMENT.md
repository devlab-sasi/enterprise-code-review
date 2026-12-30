# Development and Testing

[Back to README](../README.md) · [Architecture](ARCHITECTURE.md)

## Local Plugin Development

Clone the repository:

```bash
git clone https://github.com/devlab-sasi/enterprise-code-review.git
cd enterprise-code-review
```

Install locked development dependencies:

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

Use `--plugin-dir` when launching Claude Code with the local
development version. Disable any marketplace-installed instance
before testing the local development version to avoid potential
plugin loading conflicts.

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

See [CONTRIBUTING.md](../CONTRIBUTING.md) for contribution guidelines.
