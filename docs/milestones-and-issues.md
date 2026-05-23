# ForkGuard Python Rulegen Toolkit — Issues

Issues for the `Ozark-Security-Labs/forkguard-rulegen` repository (Python).

Each issue is a complete, self-contained work item. Issues are ordered by
milestone, then by dependency order within a milestone.

---

# Milestone P1: Scaffolding & IPC Contract

---

## Issue P1.1: Initialize Python project with uv

**Labels:** `type:infrastructure`, `area:ipc`, `priority:critical`,
`status:ready`, `milestone:P1`, `phase:R1`

### Summary

Bootstrap the `forkguard-rulegen` Python project with uv, the canonical
directory layout, and license headers.

### Context

First issue in the repo. Everything else depends on it.

### Acceptance criteria

- [ ] `uv init forkguard-rulegen --package` run, producing
  `pyproject.toml` and `uv.lock`
- [ ] `pyproject.toml` declares Python 3.11+ requirement
- [ ] Package name is `forkguard-rulegen`, importable as
  `forkguard_rulegen`
- [ ] Directory structure per design doc § 3:
  - `src/forkguard_rulegen/{ipc,layers/{template/templates,function_body,manual},validation,registry}`
  - `tests/{fixtures/{advisories,repos}}`
  - `scripts/`
- [ ] `LICENSE` (Apache 2.0), `NOTICE`, `CONTRIBUTING.md` (DCO),
  `CODE_OF_CONDUCT.md` (Contributor Covenant 2.1)
- [ ] `.gitignore` excludes `__pycache__`, `.venv`, `dist/`,
  `~/.forkguard-rulegen/`
- [ ] `.env.example` lists relevant env vars
- [ ] Apache 2.0 header in every Python source file

### Dependencies

None — this is the first issue.

### Verification

```bash
uv sync
uv run python -c "import forkguard_rulegen; print(forkguard_rulegen.__name__)"
```

### References

- Design: `design-02-rulegen-pipeline.md` § 3

---

## Issue P1.2: Install runtime and dev dependencies

**Labels:** `type:infrastructure`, `priority:critical`,
`status:blocked`, `milestone:P1`, `phase:R1`

### Summary

Add all runtime and development dependencies needed by the toolkit.

### Acceptance criteria

- [ ] Runtime dependencies added via `uv add`:
  - `typer` (CLI)
  - `pydantic`, `pydantic-settings` (models, config)
  - `sqlalchemy`, `alembic` (persistence)
  - `tree-sitter`, `tree-sitter-languages` (AST parsing)
  - `unidiff` (diff parsing)
  - `jinja2` (templating)
  - `pygit2` (git operations)
  - `pyyaml` (config files)
  - `httpx` (HTTP)
  - `structlog` (logging)
  - `rich` (terminal output)
  - `restrictedpython` (safe predicate evaluation)
  - `sigstore` (signing)
- [ ] Dev dependencies via `uv add --dev`:
  - `pytest`, `pytest-cov`, `pytest-asyncio`
  - `ruff` (lint + format)
  - `mypy`
  - `types-pyyaml`
- [ ] `uv.lock` is committed
- [ ] `uv sync` completes without errors

### Dependencies

Depends on: #P1.1

### Verification

```bash
uv sync
uv run python -c "import tree_sitter, pygit2, jinja2, sigstore"
```

---

## Issue P1.3: Configure linting, type-checking, and CI

**Labels:** `type:infrastructure`, `priority:critical`,
`status:blocked`, `milestone:P1`, `phase:R1`

### Summary

Configure ruff, mypy, and GitHub Actions CI for the Python project.

### Acceptance criteria

- [ ] `pyproject.toml` configures:
  - `[tool.ruff]` with line-length 100, target `py311`, select
    `E,F,W,I,B,UP,N,SIM,RUF`
  - `[tool.mypy]` with `strict = true` for
    `forkguard_rulegen.layers`,
    `forkguard_rulegen.validation`,
    `forkguard_rulegen.registry`,
    `forkguard_rulegen.ipc`
  - `[tool.pytest.ini_options]` with `addopts =
    "--cov=src/forkguard_rulegen --cov-report=term-missing"`
- [ ] `.github/workflows/ci.yml` runs on push and PR:
  - `actions/setup-python pinned to a full commit SHA for the selected release` with 3.11 and 3.12 matrix
  - `astral-sh/setup-uv pinned to a full commit SHA for the selected release`
  - `uv sync`
  - `uv run ruff check .`
  - `uv run ruff format --check .`
  - `uv run mypy src/forkguard_rulegen`
  - `uv run pytest`
- [ ] `Makefile` with targets: `install`, `lint`, `format`, `typecheck`,
  `test`, `clean`

### Dependencies

Depends on: #P1.2

### Verification

```bash
make lint typecheck test
```

---

## Issue P1.4: Add issue templates and security policy

**Labels:** `type:infrastructure`, `priority:normal`,
`status:blocked`, `milestone:P1`

### Summary

