---
name: laravel-verification
description: Pre-merge/pre-deploy verification loop for Laravel — environment and Composer checks, lint/static analysis, tests with coverage, dependency security audit, migration checks, build assets, queue/scheduler readiness. Use when verifying a Laravel project before merge or release.
---

# Laravel Verification Loop

Run before opening a pull request, after major refactors or dependency upgrades, and as pre-deployment verification for staging or production — the full lint → test → security → deploy-readiness pipeline. Run phases sequentially, cheapest failures first, from environment checks through deployment readiness so each layer builds on the last, and report each phase pass/fail with evidence. A red phase stops the release claim: fix it, or explicitly waive it with a named owner — never silently skip.

Ordering logic:

- Environment and Composer checks gate everything else; stop immediately if they fail.
- Linting/static analysis should be clean before running full tests and coverage (no point testing code that will be reformatted or has type errors).
- Security and migration reviews happen after tests, so behaviour is verified before data or release steps.
- Build/deploy readiness and queue/scheduler checks are final gates; any failure blocks release.

## Phase 1: Environment checks

```bash
php -v
composer --version
php artisan --version
```

- PHP version and extensions match `composer.json` platform requirements — and match production. Verifying on a dev machine whose PHP/extensions differ from production invalidates the whole run; state environment parity in the report.
- `.env` is present and required keys exist (check names only, never print values).
- `APP_DEBUG=false` for production environments.
- `APP_ENV` matches the target deployment (`production`, `staging`).
- `storage/` and `bootstrap/cache/` are writable in the target environment.

If using Laravel Sail locally, run the same checks through Sail so versions reflect the container, not the host:

```bash
./vendor/bin/sail php -v
./vendor/bin/sail artisan --version
```

## Phase 1.5: Composer and autoload

```bash
composer validate
composer dump-autoload -o
```

Also confirm the lock file is in sync (`composer install --dry-run` shows no changes) and the production install carries no dev dependencies. The optimized autoloader (`-o`) is a production build step, not something to commit.

## Phase 2: Linting and static analysis

```bash
vendor/bin/pint --test
vendor/bin/phpstan analyse
```

Pint in `--test` mode reports style violations without rewriting files — right for verification and CI. Run Larastan/PHPStan at the project's configured level, and treat new baseline entries as a smell: a baseline addition that hides a real bug is a failed phase wearing a green costume. If the project uses Psalm instead of PHPStan:

```bash
vendor/bin/psalm
```

## Phase 3: Tests and coverage

```bash
php artisan test
```

Coverage (CI), which needs Xdebug or PCOV in coverage mode:

```bash
XDEBUG_MODE=coverage php artisan test --coverage
```

Full suite green, coverage at or above the project threshold. Flaky tests get named in the report rather than re-run into passing. Beware the parity trap: green tests against SQLite while the production MySQL migration fails — database-touching changes need at least one run against the production engine.

CI example (format → static analysis → tests):

```bash
vendor/bin/pint --test
vendor/bin/phpstan analyse
XDEBUG_MODE=coverage php artisan test --coverage
```

## Phase 4: Security and dependency checks

```bash
composer audit
```

Add `npm audit` (or the frontend equivalent) when the project has frontend dependencies, and a secrets scan of the diff. Findings are triaged with severity and a fix-or-waive decision per advisory — "audit ran" is not a result, the triage is.

## Phase 5: Database and migrations

```bash
php artisan migrate --pretend
php artisan migrate:status
```

`--pretend` prints the SQL without executing it — read it. Then:

- Review destructive migrations carefully (drops, column removals, type narrowings).
- Migration filenames follow `Y_m_d_His_*` (e.g. `2025_03_14_154210_create_orders_table.php`) and describe the change clearly.
- Rollbacks are possible: verify `down()` methods, and avoid irreversible data loss without explicit backups.
- Migrations run cleanly on a fresh database *and* against a production-like snapshot; no pending migrations remain unaccounted for; seeders needed for release are identified.

## Phase 6: Build and deployment readiness

```bash
php artisan optimize:clear
php artisan config:cache
php artisan route:cache
php artisan view:cache
```

- Cache warmups succeed under production configuration — in the deploy environment. Building `config:cache` locally and committing it freezes local env values into the release; caches are built at deploy, never committed.
- Frontend build succeeds and assets are versioned.
- Queue workers and scheduler are configured for the target (detailed next phase).
- `storage/` and `bootstrap/cache/` writable in the target environment (recheck here if Phase 1 ran elsewhere).

## Phase 7: Queue and scheduler checks

```bash
php artisan schedule:list
php artisan queue:failed
```

- `schedule:list` shows the expected entries — and the cron line that invokes the scheduler is actually installed on the target, not just defined in code.
- `queue:failed` reviewed: failed-job handling is a decision, not a surprise.
- Workers restart on deploy (`php artisan queue:restart` in the deploy script) — forgetting this leaves workers running old code indefinitely.

If Horizon is used:

```bash
php artisan horizon:status
```

If `queue:monitor` is available, check backlog without processing jobs:

```bash
php artisan queue:monitor default --max=100
```

**Active verification (staging only):** dispatch a no-op job to a dedicated queue and run a single worker to process it, ensuring a non-`sync` queue connection is configured:

```bash
php artisan tinker --execute="dispatch((new App\Jobs\QueueHealthcheck())->onQueue('healthcheck'))"
php artisan queue:work --once --queue=healthcheck
```

Verify the job produced the expected side effect (log entry, healthcheck table row, or metric). Only run this on non-production environments where processing a test job is safe.

## Example flows

Minimal flow (PR gate):

```bash
php -v
composer --version
php artisan --version
composer validate
vendor/bin/pint --test
vendor/bin/phpstan analyse
php artisan test
composer audit
php artisan migrate --pretend
php artisan config:cache
php artisan queue:failed
```

CI-style pipeline (pre-deploy):

```bash
composer validate
composer dump-autoload -o
vendor/bin/pint --test
vendor/bin/phpstan analyse
XDEBUG_MODE=coverage php artisan test --coverage
composer audit
php artisan migrate --pretend
php artisan optimize:clear
php artisan config:cache
php artisan route:cache
php artisan view:cache
php artisan schedule:list
```

## Reporting

One line per phase, command plus result, failures with owner and fix. Example: "Phase 4 Security: FAIL — 1 high advisory in package X, fixed in 2.4.1; upgrade required before deploy. All other phases pass; coverage 81%." The final verdict (ready / not ready) follows from the phase results, not from optimism.

## Pitfalls

- Verifying on a dev machine whose PHP/extensions differ from production.
- `config:cache` built locally and committed, freezing local env values.
- Green tests against SQLite while the production MySQL migration fails.
- Forgetting queue workers run old code after deploy.
- Pint run without `--test` during verification, silently reformatting the tree being verified.
- Active queue healthcheck run against production.

## Verification gate

Every phase reported with command + result; environment/Composer failures stopped the run; failures have an owner and a fix or explicit waiver; environment parity stated; migration SQL was read, not just generated; queue/scheduler proven on the target, not assumed from code.
