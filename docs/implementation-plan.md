# Enterprise Code Review: Claude Code Plugin Implementation Plan

Status: proposed implementation baseline. Python is the first supported review language; C# follows, then JavaScript/TypeScript. The review engine remains Python and uses uv throughout.

This plan consolidates the requirements visible in the current conversation and repository. Earlier discussion is not present in this checkout; additional organizational decisions can be incorporated without changing the language adapter approach.

## 1. Outcome and scope

Build an installable Claude Code plugin that combines deterministic analysis with Claude's contextual review of code changes. Produce actionable findings tied to source locations, supported by evidence, with consistent enterprise policies and reports.

Phase 1 delivers Python review through a local Claude Code workflow, then an automated CI workflow using the same contracts. Developers can review staged changes, working-tree changes, or changes against a specified Git base. CI reviews an immutable base/head pair.

Review categories include correctness, defensive security checks, reliability, maintainability, performance, API behavior, and missing regression tests. Findings should explain a concrete failure scenario and suggest a focused remedy. Formatting feedback belongs primarily to deterministic tools.

Phase 1 does not include autonomous fixes, automatic merging, an administration UI, a distributed service, or full semantic analysis of every language. A review is advisory during the pilot; selected validated rules can become blocking later.

## 2. Current repository baseline

The repository currently contains `pyproject.toml` and `uv.lock`, with no application implementation or commits. The project declares:

- Python `>=3.12` and the description “Multi-language enterprise code review plugin for Claude Code.”
- FastAPI and Uvicorn as runtime dependencies.
- pytest, HTTPX, and Ruff in the development dependency group.
- Ruff settings and `[tool.uv] package = false`.

Keep the existing configuration as the starting point. During implementation, add a build backend and a `src/` package, remove `package = false`, and expose an `ecr` console command. Regenerate the lockfile through uv after dependency changes. FastAPI/Uvicorn can move into an optional API extra when an API is actually needed.

## 3. Architecture decisions

| Area | Decision | Purpose |
| --- | --- | --- |
| Developer interface | Native Claude Code plugin with namespaced skills | Install and use the review workflow in existing Claude Code sessions |
| Review engine | Python package and CLI managed by uv | Share collection, analysis, policy, validation, and reporting |
| Claude integration | Claude Code performs interactive reasoning; Agent SDK supports later headless runs | Avoid starting a second model session inside each interactive review |
| Tool boundary | Local stdio MCP server exposing narrow review tools | Give Claude controlled access to the shared engine |
| Language support | Versioned adapter protocol and explicit adapter registry | Add C# and JS without rewriting review orchestration |
| Configuration | Versioned TOML policy with validated defaults | Reproducible repository and organization rules |
| Reports | JSON as the canonical result; Markdown for people; SARIF for supported integrations | Reuse findings across local and CI workflows |
| Hosting | Local process and isolated CI job first | Deliver the plugin before introducing a hosted service |