Add GitHub issue/PR templates and SECURITY.md.

### Acceptance criteria

- [ ] `.github/ISSUE_TEMPLATE/bug-report.yml`
- [ ] `.github/ISSUE_TEMPLATE/feature-request.yml`
- [ ] `.github/ISSUE_TEMPLATE/config.yml` pointing security issues to
  SECURITY.md
- [ ] `SECURITY.md` documents disclosure process
- [ ] `.github/pull_request_template.md` with DCO checkbox

### Dependencies

Depends on: #P1.1

---

## Issue P1.5: Set up structlog-based logging

**Labels:** `type:feature`, `priority:high`, `status:blocked`,
`milestone:P1`, `phase:R1`

### Summary

Configure structlog for project-wide structured logging, JSON output by
default.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/logging.py` exposes `setup(level: str,
  format: str = "json") -> structlog.BoundLogger`
- [ ] JSON formatter is the default
- [ ] Levels: debug, info, warn, error
- [ ] Logger is initialized in the CLI entry point
- [ ] Sample logs emitted by stub subcommands

### Dependencies

Depends on: #P1.2

---

## Issue P1.6: Set up pydantic-settings configuration

**Labels:** `type:feature`, `priority:high`, `status:blocked`,
`milestone:P1`, `phase:R1`

### Summary

Implement configuration sourced from env vars and an optional config file.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/config.py` defines a `Config(BaseSettings)`
  class with:
  - `db_path: Path` (default `~/.forkguard-rulegen/state.db`)
  - `cache_dir: Path` (default `~/.forkguard-rulegen/cache`)
  - `github_token: str | None`
  - `semgrep_path: str` (default `semgrep`)
  - `log_level: str` (default `info`)
  - `log_format: str` (default `json`)
- [ ] Env var prefix: `FORKGUARD_RULEGEN_`
- [ ] Tilde expansion works
- [ ] Tests cover env-based and file-based loading

### Dependencies

Depends on: #P1.2

---

## Issue P1.7: Set up SQLAlchemy and Alembic

**Labels:** `type:feature`, `priority:critical`, `status:blocked`,
`milestone:P1`, `phase:R1`

### Summary

Set up SQLAlchemy 2.x with the typed ORM API and Alembic for migrations,
covering the toolkit's data model.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/models.py` defines SQLAlchemy models for
  all tables in design doc § 5:
  - `GeneratedRule`
  - `RuleValidationRun`
  - `TemplateLibrary`
  - `ManualReviewQueue`
- [ ] Alembic configured with `migrations/` directory
- [ ] Initial migration `0001_initial.py` creates all tables
- [ ] `src/forkguard_rulegen/db.py` provides:
  - Engine factory
  - Session context manager
  - Function to run pending migrations on startup
- [ ] Tests verify migrations apply cleanly

### Dependencies

Depends on: #P1.6

---

## Issue P1.8: Define IPC schemas with pydantic

**Labels:** `type:feature`, `area:ipc`, `priority:critical`,
`status:blocked`, `milestone:P1`, `phase:R1`, `cross-repo`

### Summary

Define the pydantic models for the JSON input and output contract between
the Go CLI and Python toolkit.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/ipc/schemas.py` defines:
  - `ProcessInput` — args from the Go CLI (advisory_id, upstream,
    upstream_path, output_dir, output_format)
  - `RuleResult` — per-rule output (path, layer, language,
    validation status)
  - `ProcessOutput` — overall result (status, advisory_id, upstream,
    rules_generated[], manual_review_needed, errors[])
- [ ] All models have `model_config = ConfigDict(extra="forbid")` to
  reject unknown fields
- [ ] All models have JSON Schema export available
- [ ] A JSON Schema file is generated at `api/registry-schema.json` and
  committed
- [ ] A copy is also written to a coordinated location for the Go repo
  to consume (see #P1.9)

### Dependencies

Depends on: #P1.2

### References

- Design: `design-02-rulegen-pipeline.md` § 4.1, § 4.2

---

## Issue P1.9: Define and publish registry format schema

**Labels:** `type:feature`, `area:registry`, `priority:critical`,
`status:blocked`, `milestone:P1`, `phase:R1`, `cross-repo`,
`breaking-change`

### Summary

Define the on-disk registry format JSON Schema. This schema is the
contract between Python (writer) and Go (reader).

### Acceptance criteria

- [ ] `src/forkguard_rulegen/registry/format.py` defines pydantic models
  for:
  - `Manifest` — top-level registry index
  - `UpstreamIndex` — per-upstream advisory listing
  - `AdvisoryEntry` — per-advisory metadata
  - `RuleMetadata` — per-rule metadata
  - `ValidationReport` — validation evidence
- [ ] Schema version constant `REGISTRY_FORMAT_VERSION = "1.0.0"`
- [ ] JSON Schema exported to `schemas/registry-v1.json`
- [ ] Schema documented in `docs/registry-format.md`
- [ ] A coordination ticket on the Go repo references this schema
  (`Ozark-Security-Labs/forkguard#M7.1`)

