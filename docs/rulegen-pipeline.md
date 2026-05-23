# ForkGuard Rule Generation Pipeline — Python Toolkit

**Implementation plan for the rule generation subsystem.**

This document specifies the design and build of `forkguard-rulegen`, a
Python toolkit that turns vulnerability fix commits into validated Semgrep
rules for applicability analysis (Level 2 in the main implementation plan).

This is a **separate component** from the main ForkGuard CLI. The CLI is
written in Go; this toolkit is written in Python. They communicate through
two stable interfaces:

1. **The rule registry format** — a versioned, signed on-disk format that
   the rulegen toolkit produces and the Go CLI consumes.
2. **A CLI invocation contract** — when local rule generation is requested
   by an end user, the Go CLI invokes `forkguard-rulegen` as a subprocess
   with well-defined arguments and JSON output on stdout.

Most users of ForkGuard will never run `forkguard-rulegen` directly. They
fetch pre-computed rules from a registry (hosted by ForkGuard's service or
self-hosted by their organization). The toolkit is invoked locally only
when:

- The user has a private upstream the hosted service cannot mirror
- The user is operating in an air-gapped environment
- The user wants to verify the hosted registry's outputs locally
- The user is contributing rules upstream to the project

This plan is designed to be executed by an autonomous coding agent in a
loop, following the same conventions as the main implementation plan.

This is a substantial subsystem and should be undertaken **after** the core
Go PoC (phases 1–10 of `forkguard-implementation-plan-go.md`) is complete
and **after** the benchmark harness (phases B1–B2 of the validation
benchmark plan) is operational. Rule validation depends on having labeled
examples.

---

## 1. Why Python for this component

The choice to write the rulegen pipeline in Python while the main CLI is
Go is deliberate and based on library ecosystem fit, not language
preference:

**Tree-sitter integration.** The Python tree-sitter bindings are more
mature than Go's, with reliable parser support across all seven of our
target languages. Parser availability and ergonomics matter here.

**Templating.** Jinja2 is the gold standard for the kind of conditional,
variable-extraction-heavy templating the rule generator does. Go's
`text/template` is workable but significantly more painful.

**AST manipulation and diff analysis.** Python's `unidiff`, combined with
tree-sitter, gives a much smoother development experience for the diff
analysis work that's central to the pipeline.

**Semgrep is Python.** The validation harness shells out to Semgrep
extensively. Native Python integration with Semgrep is straightforward;
Go would invoke the same CLI but with more glue code.

**Contributor accessibility.** The community that writes Semgrep rules and
analyzes security patches skews heavily Python. Lowering the barrier for
rule library contributions matters.

The trade-off is that users who want local rule generation must have
Python installed. This is a much smaller user population than the main
CLI's users (who get a single Go binary). For that smaller population,
Python is not a meaningful barrier.

---

## 2. Mission and scope

### 2.1 Mission

For every (advisory, upstream) pair tracked by ForkGuard, produce one or
more Semgrep rules that, when run against a fork's source tree,
deterministically indicate whether the vulnerable code shape is present.

### 2.2 Success criteria

The pipeline is successful when:

1. **Coverage**: ≥80% of advisories with a known fix commit on the eight
   benchmark upstreams have at least one auto-generated rule that passes
   validation.
2. **Precision**: When a generated rule fires, it matches actually-
   vulnerable code ≥95% of the time on the benchmark dataset (FP <5%).
3. **Recall**: When a fork contains the vulnerable code shape, at least
   one generated rule fires ≥90% of the time on the benchmark dataset.
4. **Validation rigor**: Every published rule has demonstrably correct
   behavior on its source upstream (passes all five validation criteria
   in Section 5).
5. **Honest deference**: For fixes the pipeline cannot reliably handle,
   it produces no rule and the system correctly reports
   `REQUIRES_REVIEW` rather than a wrong verdict.
6. **Stable interface to the Go CLI**: The registry format is versioned,
   schema-validated, and consumed without issue by the Go side.

### 2.3 Out of scope

- Interprocedural dataflow analysis (Semgrep Pro Engine territory). The
  pipeline produces local structural rules only.
