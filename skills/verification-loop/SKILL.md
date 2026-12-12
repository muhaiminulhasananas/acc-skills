---
name: verification-loop
description: "Verify a session's work before declaring it done: build, type check, lint, tests with coverage, secret/debug-code scan, and diff review, ending in a PASS/FAIL report with evidence. Use after a feature or refactor, before a PR, or whenever quality gates must pass."
---

# Verification Loop

"It should work" is not a status. This loop turns finished-looking work into verified work by running the project's own gates in a fixed order and reporting exactly what passed, what failed, and what wasn't run.

## Before you start

Discover the project's actual commands — package scripts, Makefile targets, CI config — rather than assuming `npm test`. Note which gates CI enforces; those are the minimum. Record the starting state (branch, dirty files) so the diff review at the end can distinguish your changes from pre-existing ones.

## The phases

Run in order; cheap and fast first, so obvious breakage surfaces before the slow suite:

1. **Build.** The production build, not just dev mode. Catches bundling, import, and environment issues tests miss.
2. **Type check.** `tsc --noEmit`, `mypy`, `cargo check` — whatever the stack uses, at the project's configured strictness.
3. **Lint/format.** The project's linter and formatter check. Auto-fix only formatting the project auto-fixes in CI; don't reformat unrelated files.
4. **Tests with coverage.** Full relevant suite. Report pass/fail counts and coverage for changed code. A coverage drop on changed files needs an explanation, not silence.
5. **Hygiene scan.** Grep the diff for: secrets/API keys, `console.log`/debug prints, leftover `TODO`/`FIXME` you introduced, commented-out code, `.only`/`.skip` accidentally left in tests. A skipped test that was passing before is a failure wearing a costume.
6. **Diff review.** Read the full diff as a reviewer would: every file intended? No generated files, lockfile churn, or unrelated edits snuck in? Does the change match the stated goal, with nothing extra riding along?

## Handling failures

A red phase stops the loop's forward march, not the reporting. Fix and re-run from that phase (earlier phases re-run if the fix could affect them — a code change after the build phase invalidates the build result). If a failure is pre-existing (fails on a clean checkout of the base branch too), prove that claim by checking, then report it as pre-existing with evidence — never assert it from vibes.

Flaky tests: re-run once to check; if it passes, report it as flaky with the test name. Silently re-running until green hides a real problem.

## Report format

```text
VERIFICATION: PASS | FAIL
Build        ✓  (npm run build, 12s)
Types        ✓  (tsc --noEmit)
Lint         ✓  (eslint, 0 warnings)
Tests        ✓  214 passed, 0 failed · coverage 86% on changed files
Hygiene      ✓  no secrets/debug/skips in diff
Diff         ✓  6 files, all in scope
Not run:     E2E suite (needs staging credentials) — CI will cover
```

Every line names the command and the result. "Not run" is a required section when anything was skipped, with the reason. PASS means every enforced gate passed; anything else is FAIL or PASS WITH GAPS, spelled out.

## Continuous mode

For long sessions, run the cheap phases (types, lint, affected tests) after each significant change and the full loop at milestones. Wiring the loop into a pre-commit hook or CI job is the durable version — propose it if the project lacks one, but don't add hooks unasked; they change everyone's workflow.

## Verification gate (for the loop itself)

- Each phase's result comes from a command actually run in this session, output seen.
- The report distinguishes passed / failed / not-run, with commands named.
- Pre-existing failure claims are evidenced, flaky tests named.

## Pitfalls

- Verifying with weaker settings than CI (skipping type-aware lint, running a subset of tests) and reporting PASS.
- Running the loop, fixing something, and not re-running — the fix is unverified by definition.
- Coverage theater: high percentage, but the changed logic's error paths untested. Read what's uncovered.
- Letting the loop become the goal: it's a gate before PR/merge, not a substitute for reviewing whether the change is the right change.

## Deep reference

### Discovering the project's gates

