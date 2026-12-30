# Running Enterprise Code Review

[Back to README](../README.md) · [Setup guide](SETUP.md)

Complete setup first. Use trusted repositories and independently review AI findings and changes.

## Quick Start

### Step 1 - Navigate to the Target Repository

Open a terminal and navigate to the application repository
that you want to review.

```bash
cd /absolute/path/to/target-repository
```

Verify that the repository is managed by Git:

```bash
git status
```

A clean Git working directory is required before
creating a remediation worktree.

Ensure generated review reports are excluded from Git tracking
by adding this entry to the target repository's `.gitignore`:

```gitignore
/reports/
```

Commit this configuration before starting the review if it is
not already configured.

### Step 2 - Launch Claude Code in Review Mode

For a plugin installed through the GitHub marketplace:

```bash
ECR_MODE=review \
ECR_REVIEW_WORKSPACE="$(pwd -P)" \
CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=2 \
claude
```

For local plugin development:

```bash
ECR_MODE=review \
ECR_REVIEW_WORKSPACE="$(pwd -P)" \
CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=2 \
claude --plugin-dir "$PLUGIN_ROOT"
```

The plugin automatically initializes its Python
environment during MCP startup.

No manual virtual environment activation is required.

### Step 3 - Verify MCP Connectivity

Inside Claude Code:

```text
/mcp
```

Confirm that the ecr-tools MCP server is connected.

### Step 4 - Detect Projects

Ask Claude:

```text
Execute the Enterprise Code Review MCP ping and
detect_projects tools.

Display the results without modifying any files.
```

Verify that the expected projects and programming
languages are detected.

### Step 5 - Execute Code Review

Review the entire repository:

```text
/enterprise-code-review:code-review .
```

Alternatively, review a specific directory:

```text
/enterprise-code-review:code-review src
```

The review workflow will:

1. Detect the applicable projects and languages.
2. Invoke the specialized reviewer agents.
3. Consolidate and deduplicate findings.
4. Generate a structured JSON review report.
5. Validate the report.
6. Present the findings to the developer.

Review reports are stored in the target repository's
reports directory.

Application source files are not modified during
the review workflow.

## Executing Guarded Remediation

Remediation requires explicit developer approval
and is performed in a separate Git worktree.

The review session and remediation session are
separate Claude Code processes.

### Step 1 - Select Findings

Review the generated findings and identify the
issues that should be remediated.

For example:

- SEC-001
- PERF-001

Use the actual finding identifiers from your
generated review report.

### Step 2 - Invoke the Remediation Skill

Inside the original Claude Code review session:

```text
/enterprise-code-review:remediate reports/review-001.json SEC-001 PERF-001
```

Replace the report path and finding identifiers
with the actual values from your review.

### Step 3 - Review and Approve the Remediation Scope

The remediation skill will present the proposed:

- Findings to be remediated.
- Source files authorized for modification.
- Projects authorized for execution.
- Test project manifests, where applicable.
- Allowed engineering operations.
- Automatic formatting preference.

Review these details carefully.

Provide explicit approval only for the intended
remediation scope.

### Step 4 - Create the Remediation Session

After approval, the plugin will:

1. Verify the original Git workspace.
2. Create an isolated Git worktree.
3. Record the base Git commit.
4. Create the approved remediation session.
5. Configure the authorized files and projects.
6. Generate a guarded Claude launch command.

The remediation session manager returns information
including:

- remediation_id
- session_path
- audit_log
- worktree
- launch_command

The launch_command is required to continue
the remediation workflow.

### Step 5 - Prepare the Remediation Worktree

Open a second operating system terminal.

Navigate to the remediation worktree path
returned by the session manager.

```bash
cd "/absolute/path/to/generated-remediation-worktree"
```