- Fix understanding from natural language (the commit message and
  description) beyond simple regex extraction of CVE/SHA references.
- LLM-based rule generation. Deliberately deferred until the
  deterministic pipeline is mature.
- Languages outside the priority list (Section 7).

---

## 3. Project structure (separate repo)

This toolkit lives in its own repository:
`github.com/Ozark-Security-Labs/forkguard-rulegen`. It's published to PyPI as
`forkguard-rulegen` and installable via `pip install forkguard-rulegen`
or, for users who want isolation, `uv tool install forkguard-rulegen`.

```
forkguard-rulegen/
├── README.md
├── PROGRESS.md
├── LICENSE                       # Apache 2.0
├── NOTICE
├── pyproject.toml
├── uv.lock
├── .env.example
├── .gitignore
├── Makefile
├── src/forkguard_rulegen/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py                    # Typer CLI
│   ├── config.py
│   ├── logging.py
│   ├── models.py                 # pydantic models for advisories, rules, etc.
│   ├── orchestrator.py           # Top-level worker that processes the queue
│   ├── diff_analyzer.py          # Parse a fix commit's diff into structured form
│   ├── fix_resolver.py           # Determine whether the "fix" SHA is really the fix
│   ├── language_detector.py      # Identify languages in a fix
│   ├── strategy.py               # Pick which layer to try first
│   ├── ipc/                      # Interface to the Go CLI
│   │   ├── __init__.py
│   │   ├── invocation.py         # Parse CLI args, emit JSON results
│   │   └── schemas.py            # Schemas shared with Go side
│   ├── layers/
│   │   ├── __init__.py
│   │   ├── template/
│   │   │   ├── __init__.py
│   │   │   ├── library.py        # Load and apply templates
│   │   │   ├── matcher.py        # Match a diff against template predicates
│   │   │   ├── renderer.py       # Render a template into a Semgrep rule
│   │   │   └── templates/        # YAML files defining each template
│   │   │       ├── null_check_added.yaml
│   │   │       ├── bounds_check_added.yaml
│   │   │       └── ... (15-20 total in v1)
│   │   ├── function_body/
│   │   │   ├── __init__.py
│   │   │   ├── extractor.py      # Pull function bodies from before/after
│   │   │   └── generator.py      # Produce byte-match rules
│   │   └── manual/
│   │       ├── __init__.py
│   │       └── queue.py          # Enqueue for human review
│   ├── validation/
│   │   ├── __init__.py
│   │   ├── harness.py            # Run all five validation criteria
│   │   ├── criteria.py           # Individual criterion implementations
│   │   └── semgrep_runner.py     # Invoke Semgrep, parse results
│   └── registry/
│       ├── __init__.py
│       ├── format.py             # Registry on-disk format definition
│       ├── publisher.py          # Publish validated rules
│       └── signing.py            # Sign manifests with sigstore
├── tests/
│   ├── conftest.py
│   ├── fixtures/
│   │   ├── advisories/
│   │   └── repos/
│   ├── test_diff_analyzer.py
│   ├── test_fix_resolver.py
│   ├── test_validation.py
│   ├── test_template_layer.py
│   ├── test_function_body_layer.py
│   ├── test_orchestrator.py
│   ├── test_registry.py
│   └── test_ipc.py
└── scripts/
    └── seed_templates.py
```

---

## 4. The interface to the Go CLI

This is the most important architectural detail. Two interfaces matter:

### 4.1 Registry format (read by Go, written by Python)

The rule registry is an on-disk directory structure with this layout:

```
registry/
├── manifest.json                 # Top-level signed manifest
├── manifest.json.sig             # Sigstore signature
└── <upstream_name>/
    ├── index.json                # Per-upstream index of advisories
    ├── index.json.sig
    └── <advisory_id>/
        ├── advisory.json         # Advisory metadata
        ├── rules/
        │   ├── c-template-null_check.yaml
        │   ├── c-function_body.yaml
        │   ├── cpp-template-bounds_check.yaml
        │   └── ...
        └── validation/
            ├── c-template-null_check.report.json
            └── ...
```

