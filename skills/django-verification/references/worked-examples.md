# Worked Examples and Judgement Calls (Django Verification)

Phase detail: `references/phases-in-detail.md`.

## Worked run: feature PR touching models + API

Environment ✓ (pinned Python, venv, env names present). Quality: mypy ✓,
ruff ✗ 3 issues auto-fixed (diff reviewed — import order only), black ✓,
system check ✓. Migrations: `makemigrations --check` ✗ — model change
without migration; generated, then reviewed for safety (new nullable column,
no lock concern) ✓; `--plan` shows one migration. Tests: 412 passed,
coverage 87% overall (users 92, products 89, orders 85, payments 91);
changed service at 94%. Security: pip-audit ✗ 2 vulnerabilities in a
transitive dependency — blocking until upgraded or risk-accepted with
expiry; bandit ✓; deploy check ✓; gitleaks ✓. Runtime: collectstatic ✓,
DB check ✓, cache round-trip ✓. Performance: changed list endpoint
query-count assertion added after toolbar showed N+1; fixed with
`select_related`, count now constant. Static ✓. Config/logging ✓ (test log
lines seen, password field filtered). API schema regenerated; diff shows
only the intended new field. Diff review: one stray debug print removed.
Recommendation: **warning — fix pip-audit findings before deploying**;
everything else green. That sentence, with blockers named, is the product
of the whole loop.

## Judgement calls

| Situation | Call |
|---|---|
| Coverage 79% overall, changed code 98% | Ship-able with note; gate is on changed code + trend, not vanity average |
| pip-audit finding, no fix available, not reachable | Risk-accept in writing with expiry and owner; re-check next run |
| Migration `--check` clean but drops a column | Treat as destructive: expand/contract across deploys, backup/rollback plan |
| Flaky test fails once in CI | Reproduce or quarantine with owner; never merge on retry-green alone |
| bandit flags `subprocess` in a management command | Review the call site; annotate with justification if safe, fix if not |
| `check --deploy` warnings in local settings | Verify against production settings module, not dev defaults |

## Fast loop vs full loop

Inner loop (while developing): targeted tests + ruff + mypy on changed
files. Pre-PR: phases 1–6 + diff review. Pre-deploy: all twelve phases
against production-like settings, plus rollback rehearsal. Skipping phases
is a decision to record ("static phase skipped: no frontend changes"),
not an oversight to discover later.

## Edge cases

- **Multiple databases:** run checks/migrations per database alias;
  `check --database` for each.
- **Celery/beat changes:** verification includes worker import sanity and
  schedule review — a task that fails to import passes web tests.
- **Settings split:** verify with the production settings module explicitly;
  `DJANGO_SETTINGS_MODULE` mistakes verify the wrong app beautifully.
- **Generated files:** schema/coverage artifacts committed only if the
  project convention says so; diff review catches accidental inclusions.

## Verification gate (the loop verifies itself)

- [ ] Every phase reported pass/fail/skipped-with-reason.
- [ ] Commands match CI exactly; results reproducible by another engineer.
- [ ] Blockers named; recommendation explicit (ship / warning / no-ship).
- [ ] Auto-fixes reviewed as diffs, not waved through.