### Dependencies

Depends on: #P1.7

---

## Issue P1.10: Wire stub CLI subcommands

**Labels:** `type:feature`, `area:ipc`, `priority:critical`,
`status:blocked`, `milestone:P1`, `phase:R1`

### Summary

Wire Typer-based CLI subcommands as stubs that print "not implemented"
but produce well-formed output where applicable.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/cli.py` defines the main Typer app
- [ ] Subcommands: `process`, `validate`, `author`, `library`,
  `registry`, `review`, `submit`, `revalidate`, `stats`, `analyze`,
  `batch`, `process-all`
- [ ] All subcommands accept their documented arguments and either:
  - Print "not implemented" and exit 1, OR
  - For `process`: emit a valid JSON `ProcessOutput` with
    `status: "not_implemented"`
- [ ] `forkguard-rulegen --help` lists all subcommands

### Dependencies

Depends on: #P1.8

### Verification

```bash
uv run forkguard-rulegen --help
uv run forkguard-rulegen process \
  --advisory-id TEST-001 \
  --upstream test/repo \
  --upstream-path /tmp/nonexistent \
  --output-dir /tmp/out \
  --output-format json | jq .status
# Outputs "not_implemented" as valid JSON
```

This completes Milestone P1.

---

# Milestone P2: Diff Analysis Infrastructure

---

## Issue P2.1: Implement language detection

**Labels:** `type:feature`, `area:diff-analysis`, `priority:high`,
`status:blocked`, `milestone:P2`, `phase:R2`

### Summary

Detect the source language of files modified in a fix commit.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/language_detector.py` exposes:
  - `def detect_language(file_path: str, repo: pygit2.Repository,
    commit_sha: str) -> Language | None`
  - `Language` enum: C, CPP, JAVA, GO, PYTHON, JAVASCRIPT, TYPESCRIPT,
    RUST
- [ ] Maps file extensions to languages (`.c` → C, `.cpp/.cc/.cxx` →
  CPP, etc.)
- [ ] Disambiguates `.h` between C and C++ by inspecting sibling files
  in the same directory at the given commit
- [ ] Returns None for unsupported languages (Ruby, PHP, etc.) and for
  non-source files
- [ ] Tests cover each language and the `.h` disambiguation case

### Dependencies

Depends on: #P1.7

### References

- Design: `design-02-rulegen-pipeline.md` § 7

---

## Issue P2.2: Implement diff analyzer with tree-sitter

**Labels:** `type:feature`, `area:diff-analysis`, `priority:critical`,
`status:blocked`, `milestone:P2`, `phase:R2`

### Summary

Parse a fix commit's diff and extract structured information: modified
functions with pre/post versions, added/removed lines, and AST-level
changes.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/diff_analyzer.py` exposes:
  - `analyze_fix_commit(repo: pygit2.Repository, fix_sha: str)
    -> DiffAnalysis`
  - `DiffAnalysis` dataclass with fields: `fix_sha`, `parent_sha`,
    `modified_files: list[ModifiedFile]`, `summary: str`
  - `ModifiedFile` with: `path`, `language`, `modified_functions:
    list[ModifiedFunction]`, `added_lines`, `removed_lines`
  - `ModifiedFunction` with: `name`, `signature`, `pre_fix_body`,
    `post_fix_body`, `change_summary`
- [ ] Uses `tree-sitter-languages` for parsing
- [ ] Filters out non-source files (tests, docs, build scripts) via a
  default exclude list and a configurable per-upstream list
- [ ] Tests use 20 real fix commit fixtures across the eight benchmark
  upstreams
- [ ] Verifies correct function extraction for each language

### Implementation notes

For each modified file:
1. Get the file's content at `fix_sha^` (pre-fix) and `fix_sha` (post-fix)
2. Parse both versions with the appropriate tree-sitter parser
3. Identify functions that exist in both with changed content
4. Extract pre/post function bodies as strings

Tests will require committing 20 fixture commits in
`tests/fixtures/repos/` — coordinate with the benchmark repo for
overlapping fixtures.

### Dependencies

Depends on: #P2.1

### Verification

```bash
uv run forkguard-rulegen analyze \
  --commit <fix-sha> \
  --upstream-path /path/to/local/openssl