The format is specified in `forkguard_rulegen/registry/format.py` and
versioned with semver. The schema is also documented in the main Go repo
at `api/registry-schema.json` so the Go side can validate inputs.

Both Python (writer) and Go (reader) validate against the same JSON Schema
file. The schema is the source of truth.

### 4.2 CLI invocation contract

When the Go CLI needs local rule generation, it invokes the Python toolkit
with this contract:

```bash
forkguard-rulegen process \
    --advisory-id CVE-2024-12345 \
    --upstream github.com/openssl/openssl \
    --upstream-path /path/to/local/upstream/mirror \
    --output-dir /path/to/output/registry \
    --output-format json
```

The Python toolkit:
- Reads the advisory data (either from a local file passed via stdin or
  fetched from a service endpoint).
- Performs rule generation and validation.
- Writes results to `--output-dir` in the registry format.
- Emits a JSON summary on stdout for the Go side to parse.

Output JSON schema (single line, for easy parsing):

```json
{
  "status": "completed",
  "advisory_id": "CVE-2024-12345",
  "upstream": "github.com/openssl/openssl",
  "rules_generated": [
    {"path": "...", "layer": "TEMPLATE", "language": "c", "validation": "PASSED"},
    {"path": "...", "layer": "FUNCTION_BODY", "language": "c", "validation": "PASSED"}
  ],
  "manual_review_needed": false,
  "errors": []
}
```

The Go side parses this JSON and updates its own database with rule
references. The Python toolkit is stateless from the Go side's perspective —
all persistence is via the on-disk registry.

### 4.3 Why no library binding

We do not use Python-Go FFI (no gopy, no cgo embedding of Python). The
subprocess + JSON contract is simpler, more portable, easier to version,
and matches how other polyglot tools (Trivy + Java scanners, Snyk's CLI +
language analyzers) work in practice.

---

## 5. Data model

The Python toolkit maintains its own SQLite database for processing state
(separate from the Go CLI's database). This is purely an implementation
detail; the Go side never reads this database.

**`generated_rules`**
- `id` INTEGER PK
- `advisory_id` TEXT
- `upstream_name` TEXT
- `fix_commit_sha` TEXT
- `layer` TEXT — `TEMPLATE` / `FUNCTION_BODY` / `HAND_AUTHORED`
- `template_id` TEXT NULL — which template was used (Layer 1 only)
- `rule_yaml` TEXT
- `target_language` TEXT
- `validation_status` TEXT — `PENDING` / `PASSED` / `FAILED` / `MANUAL_REVIEW`
- `validation_evidence_json` TEXT
- `created_at` DATETIME
- `published_at` DATETIME NULL

**`rule_validation_runs`**
- `id` INTEGER PK
- `rule_id` INTEGER FK
- `criterion` TEXT
- `result` TEXT — `PASS` / `FAIL`
- `evidence_json` TEXT
- `run_at` DATETIME

**`template_library`**
- `id` INTEGER PK
- `template_name` TEXT UNIQUE
- `version` TEXT
- `target_languages` TEXT — JSON array
- `detection_predicate` TEXT
- `rule_template_yaml` TEXT
- `description` TEXT
- `created_at` DATETIME

**`manual_review_queue`**
- `id` INTEGER PK
- `advisory_id` TEXT
- `upstream_name` TEXT
- `reason` TEXT
- `priority` INTEGER
- `assigned_to` TEXT NULL
- `status` TEXT — `OPEN` / `IN_PROGRESS` / `COMPLETED` / `SKIPPED`
- `notes` TEXT

---

## 6. Validation criteria (the critical contract)

Every rule generated by any layer must pass all five criteria before being
published. Validation runs against the upstream's git history at specific
commits.

### Criterion 1: Vulnerable-version positive match

The rule MUST match the upstream's source tree at commit `F^` (parent of
the fix commit).

```python
result = semgrep_run(rule, upstream_repo_at=fix_commit.parent_sha)
assert result.has_matches, "Rule did not fire on known-vulnerable version"
```