Sources in order: CI workflow files (the enforced truth — job steps, matrix, services), package scripts / Makefile / Taskfile / justfile targets, CONTRIBUTING/README, pre-commit config. Map each phase to a concrete command before running anything:

| Phase | JS/TS | Python | Go | Rust |
|---|---|---|---|---|
| Build | `npm run build` | `python -m build` / compileall | `go build ./...` | `cargo build` |
| Types | `tsc --noEmit` | `mypy` / `pyright` | (compiler) `go vet` | (compiler) `cargo check` |
| Lint | `eslint .` + `prettier --check` | `ruff check` + `ruff format --check` | `golangci-lint run` | `cargo clippy -- -D warnings` |
| Tests | `npm test` (vitest/jest) | `pytest` | `go test ./...` | `cargo test` |
| Coverage | `--coverage` | `--cov` | `-coverprofile` | `cargo llvm-cov` |

If CI runs more than local scripts (matrix OS, integration services, E2E), the report names the delta as not-run-locally. If the project has no gates at all, say so and run what's sensible (build + any tests) — absence of gates is itself a finding worth one line.

### Phase details and failure reading

**Build:** production mode; watch for warnings promoted to errors in CI (`CI=true` behavior in many tools). **Types:** full project, not just changed files, unless incremental config guarantees equivalence. **Lint:** auto-fix only what CI auto-fixes; formatting churn in unrelated files gets reverted. **Tests:** counts (passed/failed/skipped), duration, coverage on changed files; skipped tests listed by name — a newly skipped test is a finding. **Hygiene scan:** grep diff for secret patterns (key prefixes, `BEGIN PRIVATE KEY`, password assignments), debug output (`console.log`, `print(`, `dbg!`), `.only`/`.skip`/`xit`/`@pytest.mark.skip` additions, `TODO`/`FIXME` introduced, commented-out code blocks, large binary files, lockfile changes without manifest changes (and vice versa). **Diff review:** `git diff --stat` then full diff; every file justified by the task; generated files regenerated not hand-edited; no unrelated formatting sweeps.

### Target acceptance

Define pass criteria before running: all CI-enforced gates green; coverage on changed code at/above project threshold (default 80% lines if none set, with uncovered-risk reading); zero hygiene findings; diff in scope. Criteria stated up front prevent moving goalposts after a red phase. Where a criterion can't be met (pre-existing failure, missing credentials for E2E), the report downgrades PASS to PASS WITH GAPS naming the gap — never silently.

### Continuous mode and hooks

During long sessions: cheap phases (types, lint, affected tests) after each significant change; full loop before commit/PR. Hook integration: pre-commit (fast phases only, <30s), pre-push (tests), CI (everything). Propose hooks where absent; adding them changes team workflow, so it needs user agreement. Agent-harness hooks (post-edit verification triggers) follow the same rule: fast, scoped, non-blocking for unrelated work.

### Flaky and pre-existing failure protocol

Flaky: re-run the single test once; pass → report as flaky with name + both outcomes; fail again → treat as real. Never loop until green. Pre-existing: verify on clean base (`git stash` / worktree at base commit) with the same command; report with that evidence and file/note it separately from the change under verification. Environment failures (missing service, network) are reported as not-run with reason, not as failures of the change — and not as passes either.

### Report examples

FAIL example:

```text
VERIFICATION: FAIL
Build ✓ · Types ✓ · Lint ✗ (3 errors in src/api.ts: unused vars from refactor)
Tests — not run (lint gate failed first; fix and re-run from lint phase)
Hygiene ✓ · Diff ✓ 4 files in scope
Next: fix lint, re-run lint → tests → report again
```

PASS WITH GAPS example: all local gates green; E2E not run (needs staging credentials); coverage 78% on changed files vs 80% target, uncovered branch is provider-timeout path, gap filed. Verdict spelled out, decision left to user/CI.

### Anti-patterns

Weaker local settings than CI reported as PASS · fixing after verification without re-running · coverage percentage without reading uncovered lines · hiding skipped/flaky tests · verifying a different commit than the one being shipped · loop as substitute for reviewing whether the change is correct in intent.
