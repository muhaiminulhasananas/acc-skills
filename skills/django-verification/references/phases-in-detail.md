# Verification Phases in Detail (Django)

Run in order; stop-and-fix beats collecting failures across phases when an
early phase (environment, migrations) invalidates later evidence. Record
pass/fail per phase for the final report.

## Phase 1: Environment

`python --version` matches project pin; virtualenv active (interpreter path
inside the project env, not system Python); required environment variables
present (check names, never print secret values); dependencies installed
from the lockfile/requirements actually used in production.

## Phase 2: Code quality and formatting

```bash
mypy . --config-file pyproject.toml
ruff check .            # lint; --fix only deliberately, then re-check diff
black . --check         # formatting; `black .` to fix
python manage.py check  # Django system checks
```

Import sorting per project config (ruff isort rules or isort). Auto-fixes are
changes: review them like code, don't bundle silently into a feature PR.

## Phase 3: Migrations

```bash
python manage.py showmigrations
python manage.py makemigrations --check   # missing migrations = fail
python manage.py migrate --plan           # dry-run what would apply
python manage.py migrate                  # apply in test environment
python manage.py makemigrations --merge   # only if leaf conflicts exist
```

Also judge safety, not just existence: destructive operations, non-nullable
columns without defaults on populated tables, long-locking index builds,
data migrations that aren't reversible/idempotent. `--check` passing does
not mean the migration is safe to deploy.

## Phase 4: Tests and coverage

```bash
pytest --cov=apps --cov-report=html --cov-report=term-missing --reuse-db
pytest apps/users/tests/     # targeted app
pytest -m "not slow"         # fast subset
pytest -m integration        # integration only
```

Coverage targets: models 90%+, serializers 85%+, views 80%+, services 90%+,
overall 80%+. Report per-app breakdown; a high average hiding an untested
payments app is a fail in spirit. `--reuse-db` speeds local loops; CI runs
fresh. Flaky tests are failures with extra steps — quarantine explicitly
with an owner, never retry-until-green silently.

## Phase 5: Security scan

```bash
pip-audit                                   # dependency vulnerabilities
python manage.py check --deploy             # production settings checks
bandit -r . -f json -o bandit-report.json    # code security lint
gitleaks detect --source . --verbose        # secret scanning, if installed
```

Verify env-var handling: `DEBUG=False` path, allowed hosts, secure cookies,
HSTS via deploy checks. Triage findings: fix, or record accepted risk with
reason and expiry — a scanner everyone ignores is worse than none.

## Phase 6: Management commands and runtime sanity

`python manage.py check` (model/system issues) ·
`python manage.py collectstatic --noinput --clear` (static pipeline works) ·
superuser creation path works in test env if relied upon ·
`python manage.py check --database default` (DB connectivity/integrity) ·
cache verification via shell round-trip if Redis is used. Each proves a
deploy-time operation before deploy time.

## Phase 7: Performance checks

N+1 hunting: Django Debug Toolbar SQL panel in dev (`DEBUG=True`) for
duplicate queries; or query-count assertions in tests
(`assertNumQueries`) for hot endpoints. Check missing indexes for filtered/
ordered columns on large tables; `EXPLAIN` the worst query rather than
guessing. Performance phase is targeted (changed endpoints), not a full
audit every run.

## Phase 8: Static assets

npm dependencies installed if the project uses them; frontend build
(webpack/vite) succeeds; `python manage.py findstatic css/style.css`
resolves expected assets; collectstatic output complete. A green test suite
with broken staticfiles is a broken deploy.

## Phase 9: Configuration review

In a shell, verify critical settings resolve as intended for the target
environment (without printing secrets): debug flag, allowed hosts, database
engine/host, cache backend, email backend, storage backend, timezone.
Settings that differ between local and production are where "works on my
machine" lives.

## Phase 10: Logging

Emit a test log at each level through the configured handlers; confirm
format, destination, and that sensitive data (passwords, tokens) is filtered.
Check log files/rotation if file handlers are configured. Silent logging
misconfiguration is discovered during the first incident otherwise.

## Phase 11: API documentation (DRF projects)

```bash
python manage.py generateschema --format openapi-json > schema.json
python -m json.tool schema.json > /dev/null   # valid JSON
```

Schema generates without warnings, matches the changed endpoints, and
Swagger UI (`/swagger/` where drf-yasg/spectacular provides it) loads.
Schema diff in review catches accidental API breakage.

## Phase 12: Diff review

`git diff --stat`, full `git diff`, changed-file list. Scan for: debug
prints, commented-out code, TODO without owner, accidental file inclusions
(env files, dumps, media), migration + model mismatch, settings changes
smuggled into feature work. The diff is the deliverable; read all of it.

## Output template

Per phase: ✓/✗ with the command and headline result (e.g. "✓ mypy: no type
errors", "✗ ruff: 3 issues, auto-fixed — review diff", coverage overall and
per app, "✗ pip-audit: 2 vulnerabilities, fix required"). End with an
explicit recommendation: ship / ship with named warnings / do not ship,
and the blocking items listed. Example shape: overall coverage 87%
(users 92, products 89, orders 85, payments 91) with a warning
recommendation until dependency vulnerabilities are fixed.

## Pre-deployment checklist

Coverage ≥80% · migrations checked and safe · deploy checks clean ·
dependency/code/secret scans triaged · collectstatic works · settings and
logging verified for target env · API schema current · diff fully read ·
rollback path known (previous release + migration reversibility).

## CI integration (GitHub Actions shape)

checkout → setup-python → cache pip → install requirements + tools
(ruff, black, mypy, pytest, pytest-django, pytest-cov, bandit, pip-audit) →
ruff → black --check → mypy → bandit (JSON artifact) → pip-audit → tests
with coverage XML (test DB service/env such as `DATABASE_URL` for the CI
database) → upload coverage (codecov action). CI must run the same commands
as local verification; drift between the two invalidates both.

## Quick reference

| Check | Command |
|---|---|
| Type checking | `mypy .` |
| Linting | `ruff check .` |
| Formatting | `black . --check` |
| Migrations | `python manage.py makemigrations --check` |
| Tests | `pytest --cov=apps` |
| Security | `pip-audit && bandit -r .` |
| Django deploy check | `python manage.py check --deploy` |
| Static | `python manage.py collectstatic --noinput` |
| Diff | `git diff --stat` |