### Criterion 2: Patched-version negative match

The rule MUST NOT match the upstream's source tree at the fix commit.

```python
result = semgrep_run(rule, upstream_repo_at=fix_commit.sha)
assert not result.has_matches, "Rule fired on patched version"
```

### Criterion 3: Pre-introduction negative match (when applicable)

If the advisory specifies an introduced-commit, the rule MUST NOT match
the upstream's source tree at the commit immediately before introduction.

```python
if advisory.introduced_commit_sha is not None:
    pre_intro = repo.commit(advisory.introduced_commit_sha).parent.sha
    result = semgrep_run(rule, upstream_repo_at=pre_intro)
    assert not result.has_matches, "Rule fired on pre-introduction code"
```

### Criterion 4: Historical noise check

The rule MUST NOT match unrelated historical revisions. Spot-check against
10 random commits in the upstream's history outside the
introduced-to-fixed range.

### Criterion 5: Match locality

The rule's matches at `F^` MUST be located in files modified by the fix
commit.

Any criterion failure rejects the rule. Failure evidence is logged. The
pipeline retries with the next layer; if all layers fail, the advisory is
queued for manual review.

---

## 7. Target languages (v1 priority order)

In strict order:

1. **C** — most fork-heavy ecosystem, highest advisory volume, best
   Semgrep support
2. **C++** — major fork ecosystem (Chromium, V8, LLVM), shares template
   work with C
3. **Java** — JVM forks (OpenJDK vendors)
4. **Go** — Kubernetes ecosystem
5. **Python** — CPython forks, internal library forks
6. **JavaScript/TypeScript** — npm ecosystem advisory volume
7. **Rust** — smaller ecosystem but growing

Templates are versioned per-language. The v1 toolkit ships with reference
templates for all seven languages, biased toward C/C++ where the fork-
vulnerability problem is most acute.

---

## 8. Phases

### Phase R1 — Project scaffolding and IPC contract

**Goal:** A working Python toolkit skeleton that the Go CLI can invoke and
get well-formed JSON output from.

**Tasks:**

1. `uv init forkguard-rulegen --package`
2. Add dependencies:
   - Runtime: `typer`, `pydantic`, `pydantic-settings`, `sqlalchemy`,
     `alembic`, `tree-sitter`, `tree-sitter-languages`, `unidiff`,
     `jinja2`, `pygit2`, `pyyaml`, `httpx`, `structlog`, `rich`,
     `restrictedpython` (for safe predicate eval), `sigstore` (for
     signing).
   - Dev: `pytest`, `pytest-cov`, `ruff`, `mypy`.
3. Create the directory layout from Section 3.
4. Implement `cli.py` with stub subcommands: `process`, `validate`,
   `author`, `library`, `registry`. Each prints "not implemented" for now.
5. Implement `ipc/invocation.py`:
   - Define the input contract (CLI args + optional stdin JSON for
     advisory data).
   - Define the output JSON schema in `ipc/schemas.py` as pydantic models.
   - Wire `process` to accept these inputs and emit valid JSON output (even
     if the JSON just says "not implemented" right now).
6. Coordinate with the Go side: define the registry format JSON Schema in
   a shared location (`Ozark-Security-Labs/forkguard:api/registry-schema.json` in
   the Go repo, with a copy in the Python repo for validation).
7. Configure `pyproject.toml`:
   - `[tool.ruff]` with line length 100, strict select.
   - `[tool.mypy]` with strict mode for `forkguard_rulegen/{layers,
     validation,registry}`.
8. `Makefile` with targets: `install`, `lint`, `typecheck`, `test`,
   `clean`.
9. Create `PROGRESS.md`.

**Verification gate:**

```bash
uv run forkguard-rulegen --help                    # lists subcommands
uv run forkguard-rulegen process \
  --advisory-id TEST-001 \
  --upstream test/repo \
  --upstream-path /tmp/nonexistent \
  --output-dir /tmp/test-output \
  --output-format json | jq .status
# Must output valid JSON, even if status is "not implemented"

uv run ruff check .                                 # passes
uv run mypy src/forkguard_rulegen                   # passes
uv run pytest                                       # passes (no tests yet ok)
```