# Outputs JSON with language, files, functions, pre/post versions
uv run pytest tests/test_diff_analyzer.py
```

### References

- Design: `design-02-rulegen-pipeline.md` § 8 Phase R2

---

## Issue P2.3: Implement fix commit resolver

**Labels:** `type:feature`, `area:diff-analysis`, `priority:high`,
`status:blocked`, `milestone:P2`, `phase:R2`

### Summary

Determine whether a claimed fix commit is the actual security-relevant
commit or a related artifact (merge commit, test commit, partial fix).

### Acceptance criteria

- [ ] `src/forkguard_rulegen/fix_resolver.py` exposes:
  - `resolve_fix(repo: pygit2.Repository, claimed_sha: str)
    -> ResolvedFix`
  - `ResolvedFix` dataclass with: `actual_sha`, `confidence` (float
    0-1), `resolution_reason: str`
- [ ] Heuristics applied in order:
  - If claimed_sha is a merge commit (>1 parent): walk `^2` (or other
    non-mainline) parent line, find the actual fix commit
  - If claimed_sha appears to be a "test added" or "comment added"
    commit (small diff, no logic changes): check siblings in the same PR
    for the real fix
  - Otherwise: claimed_sha is the actual fix, confidence 1.0
- [ ] Low confidence (< 0.6) results trigger `MANUAL_REVIEW`
- [ ] Tests cover at least 18 of 20 hand-labeled test cases correctly

### Dependencies

Depends on: #P2.2

### Verification

```bash
uv run pytest tests/test_fix_resolver.py
```

This completes Milestone P2.

---

# Milestone P3: Validation Harness

---

## Issue P3.1: Implement Semgrep subprocess runner

**Labels:** `type:feature`, `area:validation`, `priority:critical`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Subprocess-based Semgrep invocation with caching and structured result
parsing.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/validation/semgrep_runner.py` exposes:
  - `run_semgrep(rule_yaml: str, target_path: Path,
    timeout: int = 30) -> SemgrepResult`
  - `SemgrepResult` with: `matches: list[Match]`, `errors: list[str]`,
    `has_matches: bool`
  - `Match` with: `rule_id`, `file_path`, `start_line`, `end_line`,
    `match_text`
- [ ] Writes rule to a temp file, invokes `semgrep --json --config
  <tmpfile> <target>`, parses JSON output
- [ ] Caches results keyed by `(rule_hash, target_commit_sha)` using a
  simple file-based cache in `~/.forkguard-rulegen/cache/semgrep/`
- [ ] 30-second timeout per invocation; raises on timeout
- [ ] Tests use a minimal Semgrep rule and a tiny target file

### Dependencies

Depends on: #P1.7

### References

- Design: `design-02-rulegen-pipeline.md` § 8 Phase R3

---

## Issue P3.2: Implement git worktree-based source extraction

**Labels:** `type:feature`, `area:validation`, `priority:high`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Extract source trees at specific commits using git worktrees for fast,
parallel access during validation.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/validation/worktree.py` exposes:
  - `with_worktree(repo: pygit2.Repository, commit_sha: str) ->
    contextmanager yielding Path`
  - Creates a temporary worktree at the given commit
  - Cleans up on context exit
- [ ] Supports concurrent worktree creation (different temp dirs)
- [ ] Tests verify worktree creation and cleanup

### Dependencies

Depends on: #P1.7

---

## Issue P3.3: Implement Criterion 1 — Vulnerable-version positive match

**Labels:** `type:feature`, `area:validation`, `priority:critical`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Implement the validation criterion that requires a rule to match its
upstream's source tree at the parent of the fix commit.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/validation/criteria.py` exposes:
  - `def criterion_vulnerable_match(rule: GeneratedRule, advisory:
    Advisory, upstream_repo: pygit2.Repository) -> CriterionResult`
- [ ] `CriterionResult` includes `passed: bool`, `evidence: dict`
- [ ] On failure, evidence includes the parent commit SHA and a note
  that no matches were found
- [ ] Tests with a hand-authored rule that should match a known
  vulnerable commit

### Dependencies

Depends on: #P3.1, #P3.2

---

## Issue P3.4: Implement Criterion 2 — Patched-version negative match

**Labels:** `type:feature`, `area:validation`, `priority:critical`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Implement the validation criterion that requires a rule to NOT match
the upstream's source tree at the fix commit.

### Acceptance criteria

- [ ] `criterion_patched_no_match` function in criteria.py
- [ ] On failure, evidence includes the matched file paths and line
  numbers
- [ ] Tests with a hand-authored overmatching rule that should fail this
  criterion

### Dependencies

Depends on: #P3.3

---

## Issue P3.5: Implement Criterion 3 — Pre-introduction negative match

**Labels:** `type:feature`, `area:validation`, `priority:high`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Implement the criterion that requires a rule to NOT match the upstream
source at the commit immediately before the vulnerability was introduced,
when that commit is known.

### Acceptance criteria

- [ ] `criterion_pre_introduction_no_match` function in criteria.py
- [ ] Returns `passed=True` with a note if advisory has no
  introduced-commit SHA
- [ ] Tests with synthetic case where rule incorrectly matches code that
  predates the vulnerability

### Dependencies

Depends on: #P3.3

---

## Issue P3.6: Implement Criterion 4 — Historical noise check

**Labels:** `type:feature`, `area:validation`, `priority:high`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Implement the criterion that runs the rule against 10 random unrelated
commits in the upstream's history, requiring no matches.

### Acceptance criteria

- [ ] `criterion_historical_noise` function in criteria.py
- [ ] Samples 10 commits outside the introduced-to-fixed range
- [ ] On failure, evidence lists which commits matched
- [ ] Tests verify the criterion catches overly-broad rules