Prepare the target project dependencies using
the applicable language-specific commands
described in the [Preparing Project Dependencies](#preparing-project-dependencies)
section.

Do not install target application dependencies
in the plugin's Python environment.

Run the applicable baseline validation commands
before remediation and retain their results.

### Step 6 - Launch the Guarded Claude Session

Return to the original Claude Code review session
and locate the generated launch_command.

Copy the complete launch_command.

Paste and execute it in the second operating
system terminal.

The generated command configures:

- The remediation worktree.
- ECR_MODE=remediation.
- ECR_REMEDIATION_CONTEXT.
- ECR_AUDIT_LOG.
- The applicable plugin loading configuration.

A representative launch command is:

```bash
cd "/path/to/remediation-worktree" && \
ECR_MODE=remediation \
ECR_REMEDIATION_CONTEXT="/path/to/session.json" \
ECR_AUDIT_LOG="/path/to/audit.jsonl" \
claude --plugin-dir "/path/to/plugin"
```

The generated command includes the actual remediation
worktree, session file, audit log and plugin paths.

Always use the complete command returned by the
remediation session manager.

Do not manually construct the remediation context
or substitute a different session file.

Do not continue source code remediation inside
the original review session.

### Step 7 - Verify the Guarded Session

Inside the newly launched Claude Code session:

```text
/mcp
```

Confirm that the Enterprise Code Review MCP
server is connected.

Ask Claude:

```text
Execute get_remediation_context and get_changed_files.

Display the approved remediation context,
worktree, base commit, approved findings,
approved files, approved projects and
allowed operations.

Do not modify any files.
```

Verify that the returned information matches
the remediation scope that you approved.

Stop if the context is missing, invalid or
inconsistent with the approved session.

### Step 8 - Resume the Approved Remediation

Inside the guarded Claude Code session, submit
the following prompt:

```text
Resume the existing approved Enterprise Code
Review remediation session.

Use get_remediation_context to verify the
approved remediation scope.

Load the approved findings from the original
review report referenced by the session.

Verify the current worktree, base commit,
approved files, approved projects and allowed
operations.

Use the Enterprise Code Review remediation
agent to implement only the approved findings.

Modify only the approved files.

Respect the existing automatic formatting
preference and authorization hooks.

Do not create a new remediation session or
worktree.

Do not install dependencies or modify project
configuration.

Do not commit, merge or push any changes.

Stop after remediation and present a summary
of the implemented changes.
```

The remediation agent will implement the
approved changes within the authorized scope.

The PreToolUse hook checks file authorization
before applicable Edit and Write operations.

The PostToolUse hook performs automatic
formatting when explicitly approved.

### Step 9 - Validate the Remediation

After the remediation agent completes,
remain in the guarded Claude Code session.

Execute:

```text
/enterprise-code-review:validate
```

Review the validation results for every
approved project.

Applicable validation operations include:

- Formatting checks.
- Static analysis.
- Build verification.
- Type checking.
- Unit testing.
- Git workspace integrity checks.
- Approved file scope verification.
- Finding resolution verification.

Do not treat blocked or failed required
validation operations as successful validation.

### Step 10 - Review and Accept the Changes

Inspect the resulting Git changes from the
remediation worktree:

```bash
git status --short

git diff --stat

git diff HEAD
```

Review the implemented fixes and validation
results before accepting the changes.

The developer remains responsible for accepting,
committing and integrating remediation changes
into the original repository.

The plugin does not automatically commit,
merge or push remediation changes.

In v0.8.1, acceptance in conversation is not persisted automatically.
Keep the worktree until you have safely integrated or otherwise preserved
the accepted changes. Independently inspect the diff and validation results.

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

Restore NuGet dependencies inside the generated remediation worktree before starting remediation.

For projects with committed NuGet lock files:

```bash
dotnet restore --locked-mode
```

If the repository does not contain a solution file at its root, specify the project or solution path explicitly:

```bash
dotnet restore path/to/Application.csproj --locked-mode
dotnet restore path/to/Application.Tests.csproj --locked-mode
```

For projects without NuGet lock files, normal restore may be performed with developer approval:

```bash
dotnet restore path/to/Application.csproj
dotnet restore path/to/Application.Tests.csproj
```

Verify that the required obj/project.assets.json files exist before starting remediation.

Missing dependencies may cause automatic formatting and validation to fail.

### JavaScript and TypeScript

```bash
npm ci
```

Dependency installation should not be performed
automatically by the remediation agent.

## Baseline validation examples

Run these manually in the prepared worktree **before** launching remediation. Use the actual approved project paths and operations. Record failures as well as successes; do not automatically fix unrelated failures.

Python (from the Python project root):

```bash
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync python -m pytest -q
```

C# (from the worktree root):

```bash
dotnet format whitespace path/to/Application.csproj --verify-no-changes --no-restore
dotnet format analyzers path/to/Application.csproj --verify-no-changes --no-restore
dotnet build path/to/Application.csproj --no-restore
dotnet test path/to/Application.Tests.csproj --no-restore
```

Builds and tests execute target code. Use trusted repositories or appropriate isolation. If dependencies are missing, prepare them before any source edit. A pre-existing failure remains a failed automated check even if a developer accepts the change with an exception.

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