### Phase R2 — Diff analysis infrastructure

**Goal:** Turn a git fix commit into a structured representation.

**Tasks:**

1. Implement `diff_analyzer.py`:
   - `analyze_fix_commit(repo: pygit2.Repository, fix_sha: str) ->
     DiffAnalysis`
   - Walk the diff between `fix_sha^` and `fix_sha`.
   - For each modified file:
     - Detect language from extension.
     - Use tree-sitter to extract pre and post versions of each modified
       function.
     - Identify added lines, removed lines, AST-level changes.
   - Filter out non-source files using a heuristic + per-upstream
     configurable list.
2. Implement `fix_resolver.py`:
   - `resolve_fix(repo, advisory) -> ResolvedFix`
   - Detect merge commits and walk `^2` parent line.
   - Detect "fix preparation" commits and walk forward.
   - Confidence-score the result.
3. Implement `language_detector.py`:
   - Map file extensions to canonical language names.
   - Disambiguate `.h` between C and C++ by sibling files.
4. Tests:
   - 20 real fix commit fixtures across the eight benchmark upstreams,
     hand-labeled.
   - Verify `resolve_fix` produces correct results on at least 18/20.
   - Verify `analyze_fix_commit` extracts the right function bodies.

**Verification gate:**

```bash
uv run forkguard-rulegen analyze --commit <fix-sha> --upstream-path /path/to/openssl
# Outputs JSON with: language(s), modified files, modified functions,
# pre/post versions, structural changes summary.

pytest tests/test_diff_analyzer.py tests/test_fix_resolver.py
```

### Phase R3 — Validation harness

**Goal:** The five-criteria validation pipeline.

**Tasks:**

1. Implement `validation/semgrep_runner.py`:
   - `run_semgrep(rule_yaml: str, target_path: Path) -> SemgrepResult`
   - Subprocess to `semgrep --json --config <rule-file> <target>`.
   - 30-second timeout. Cache by `(rule_hash, target_commit_sha)` in a
     simple file-based cache.
2. Implement each criterion in `validation/criteria.py`.
3. Implement `validation/harness.py`:
   - `validate_rule(rule, advisory, upstream_repo) -> ValidationReport`
   - Stops at first failure.
4. Use git worktrees for source extraction at different commits — faster
   than checkout, supports parallel validation.
5. Tests:
   - Hand-author a known-good rule, verify it passes all five criteria.
   - Hand-author known-bad rules for each failure mode, verify each fails.

**Verification gate:**

```bash
pytest tests/test_validation.py -v
uv run forkguard-rulegen validate \
  --rule path/to/rule.yaml \
  --advisory CVE-2024-X \
  --upstream-path /path/to/openssl
# Clear report: each criterion PASS or FAIL with evidence.
```

### Phase R4 — Layer 2: function-body generator

**Goal:** Implement function-body byte-match first because it's simpler
and gives baseline coverage.

**Tasks:**

1. Implement `layers/function_body/extractor.py`:
   - Extract normalized function bodies (whitespace canonicalized,
     optionally strip comments).
2. Implement `layers/function_body/generator.py`:
   - Generate a Semgrep rule with the function signature pattern + pre-fix
     body, with `pattern-not` clause matching the post-fix body.
3. Wire into orchestrator: Layer 2 always runs, candidate goes through
   validation, publishes with `layer=FUNCTION_BODY` if it passes.

**Verification gate:**

```bash
uv run forkguard-rulegen batch \
  --strategy function_body \
  --upstream openssl \
  --limit 20
# At least 15/20 (75%) produce validation-passing rules.

uv run forkguard-rulegen stats --layer FUNCTION_BODY
```

### Phase R5 — Layer 1: template library

**Goal:** 15-20 vulnerability-pattern templates.

**Tasks:**

1. Define the template format (YAML, as described in Section 8 of the
   original plan). Templates live in `layers/template/templates/`.
2. Implement `layers/template/library.py` — load templates, compile
   predicates safely using `RestrictedPython` or a custom AST-based
   evaluator. **Never use `eval()` on template predicates.**