### Dependencies

Depends on: #P3.3

---

## Issue P3.7: Implement Criterion 5 — Match locality

**Labels:** `type:feature`, `area:validation`, `priority:high`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Implement the criterion that requires a rule's matches at the
vulnerable-version commit to be in files modified by the fix.

### Acceptance criteria

- [ ] `criterion_match_locality` function in criteria.py
- [ ] On failure, evidence lists matched files that are NOT in the fix
  commit's modified-files set
- [ ] Tests verify the criterion catches rules that match unrelated
  files

### Dependencies

Depends on: #P3.3

---

## Issue P3.8: Implement validation harness orchestrator

**Labels:** `type:feature`, `area:validation`, `priority:critical`,
`status:blocked`, `milestone:P3`, `phase:R3`

### Summary

Run all five criteria for a candidate rule, stopping at the first
failure, producing a structured validation report.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/validation/harness.py` exposes:
  - `validate_rule(rule: GeneratedRule, advisory: Advisory,
    upstream_repo: pygit2.Repository) -> ValidationReport`
  - `ValidationReport` includes per-criterion results, overall pass/fail,
    and aggregated evidence
- [ ] Stops at first failure for efficiency
- [ ] Logs each criterion's result via structlog
- [ ] `forkguard-rulegen validate --rule <path> --advisory <id>
  --upstream-path <path>` invokes the harness and prints a report

### Dependencies

Depends on: #P3.3, #P3.4, #P3.5, #P3.6, #P3.7

### Verification

```bash
uv run pytest tests/test_validation.py
uv run forkguard-rulegen validate \
  --rule tests/fixtures/known-good-rule.yaml \
  --advisory CVE-2024-X \
  --upstream-path /tmp/openssl-mirror
```

This completes Milestone P3.

---

# Milestone P4: Layer 2 — Function-Body Generator

---

## Issue P4.1: Implement function body extractor

**Labels:** `type:feature`, `area:layer-function-body`, `priority:high`,
`status:blocked`, `milestone:P4`, `phase:R4`

### Summary

Extract normalized function bodies from modified functions for use in
Layer 2 rule generation.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/layers/function_body/extractor.py` exposes:
  - `extract_pre_fix_bodies(diff: DiffAnalysis) -> list[FunctionBody]`
  - `FunctionBody` with: `function_name`, `language`, `signature`,
    `body_normalized`, `original_body`
- [ ] Normalization:
  - Whitespace canonicalized (multiple spaces → single space, leading
    whitespace preserved as indent level)
  - Optionally strip line comments (configurable, default True)
  - Block comments preserved (may contain security-relevant info)
- [ ] Tests verify extraction is stable across syntactically equivalent
  formatting variations

### Dependencies

Depends on: #P2.2

---

## Issue P4.2: Implement function body Semgrep rule generator

**Labels:** `type:feature`, `area:layer-function-body`, `priority:critical`,
`status:blocked`, `milestone:P4`, `phase:R4`

### Summary

Generate Semgrep rules that match the pre-fix function body and use
`pattern-not` to exclude the post-fix version.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/layers/function_body/generator.py` exposes:
  - `generate_rule(advisory: Advisory, fix_commit: Commit, body:
    FunctionBody) -> GeneratedRule`
- [ ] Produces a Semgrep YAML rule with:
  - `id` formatted as `{advisory_id_lower}-fb-{function_name}`
  - `pattern` matching the function signature + pre-fix body
  - `pattern-not` matching the same signature + post-fix body
  - `languages` set per the function's language
  - `severity: ERROR`
  - `message` referring to the advisory
- [ ] Handles Semgrep metavariable patterns appropriately so syntactic
  variations (different variable names) don't cause false negatives
- [ ] Tests verify rules generate, then pass them through the validation
  harness for sanity

### Dependencies

Depends on: #P4.1, #P3.8

---

## Issue P4.3: Wire Layer 2 into batch generation

**Labels:** `type:feature`, `area:layer-function-body`, `priority:high`,
`status:blocked`, `milestone:P4`, `phase:R4`

### Summary

Add the `forkguard-rulegen batch --strategy function_body` command that
runs Layer 2 against a set of advisories and reports results.

### Acceptance criteria

- [ ] `batch --strategy function_body --upstream <name> [--limit N]`
  works
- [ ] For each advisory, runs diff analysis, generates Layer 2 rule(s),
  validates them
- [ ] Stores results in the `generated_rules` table
- [ ] `stats --layer FUNCTION_BODY` prints pass rate and common failure
  modes
- [ ] On the OpenSSL benchmark, ≥15/20 (75%) of generated rules pass
  validation

### Dependencies

Depends on: #P4.2

### Verification

```bash
uv run forkguard-rulegen batch --strategy function_body --upstream openssl --limit 20
uv run forkguard-rulegen stats --layer FUNCTION_BODY
```

This completes Milestone P4.

---

# Milestone P5: Layer 1 — Template Library

---

## Issue P5.1: Define template format and schema

**Labels:** `type:feature`, `area:layer-template`, `priority:critical`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Define the YAML format for vulnerability-pattern templates, including
detection predicates, variable extraction, and rule templates.

### Acceptance criteria

- [ ] Schema documented in `docs/template-format.md`
- [ ] Pydantic model `Template` in
  `src/forkguard_rulegen/layers/template/library.py`
- [ ] JSON Schema generated for template files
- [ ] Schema fields:
  - `template_id`, `version`, `target_languages`
  - `detection.predicate` (Python expression, RestrictedPython-safe)
  - `detection.extract` (dict of variable extractors)
  - `rule_template` (Jinja2 template producing Semgrep YAML)
- [ ] Template files validated on load

### Dependencies

Depends on: #P1.7

### References

- Design: `design-02-rulegen-pipeline.md` § 8 Phase R5

---

## Issue P5.2: Implement safe predicate evaluator

**Labels:** `type:feature`, `area:layer-template`, `priority:critical`,
`status:blocked`, `milestone:P5`, `phase:R5`, `type:security`

### Summary

Implement a safe evaluator for template detection predicates that cannot
execute arbitrary code.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/layers/template/matcher.py` exposes:
  - `evaluate_predicate(predicate: str, context: dict) -> bool`
