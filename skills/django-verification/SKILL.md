---
name: django-verification
description: Run a phased pre-PR/pre-deploy verification loop for Django — environment, lint/type checks, migration safety, tests with coverage, dependency and code security scans, settings/logging review, and diff review — ending in a pass/fail report. Use before opening a Django PR or deploying.
---

# Django Verification Loop

One ordered pass that answers "is this change safe to merge/deploy?" with evidence per phase. Run phases cheap-to-expensive, stop early on hard failures, and report — don't silently fix unrelated things mid-verification.

## Phases

1. **Environment.** Python/Django versions match the project's pins; virtualenv active; required env vars present (names only in the report, never values); `manage.py check` clean.
2. **Code quality.** Formatter + linter (ruff/black or project equivalents) and type checker (mypy) on changed files at minimum, whole project in CI. New warnings count as failures unless waived in writing.
3. **Migrations.** No missing migrations (`makemigrations --check --dry-run`), no conflicts, migration applies and reverses (or is documented forward-only) on a scratch database, data migrations batched/idempotent, lock-heavy DDL flagged for large tables.
4. **Tests + coverage.** Full suite (or affected apps locally, full in CI), coverage on changed code reviewed; flaky tests named, not re-run until green and forgotten.
5. **Security.** `check --deploy` for production settings, dependency audit (`pip-audit`), static scan (bandit) triaged, secret scan on the diff, new endpoints checked for auth/permission/throttling.
6. **Runtime sanity.** Static files collect, cache connectivity, management commands the release depends on, API schema generates and validates if DRF.
7. **Performance spot-check.** Query counts on changed list/detail endpoints; obvious N+1 or missing index on new filters flagged with evidence.
8. **Config & logging.** Settings diff reviewed (DEBUG, hosts, cookie flags), logging configured for new code paths, no secrets/PII in log statements.
9. **Diff review.** Read the whole diff as a reviewer: stray debug code, TODOs without owners, unrelated changes, generated files that shouldn't be committed.

## Report format

```markdown
## Django verification — <branch/commit>
| Phase | Result | Evidence |
|---|---|---|
| Environment | PASS | Python 3.12, Django 5.x, check clean |
| Lint/types | PASS | ruff+black+mypy, 0 issues |
| Migrations | PASS | 2 migrations, apply+reverse ok |
| Tests | FAIL | 412 passed, 1 failed: test_order_cancel (link/log) |
| Security | PASS | pip-audit clean, check --deploy clean |
| Perf | WARN | /orders list: 38 queries (was 6) |
**Verdict:** NOT READY — fix test_order_cancel, investigate query count.
```

Every FAIL/WARN names the file/test and the next action. "Mostly passing" is not a verdict.

## Automation

Encode the loop in CI so it runs identically for everyone; the local run is for fast feedback, CI is the gate. Cache dependencies, parallelise tests, and keep total runtime short enough that nobody routes around it. Pre-commit hooks for format/lint only — full verification belongs in CI/PR.

## Pitfalls

Verifying a different commit than the one merging · re-running flaky tests into silence · coverage % celebrated while changed lines are untested · security scan output nobody triages · fixing unrelated issues inside the verification pass and invalidating earlier phases.

## References
- `references/phases-in-detail.md` — all twelve phases with commands, targets, output template, CI shape, quick reference.
- `references/worked-examples.md` — full worked run, judgement table, fast vs full loop, gate.