3. Implement `layers/template/matcher.py` — evaluate predicates against
   diffs.
4. Implement `layers/template/renderer.py` — render Jinja2 templates with
   extracted vars.
5. **Author the initial template library.** Budget 1-2 weeks of focused
   effort. v1 templates:

   **C/C++:**
   - `null_check_added`
   - `bounds_check_added`
   - `length_check_added`
   - `integer_overflow_check_added`
   - `format_string_fix`
   - `use_after_free_fix`
   - `double_free_fix`

   **Java:**
   - `null_check_added`
   - `path_traversal_fix`
   - `deserialization_filter_added`
   - `xxe_disabled`

   **Go:**
   - `error_check_added`
   - `context_cancellation_added`
   - `slice_bounds_check_added`

   **Python:**
   - `input_validation_added`
   - `subprocess_shell_fix`
   - `pickle_replaced`

   **JS/TS:**
   - `prototype_pollution_fix`
   - `regex_dos_fix`

6. For each template, 2-3 positive test cases + 2-3 negative cases.
7. Wire into orchestrator. Both Layer 1 and Layer 2 can produce rules for
   the same advisory; both get published.

**Verification gate:**

```bash
uv run forkguard-rulegen batch --strategy template --suite v1
# ≥40% of v1 benchmark fixes match at least one template.
# Of matched, ≥85% produce validation-passing rules.
```

### Phase R6 — Orchestration

**Goal:** Top-level orchestrator processes the queue.

**Tasks:**

1. Implement `orchestrator.py`:
   - Worker reads from queue (SQLite-backed for now).
   - For each `(advisory, upstream)`:
     1. Run diff analysis.
     2. If fix resolution confidence is low → manual review queue.
     3. Run Layer 1 (template matching).
     4. Run Layer 2 (function-body generation) regardless.
     5. Validate all candidates.
     6. Publish validated rules; reject failed ones.
     7. If neither produces a valid rule → manual review.
2. Implement `strategy.py` for layer selection.
3. Queue infrastructure: SQLite for the toolkit's standalone use; future
   hosted-service migration to a real message broker is out of scope.
4. **Wire into the IPC interface**: the `process` CLI subcommand from
   Phase R1 now actually does work and emits real results in the
   well-formed JSON.

**Verification gate:**

```bash
uv run forkguard-rulegen process-all --suite v1
# Every advisory has an entry in generated_rules or manual_review_queue.
# ≥70% have at least one validation-passing rule.

# IPC contract test:
uv run forkguard-rulegen process \
  --advisory-id CVE-2024-XXXX \
  --upstream openssl \
  --upstream-path /path/to/mirror \
  --output-dir /tmp/registry \
  --output-format json | jq .
# Returns well-formed JSON matching the schema in ipc/schemas.py.
```

### Phase R7 — Manual review interface

**Goal:** Security engineers review queue items and submit hand-authored
rules.

**Tasks:**

1. `forkguard-rulegen review --next` returns the highest-priority queue
   item with full context.
2. Reviewer authors a rule.
3. `forkguard-rulegen submit --advisory CVE-X --upstream U --rule
   path/to/rule.yaml` runs validation. Pass → published. Fail →
   evidence returned.
4. Attribution captured in the rule's metadata.

**Verification gate:**

```bash
uv run forkguard-rulegen review --next
uv run forkguard-rulegen submit --advisory CVE-XXXX --upstream openssl --rule my_rule.yaml
uv run forkguard-rulegen stats --layer HAND_AUTHORED
```

### Phase R8 — Cross-branch rule generation

**Goal:** Per-branch rules for upstreams with multiple maintained branches.

**Tasks:**

1. For each advisory, identify fix commits across the upstream's branches.
2. Run generation independently for each branch's fix.
3. Publish to the registry with branch metadata: rules are namespaced as
   `<advisory_id>/<branch>/...` allowing the Go CLI to pick the
   appropriate branch's rules.

**Verification gate:**