- [ ] Uses RestrictedPython or a custom AST-based evaluator
- [ ] Allowed operations: comparisons, boolean logic, `any`/`all`,
  attribute access on the context, string `in` checks, simple method
  calls on diff/hunk objects
- [ ] Forbidden: import, eval, exec, file I/O, network, attribute
  setting
- [ ] Tests include both safe predicates and known-malicious ones
  (verifying they fail safely)
- [ ] Performance: <10ms per evaluation

### Dependencies

Depends on: #P5.1

---

## Issue P5.3: Implement template loader and matcher

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Load templates from disk, evaluate their predicates against a diff
analysis, and return matching templates with extracted variables.

### Acceptance criteria

- [ ] `library.py` exposes:
  - `load_templates(directory: Path) -> list[Template]`
- [ ] `matcher.py` exposes:
  - `match_templates(diff: DiffAnalysis, templates: list[Template]) ->
    list[tuple[Template, dict]]`
- [ ] Returns all matching templates (a diff can match multiple)
- [ ] Variable extraction runs the template's `extract` callables
  against the diff
- [ ] Tests cover positive and negative matches

### Dependencies

Depends on: #P5.2

---

## Issue P5.4: Implement Jinja2 rule renderer

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Render a matched template with its extracted variables into a complete
Semgrep rule YAML.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/layers/template/renderer.py` exposes:
  - `render_rule(template: Template, vars: dict, advisory: Advisory)
    -> GeneratedRule`
- [ ] Uses Jinja2 with `autoescape=False` (YAML output, not HTML)
- [ ] Validates rendered output is parseable YAML and a valid Semgrep
  rule structure
- [ ] Tests verify rendering with each v1 template

### Dependencies

Depends on: #P5.3

---

## Issue P5.5: Author C/C++ vulnerability templates

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Hand-author the initial C and C++ vulnerability templates (7 templates).

### Acceptance criteria

- [ ] `src/forkguard_rulegen/layers/template/templates/c_cpp/` contains:
  - `null_check_added.yaml`
  - `bounds_check_added.yaml`
  - `length_check_added.yaml`
  - `integer_overflow_check_added.yaml`
  - `format_string_fix.yaml`
  - `use_after_free_fix.yaml`
  - `double_free_fix.yaml`
- [ ] Each template has:
  - 2-3 positive test cases (real fix commits that should match)
  - 2-3 negative test cases (similar-looking fixes that should NOT
    match)
- [ ] All generated rules from positive test cases pass the validation
  harness

### Dependencies

Depends on: #P5.4

---

## Issue P5.6: Author Java vulnerability templates

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Hand-author Java vulnerability templates (4 templates).

### Acceptance criteria

- [ ] `templates/java/` contains:
  - `null_check_added.yaml`
  - `path_traversal_fix.yaml`
  - `deserialization_filter_added.yaml`
  - `xxe_disabled.yaml`
- [ ] Positive and negative test cases per template
- [ ] Validation passes on positive cases

### Dependencies

Depends on: #P5.4

---

## Issue P5.7: Author Go vulnerability templates

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Hand-author Go vulnerability templates (3 templates).

### Acceptance criteria

- [ ] `templates/go/` contains:
  - `error_check_added.yaml`
  - `context_cancellation_added.yaml`
  - `slice_bounds_check_added.yaml`
- [ ] Positive and negative test cases per template
- [ ] Validation passes on positive cases

### Dependencies

Depends on: #P5.4

---

## Issue P5.8: Author Python vulnerability templates

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Hand-author Python vulnerability templates (3 templates).

### Acceptance criteria

- [ ] `templates/python/` contains:
  - `input_validation_added.yaml`
  - `subprocess_shell_fix.yaml`
  - `pickle_replaced.yaml`
- [ ] Positive and negative test cases per template
- [ ] Validation passes on positive cases

### Dependencies

Depends on: #P5.4

---

## Issue P5.9: Author JavaScript/TypeScript templates

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Hand-author JavaScript and TypeScript vulnerability templates
(2 templates).

### Acceptance criteria

- [ ] `templates/js_ts/` contains:
  - `prototype_pollution_fix.yaml`
  - `regex_dos_fix.yaml`
- [ ] Positive and negative test cases per template
- [ ] Validation passes on positive cases

### Dependencies

Depends on: #P5.4

---

## Issue P5.10: Wire Layer 1 into batch generation

**Labels:** `type:feature`, `area:layer-template`, `priority:high`,
`status:blocked`, `milestone:P5`, `phase:R5`

### Summary

Add the `forkguard-rulegen batch --strategy template` command.

### Acceptance criteria

- [ ] Command works against a configurable benchmark suite
- [ ] Both Layer 1 and Layer 2 can produce rules for the same advisory;
  both are kept
- [ ] Statistics report Layer 1 specifically
- [ ] On v1 benchmark: ≥40% of fixes match at least one template; of
  matched, ≥85% pass validation

### Dependencies

Depends on: #P5.5, #P5.6, #P5.7, #P5.8, #P5.9

### Verification

```bash
uv run forkguard-rulegen batch --strategy template --suite v1
uv run forkguard-rulegen stats --layer TEMPLATE
```

This completes Milestone P5.

---

# Milestone P6: Orchestration & Manual Review

---

## Issue P6.1: Implement work queue

**Labels:** `type:feature`, `area:orchestrator`, `priority:high`,
`status:blocked`, `milestone:P6`, `phase:R6`

### Summary

SQLite-backed work queue for advisory processing.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/orchestrator.py` exposes a `Queue` class
  with:
  - `enqueue(advisory_id, upstream)`
  - `dequeue() -> WorkItem | None`
  - `complete(work_item_id)`
  - `fail(work_item_id, reason)`
  - `requeue(work_item_id)`