Claude Code plugins package skills, hooks, agents, and MCP servers. The proposed plugin uses a manifest, review skills, and an MCP server; dedicated agents and lifecycle hooks can be added when evaluations show a benefit. See the [Claude Code plugin overview](https://code.claude.com/docs/en/plugins/overview).

The [Agent SDK](https://code.claude.com/docs/en/agent-sdk/overview) embeds the Claude Code agent loop in Python or TypeScript. It is a headless execution option, not a requirement for every interactive plugin invocation. Automated runs use an approved API authentication method and an explicitly configured model.

```mermaid
flowchart TD
    A[Developer: Claude Code review skill] --> B[Local MCP tools]
    B --> C[Python review engine]
    C --> D[Git change snapshot and bounded context]
    C --> E[Language adapter]
    E --> F[Deterministic analyzers]
    D --> G[Review evidence bundle]
    F --> G
    G --> H[Claude contextual review]
    H --> I[Schema and evidence validation]
    I --> J[Policy, deduplication, and reporting]
    K[CI: headless Agent SDK runner] --> B
```

The diagram represents a logical pipeline. In an interactive session, Claude is the caller of MCP tools and returns structured candidates for validation. In CI, the SDK runner drives that same workflow. Deterministic findings remain available if the model step fails, with the overall run marked incomplete.

## 4. Core review contract

Define these models before building language-specific logic:

| Model | Required information |
| --- | --- |
| `ReviewRequest` | Repository root, scope, immutable base/head when applicable, language selection, policy version, budgets |
| `ChangeSet` | Snapshot identity, changed paths, statuses, old/new line maps, diff hunks, excluded files and reasons |
| `ContextBundle` | Selected source, relevant definitions/tests/configuration, evidence IDs, truncation and coverage metadata |
| `Finding` | Stable fingerprint, rule/category, severity, confidence, path/line range, explanation, evidence references, remedy, source |
| `ToolResult` | Analyzer/version, execution status, findings, duration, sanitized diagnostics, coverage |
| `ReviewResult` | Run status, findings, summary, coverage gaps, policy outcome, tool/model versions, usage and timings |

Use severity values `critical`, `high`, `medium`, `low`, and `info`. Confidence is separate from severity. A severe claim with weak evidence must not become a blocking finding automatically.

Run status must distinguish `complete`, `partial`, and `failed`. Policy outcome must distinguish `pass`, `fail`, and `not_evaluated`. Skipped analysis and infrastructure failures are never silently reported as a clean review.

The language adapter exposes `detect`, `collect_context`, `run_analyzers`, and `normalize_findings`. Parsing, analyzer configuration, native toolchain requirements, and language-specific guidance stay inside the adapter. Policy and report formats remain shared.

## 5. Review execution

1. Resolve the requested scope and establish a snapshot. For branch review, record base/head commits and the merge base; for local staged or unstaged review, capture the relevant index/working-tree content. Detect changes during the run and request a rerun instead of mixing versions.
2. Apply file-size, file-count, generated-code, binary, secret-file, and vendor exclusions before assembling model context. Honor configured ignore rules and report coverage gaps.
3. Detect supported languages and dispatch to adapters. Unsupported languages are identified as skipped, rather than described as reviewed.
4. Run approved deterministic analyzers with bounded time and output. By default, report findings on changed lines and directly affected symbols; include pre-existing findings only when they explain a newly introduced problem.
5. Assemble a bounded evidence bundle: diff, enclosing symbols, selected callers, nearby tests, applicable policy, and tool findings. Phase 1 uses Git and Python AST context; a vector database is unnecessary for this milestone.
6. Ask Claude to identify concrete defects, cite bundle evidence, avoid duplicate tool feedback, and return schema-conforming candidates. Record the configured model and prompt version.
7. Validate every candidate against the snapshot and evidence bundle. Reject nonexistent paths, invalid line ranges, missing evidence, and malformed output. Evidence validation confirms references exist; human evaluation still determines whether a claim is correct.
8. Normalize and deduplicate results, apply suppressions and thresholds, then generate JSON and Markdown. Track omitted context and failed tools alongside the findings.
9. In CI, optionally map eligible findings to diff positions and produce SARIF. Posting comments requires an explicitly enabled publisher workflow; the first pilot uploads report artifacts only.

Large reviews use bounded per-file or per-symbol batches, followed by a bounded cross-file synthesis pass. Record which files and relationships were actually reviewed. Exceeding the budget yields a partial review with clear coverage, not an unsupported claim of full coverage.

## 6. Phase 1: Python implementation

### Milestone 1A — Package and contracts

- Create the installable Python package, CLI entry point, configuration loader, typed models, and adapter protocol.
- Use Pydantic for input/output validation, an MCP SDK for the local tool server, and a small CLI framework such as Typer. Declare direct dependencies explicitly.
- Add an explicit Python adapter registry; defer discovery of third-party executable adapters until there is a trusted distribution model.
- Add `.gitignore`, `.python-version`, example policy, setup instructions, and a CI workflow.

Exit: a fresh checkout installs with uv, the CLI loads validated policy, and a fixture review can emit an empty but valid report without contacting Claude.

### Milestone 1B — Git changes and Python analysis

- Support staged, unstaged, and base/head review scopes with well-defined semantics.
- Handle added/deleted/renamed files, absent upstream references, missing merge bases, shallow checkouts, and repositories with no initial commit.
- Build Python AST context with explicit parser-version support. Report syntax unsupported by the engine runtime; use a compatible parser/runtime when reviewing newer Python syntax.
- Integrate Ruff for lint feedback, Bandit for established Python security rules, and pip-audit for supported dependency inputs. Verify each tool's input/output contract before committing to an adapter.
- Audit dependency changes using a supported, reproducibly exported dependency set; do not assume every scanner accepts `uv.lock` directly.
- Make mypy an opt-in analyzer for repositories with an established typing configuration.
- Do not run target-project tests or install its dependencies as part of the default review. Optional test/type-check execution uses an explicit isolated profile.

Exit: deterministic review works without model credentials, produces normalized findings, and reports tool errors and unsupported inputs accurately.

### Milestone 1C — Claude Code plugin

- Add plugin `enterprise-code-review` with `.claude-plugin/plugin.json`.
- Add `skills/review/SKILL.md` and `skills/explain/SKILL.md` for `/enterprise-code-review:review` and `/enterprise-code-review:explain`.
- Expose narrow MCP tools: prepare a review, retrieve bounded context, submit candidate findings, and finalize a report. Keep authoritative run state in the engine.
- Validate repository roots, snapshot IDs, evidence IDs, and artifact paths at the tool boundary. Do not expose a generic shell execution MCP tool.
- Route deterministic collection through the engine, Claude reasoning through the current session, and candidate validation back through the engine.
- Keep read-only review as the default. Omit automatic review hooks initially to avoid unexpected runs and cost.

Exit: load the plugin locally and complete a Python review using the packaged workflow, including structured validation and local reports.

### Milestone 1D — Enterprise policy and report quality

- Implement centrally supplied organization policy plus repository customization. Organization constraints define which settings repositories may override; proposed repository changes cannot weaken the active CI policy.
- Add include/exclude patterns, enabled rules, minimum confidence, severity thresholds, context budgets, and analyzer timeouts.
- Support suppressions with rule/fingerprint, rationale, owner, and expiry. Track suppressions in the report and reject malformed entries.
- Stabilize finding fingerprints across small line shifts using rule, path, and normalized symbol/evidence identity.
- Separate analyzer facts from model judgments in reports. Avoid storing model chain-of-thought; retain concise evidence and conclusions.
- Generate Markdown and canonical JSON, then SARIF with validated location mapping.

Exit: the same snapshot and policy produce repeatable deterministic results; model variability is measured through evaluations. Invalid or expired suppressions cannot silently hide blocking findings.

### Milestone 1E — Headless CI and distribution

- Add a headless Agent SDK runner using the same plugin/tool contracts, with bounded turns, time, tokens, and cost.
- Pin a tested Claude Code/SDK combination and model configuration. Use a CI secret manager for API credentials.
- Build the engine wheel and distribute it through an approved internal package index or approved release artifact channel.
- Publish the plugin through a private marketplace. Tie plugin and engine versions to a tested compatibility matrix.
- Upload reports as CI artifacts first. Add idempotent pull-request publishing later using a dedicated least-privilege publisher and the reviewed head SHA.
- Separate review execution from publishing credentials. Reject stale results when the PR head changes.

Exit: an isolated CI run reviews a fixed Python change, uploads validated artifacts, and handles model/tool failures without publishing a false pass.

### Milestone 1F — Pilot and release gate

- Pilot on a small set of representative Python repositories, including a service, a library, and a repository with limited tests.
- Start in advisory mode and capture developer feedback on accepted, incorrect, duplicate, and low-value findings.
- Build a labeled evaluation set with real or intentionally seeded bugs, clean changes, missing context, injection attempts, and analyzer failures.
- Agree on pilot targets before measurement. Suggested initial targets: at least 80% precision for high/critical findings on the labeled set, zero invalid source locations in released reports, and explicit status for every skipped or failed analyzer.
- Track recall on seeded defects, latency, cost per review, coverage, and duplicate rate. Calibrate time/cost budgets from actual repository sizes.
- Enable blocking only for selected validated rules after the evaluation gate; do not infer production readiness from a single aggregate quality score.

Exit: documented evaluation results, installation guide, operating guide, known limitations, and a versioned Phase 1 release.

Milestones are ordered dependencies, not fixed delivery dates. Estimate effort after the first end-to-end Python review, when analyzer integration and review-quality costs are visible.

## 7. uv development and distribution workflow

Use one Python project and lockfile initially. Adopt a uv workspace only when independently released Python packages justify it. uv manages the Python engine; it does not replace .NET or Node package managers.

After the package and dependencies exist, the development workflow is:

```bash
uv python pin 3.12
uv sync --locked --group dev
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest
uv build
```

Commit `pyproject.toml`, `uv.lock`, and `.python-version`; exclude `.venv`, credentials, and review artifacts. Pin uv itself in CI. Change dependencies through reviewed uv updates. `--locked` rejects outdated project metadata instead of modifying the lockfile; see [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/).

Planned CLI interface, to implement in Phase 1:

```bash
# Deterministic local review; no model invocation.
uv run --locked ecr review --staged --mode static

# Headless Claude review of committed changes.
uv run --locked ecr review --base origin/main --head HEAD --mode claude

# Local plugin development, after the plugin files exist.
claude plugin validate plugins/enterprise-code-review
claude --plugin-dir ./plugins/enterprise-code-review
```

The local plugin commands follow the [plugin creation guide](https://code.claude.com/docs/en/plugins/create). Plugin skills and MCP configuration belong at the plugin root; only the manifest belongs under `.claude-plugin/`, as described in the [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference).

For an installed plugin, launch an exactly versioned engine using `uv tool run --from enterprise-code-review==<released-version> ecr mcp`, supplied as executable/argument arrays rather than assembled shell text. This syntax is a release-template placeholder. Provision the tested package and its environment during installation; an offline review must not trigger a network install. Use explicit approved indexes, persistent caches, and a tested artifact set. Pinning only the top-level package is insufficient to reproduce its transitive environment; build the enterprise runtime from the release lockfile or an equivalent locked deployment artifact. See [uv tools](https://docs.astral.sh/uv/guides/tools/).

Keep plugin installation data separate from the target repository. Anchor the engine environment to the installed plugin/runtime, and pass the target repository as an explicit validated argument. Running uv in an arbitrary reviewed repository must not select that repository's project configuration.

## 8. Proposed repository layout

```text
enterprise-code-review/
  pyproject.toml
  uv.lock
  .python-version
  .github/workflows/ci.yml
  plugins/enterprise-code-review/
    .claude-plugin/plugin.json
    .mcp.json
    skills/review/SKILL.md
    skills/explain/SKILL.md
  src/enterprise_code_review/
    cli.py
    core/                 # Requests, orchestration, snapshots, budgets
    git/                  # Diff extraction and line mapping
    context/              # Bounded context and evidence bundles
    adapters/
      base.py
      python/
    analyzers/            # Approved subprocess runners and normalizers
    claude/               # Headless runner and versioned prompt templates
    policy/               # Configuration, thresholds, suppressions
    reporting/            # JSON, Markdown, SARIF
    mcp/                  # Narrow stdio tools
  policies/default.toml
  tests/
    unit/
    integration/
    fixtures/
    evaluations/
  docs/implementation-plan.md
```

Add C# and JavaScript adapter directories when their phases begin. Avoid empty services and speculative packages in the first implementation.

## 9. Enterprise execution controls

Repository content, comments, dependency metadata, and analyzer output are untrusted input. They may inform a review but cannot authorize tools, change organization policy, or replace system instructions. Read CI policy from a trusted source/base, not the pull request being reviewed.

Use filesystem-root checks, symlink boundary checks, subprocess argument arrays, command allowlists, bounded output, and per-tool timeouts. A model permission setting is not an operating-system sandbox: CI needs process/container isolation and explicit filesystem/network restrictions.

Do not execute repository-provided build scripts, plugins, analyzer configuration with executable behavior, or tests in a privileged environment. Prefer trusted analyzer configuration and isolate any opt-in execution. For forked pull requests, keep untrusted code away from secrets; privileged publishing uses validated artifacts and never executes the proposed code.

Exclude known secret files and redact recognized credentials before model submission or logging. Restrict outbound access to approved endpoints. Configure retention for reports and source context; default to retaining report metadata and minimal evidence rather than full repository copies. Record policy, prompt, tool, plugin, engine, and model versions for auditability.

The first hosted API is a later deployment option. When needed, add authenticated access, tenant isolation, authorization, quotas, durable jobs, and retention controls around the existing engine. FastAPI remains a delivery interface rather than the location of review logic.

## 10. Phase 2: C# and .NET

Keep orchestration in Python. Add a C# adapter and a small Roslyn-based .NET companion executable that emits the shared JSON contract.

- Detect `.cs`, `.csproj`, `.sln`, and supported solution formats; identify target frameworks and configured SDKs.
- Use Roslyn syntax/semantic APIs and existing .NET analyzers for symbol context and deterministic diagnostics. Offer syntax-only review when restore/build is unavailable, with reduced coverage recorded.
- Run restore, build, and tests only in the isolated execution profile. These operations can execute project-controlled code or contact package feeds.
- Add guidance and fixtures for ASP.NET authorization, nullability, async/cancellation, dependency injection lifetimes, resource disposal, and Entity Framework query behavior.
- Manage native tools with the .NET SDK, approved NuGet feeds, and the repository's established SDK/package pinning. uv continues managing the Python engine.

Exit: C# uses the existing request, evidence, policy, report, and CI contracts, with adapter-specific toolchain setup and passing cross-language regression checks.

## 11. Phase 3: JavaScript and TypeScript

Add a JS/TS adapter with a Node companion where compiler or ESLint APIs are needed.

- Detect `.js`, `.jsx`, `.ts`, `.tsx`, workspaces, and supported package-manager lockfiles.
- Normalize ESLint output and TypeScript compiler diagnostics. Use compiler APIs for TS symbol context and a suitable parser for JS/JSX.
- Start with a bounded framework profile, then add React and server-side profiles as separate evaluated capabilities.
- Review async behavior, authorization, input validation, unsafe DOM usage, API contracts, and dependency changes.
- Honor the target project's Node/package-manager versions and lockfile in isolation; disable lifecycle scripts by default. Do not assume every dependency audit tool supports every lockfile.

Exit: mixed Python/C#/JS reviews produce one deduplicated report with explicit per-language coverage and no changes to the core contracts.

## 12. Verification and implementation order

Prioritize meaningful contract and integration checks: diff mapping across renames/deletions, source evidence validation, policy precedence, suppression expiry, subprocess timeout/error handling, malformed model responses, model outage, budget exhaustion, secret exclusion, and tool-boundary injection attempts.

Use fixture repositories and recorded/mock model responses for routine CI. Run separately budgeted live-model evaluations on prompt/model upgrades. Validate plugin loading and an installed-wheel workflow outside the development checkout before release. Cross-platform smoke tests should cover the enterprise platforms actually supported by the release.

The first implementation increment is a complete vertical slice: staged Python diff → Ruff → normalized JSON/Markdown → Claude Code review skill → validated contextual findings. Add broader analyzers, organization policy, headless CI, and publishing in that order. This exposes integration and review-quality problems before investing in more languages or a hosted platform.