```bash
uv run forkguard-rulegen process \
  --upstream linux \
  --advisory CVE-2024-XXXX
# Produces rules for each affected LTS branch where a backport exists.
```

### Phase R9 — Registry publication and signing

**Goal:** Validated rules go to the on-disk registry in the format the Go
CLI expects.

**Tasks:**

1. Implement `registry/format.py` defining the on-disk format precisely
   per Section 4.1.
2. Implement `registry/publisher.py`:
   - Take validated rules, write them in the registry layout.
   - Update per-upstream index.
   - Update top-level manifest.
3. Implement `registry/signing.py`:
   - Sign manifest with sigstore (keyless, via OIDC).
   - Same sigstore-py library used elsewhere in the ecosystem.
4. **Coordinate with Go side**: Go reads the registry, validates the
   signature, parses the index, fetches rules. Tests should include an
   end-to-end test where the Python toolkit writes a registry and the Go
   CLI reads it successfully.

**Verification gate:**

```bash
uv run forkguard-rulegen publish --validated-only --output-dir /tmp/registry
uv run forkguard-rulegen registry-stats --path /tmp/registry

# Cross-language integration test (run from Go repo):
forkguard registry verify --path /tmp/registry
# Go CLI must successfully parse, validate signatures, and list rules.
```

### Phase R10 — Continuous re-validation

**Goal:** When upstream history changes, affected rules re-validate.

**Tasks:**

1. Implement change detection: on every upstream re-mirror, identify
   affected advisories.
2. Re-run validation on affected rules. Un-publish failures, re-queue
   underlying advisory.
3. Emit notifications via the JSON output stream.

**Verification gate:**

```bash
uv run forkguard-rulegen revalidate --advisory CVE-2024-XXXX
```

### Phase R11 — Benchmark integration

**Goal:** Pipeline outputs measured against the validation benchmark.

**Tasks:**

1. Add rule-pipeline metrics to the benchmark harness in the main repo
   (this requires Go-side work). The benchmark harness invokes
   `forkguard-rulegen` and the Go CLI's scan against the registry, then
   measures.
2. CI runs the benchmark on every PR. Regression-gate the outputs.
3. Identify template gaps; prioritize new template authoring.

**Verification gate (and pipeline-complete criterion):**

```bash
# Run from the Go repo:
forkguard benchmark run --suite v1 --include-rulegen
# Reports:
# - Coverage ≥80%
# - Precision ≥95%
# - Recall ≥90%
# - Validation-pass rate ≥85% on generated candidates
```

---

## 9. Honest discussion of limitations

Unchanged from original; included for completeness in this revised plan.

**Semantic equivalence understanding.** The pipeline does not understand
*why* a fix is a fix. Structural patterns + byte-match comparison. True
semantic understanding requires interprocedural dataflow or LLM
reasoning — both deferred.

**Complex multi-file refactor fixes.** Go to manual review.

**Test-only signals.** Fixes where the primary change is a new test may
escape the fix resolver. Heuristics handle common cases; adversarial cases
need humans.

**Cross-language vulnerabilities.** Per-language rules, not unified
cross-language analysis.

**Probabilistic confidence.** v1 rules are binary match/no-match. Future
versions could produce confidence scores based on context.

---

## 10. Operational considerations

**Template authoring is ongoing work.** 1-3 new templates per quarter,
driven by benchmark gaps and customer-impacting misses.

**Rule registry size grows.** At top-200 upstream coverage with hundreds
of advisories each, the registry contains tens of thousands of rules.
Plan for storage and signed-manifest size.

**Validation cost is the dominant compute expense.** Cache aggressively:
`(rule_hash, target_sha)` keys, parallelize across workers, skip
historical-noise checks for low-priority rules.

**The hand-authored layer is the curation moat.** Layer 3 rules by
ForkGuard's security team are the commercial differentiator. Track
customer value and prioritize accordingly.

**The Python/Go split is permanent.** Don't be tempted to migrate the
toolkit to Go later just for uniformity — the Python ecosystem advantages
for this specific work (tree-sitter, Jinja2, Semgrep integration) don't
diminish over time. The IPC contract is the right abstraction.