- [ ] Resumable: a worker crash should leave the item recoverable
- [ ] Tests cover concurrent dequeue scenarios

### Dependencies

Depends on: #P1.7

---

## Issue P6.2: Implement strategy selector

**Labels:** `type:feature`, `area:orchestrator`, `priority:normal`,
`status:blocked`, `milestone:P6`, `phase:R6`

### Summary

Decide which layers to attempt for a given advisory based on diff
characteristics.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/strategy.py` exposes:
  - `select_strategy(diff: DiffAnalysis) -> StrategyPlan`
  - `StrategyPlan` lists layers to attempt and in what order
- [ ] Heuristics:
  - Multi-file fixes (>3 files): skip Layer 1, go straight to Layer 2
  - Single-function fixes: try both
  - Test-only changes: skip both, route to manual review
- [ ] Tests cover each branch of the strategy logic

### Dependencies

Depends on: #P2.2

---

## Issue P6.3: Implement orchestrator main loop

**Labels:** `type:feature`, `area:orchestrator`, `priority:critical`,
`status:blocked`, `milestone:P6`, `phase:R6`

### Summary

Top-level orchestrator that pulls from the queue and runs the full
pipeline for each item.

### Acceptance criteria

- [ ] `orchestrator.py` exposes:
  - `process_one(item: WorkItem)` — handles one advisory
  - `process_all(suite_name: str)` — drains the queue, optionally
    filtered by benchmark suite
- [ ] Flow per item:
  1. Run diff analysis
  2. If fix resolution confidence low → manual review queue
  3. Apply strategy plan
  4. Validate each candidate rule
  5. Publish validated rules
  6. If no rule passes → manual review queue
- [ ] Errors are caught and recorded against the work item
- [ ] Structured logging at each step

### Dependencies

Depends on: #P6.1, #P6.2, #P4.3, #P5.10

---

## Issue P6.4: Wire `process` subcommand for real

**Labels:** `type:feature`, `area:ipc`, `priority:critical`,
`status:blocked`, `milestone:P6`, `phase:R6`, `cross-repo`

### Summary

Implement the `process` CLI subcommand with full functionality, emitting
the well-formed `ProcessOutput` JSON to stdout.

### Acceptance criteria

- [ ] `process --advisory-id X --upstream Y --upstream-path Z
  --output-dir W --output-format json` runs the orchestrator for one
  advisory
- [ ] Output is single-line valid JSON matching `ProcessOutput` schema
- [ ] Logging goes to stderr (not stdout) to keep stdout clean for JSON
- [ ] Tests verify the IPC contract end-to-end

### Dependencies

Depends on: #P6.3

### Verification

```bash
uv run forkguard-rulegen process \
  --advisory-id CVE-2024-X \
  --upstream github.com/openssl/openssl \
  --upstream-path /tmp/openssl-mirror \
  --output-dir /tmp/registry \
  --output-format json | jq .
```

---

## Issue P6.5: Implement manual review CLI

**Labels:** `type:feature`, `area:orchestrator`, `priority:normal`,
`status:blocked`, `milestone:P6`, `phase:R7`

### Summary

CLI workflow for security engineers to review queue items, author rules,
and submit them through the validation harness.

### Acceptance criteria

- [ ] `forkguard-rulegen review --next` shows the highest-priority queue
  item with:
  - Advisory metadata
  - Fix commit diff
  - Any auto-generated candidates and why they failed
- [ ] `forkguard-rulegen submit --advisory X --upstream Y --rule
  path/to/rule.yaml` runs the rule through the validation harness
- [ ] On pass, the rule is recorded with `layer=HAND_AUTHORED` and
  reviewer attribution (from git config or `--author` flag)
- [ ] On fail, full validation evidence is returned to the reviewer

### Dependencies

Depends on: #P6.3

This completes Milestone P6.

---

# Milestone P7: Registry Publication & Signing

---

## Issue P7.1: Implement registry publisher

**Labels:** `type:feature`, `area:registry`, `priority:critical`,
`status:blocked`, `milestone:P7`, `phase:R8`, `cross-repo`

### Summary

Publish validated rules to the on-disk registry format defined in P1.9.

### Acceptance criteria

- [ ] `src/forkguard_rulegen/registry/publisher.py` exposes:
  - `publish(registry_dir: Path, rule: GeneratedRule, advisory:
    Advisory, validation_report: ValidationReport) -> None`
  - `update_indexes(registry_dir: Path) -> None`
- [ ] File layout matches design doc § 4.1
- [ ] All writes are atomic (write to temp, rename)
- [ ] Tests verify a published registry matches the JSON Schema

### Dependencies

Depends on: #P1.9, #P6.3

---

## Issue P7.2: Implement sigstore signing for manifests

**Labels:** `type:feature`, `area:signing`, `priority:critical`,
`status:blocked`, `milestone:P7`, `phase:R9`, `type:security`

### Summary

Sign registry manifests with sigstore (keyless, OIDC-based).

### Acceptance criteria

- [ ] `src/forkguard_rulegen/registry/signing.py` exposes:
  - `sign_manifest(manifest_path: Path) -> Path` — produces a
    `.sig` file
  - `verify_manifest(manifest_path: Path, sig_path: Path) -> bool`
- [ ] Uses `sigstore-py` for keyless signing
- [ ] Signatures use the public Fulcio + Rekor instances by default,
  configurable for alternative sigstore deployments
- [ ] Tests verify sign-then-verify round-trip

### Dependencies

Depends on: #P7.1

---

## Issue P7.3: Cross-repo integration test with Go CLI

**Labels:** `type:testing`, `area:registry`, `area:ipc`,
`priority:critical`, `status:blocked`, `milestone:P7`, `cross-repo`

### Summary

End-to-end test: Python toolkit writes a registry, Go CLI reads and
validates it successfully.

### Acceptance criteria

- [ ] Test fixture: a Python script generates a registry from a known
  small advisory set
- [ ] Test fixture: the Go CLI (from a coordinated checkout) consumes
  the registry, lists rules, and verifies signatures
- [ ] Test is wired into CI on both repos with a coordinated workflow
- [ ] Failures clearly indicate whether the issue is on the Python or
  Go side

### Dependencies

Depends on: #P7.2, `Ozark-Security-Labs/forkguard#M7.1`

This completes Milestone P7.

---

# Milestone P8: Cross-Branch Generation & Re-Validation

---

## Issue P8.1: Implement per-branch rule generation

**Labels:** `type:feature`, `area:orchestrator`, `priority:high`,
`status:blocked`, `milestone:P8`, `phase:R8`

### Summary

For upstreams with multiple maintained branches (LTS, stable, main),
generate per-branch rules with appropriate metadata.

### Acceptance criteria

- [ ] When an advisory has fix commits on multiple branches, generate
  rules independently per branch
- [ ] Rules are namespaced in the registry as
  `<advisory_id>/<branch>/...`
- [ ] Validation runs against each branch's history
- [ ] Tests verify per-branch rule generation for a synthetic case

### Dependencies

Depends on: #P7.1

---

## Issue P8.2: Implement continuous re-validation

**Labels:** `type:feature`, `area:validation`, `priority:normal`,
`status:blocked`, `milestone:P8`, `phase:R10`

### Summary

Re-validate published rules when their underlying upstream history
changes (rebases, new advisory data, corrected fix commits).

### Acceptance criteria

- [ ] On every upstream re-mirror, detect changes to advisory-relevant
  refs
- [ ] For affected advisories, re-run validation on their rules
- [ ] If a previously-passing rule fails: mark as `FAILED`, un-publish
  from the registry, requeue the advisory for re-generation
- [ ] `forkguard-rulegen revalidate --advisory X` runs revalidation
  manually
- [ ] Tests cover the change-detection logic

### Dependencies

Depends on: #P7.1

This completes Milestone P8.
