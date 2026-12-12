# Extra depth: auth, celery, channels, property tests, CI

## Authentication and permission test matrix
For every protected endpoint, test the full matrix: anonymous (401/302),
authenticated non-owner (403/404 per your existence-hiding policy),
owner (200), staff/admin (200 where intended), inactive/suspended user
(rejected). Real login flow tested at least once (credentials → session/
token → authenticated request → logout invalidates); `force_authenticate`
for the matrix itself. Token expiry/refresh, password reset token
single-use and expiry, and login throttling each get a test — auth bugs
are security bugs. Permission classes unit-tested directly for branch
coverage plus API tests proving they are actually applied to the viewset.

## Celery and async task testing
Eager mode (`CELERY_TASK_ALWAYS_EAGER`) for logic tests: task runs inline,
exceptions propagate (`EAGER_PROPAGATES`), assert side effects. Separate
tests for task wiring: `.delay()` called with right args (mock the task),
retry behaviour on transient failure (call task function directly with
retry simulation), idempotency (running twice = once effect), and
serialization of arguments (no model instances passed, ids only).
Periodic tasks: schedule config asserted, task body tested as a function.
A task that only works eagerly because it relies on request context is a
production bug eager mode hides — pass ids/context explicitly.

## Channels/websockets and realtime
`WebsocketCommunicator` tests: connect authenticated/unauthenticated,
send/receive message shapes, group broadcast reaches members only,
disconnect cleanup. Async tests with `pytest.mark.asyncio` and
`database_sync_to_async` boundaries respected. Keep realtime tests few
and focused on protocol/permission behaviour; business logic stays in
sync service tests.

## Property-based tests with Hypothesis
Pure logic (pricing, slugify, date arithmetic, parsers) earns Hypothesis
strategies: invariants (round-trip encode/decode, totals equal sum of
parts, output always valid per `full_clean`), shrinking to minimal
counterexamples, `@example` regression cases pinned. Django model
strategies via `hypothesis-django`/`from_model` for field-shaped data.
Database-backed Hypothesis tests are slow — use `build()`/unsaved
instances where persistence is irrelevant, cap examples in CI profile.

## Test data at scale and suite speed
Factory `create_batch` with `bulk` traits; `factory.django.mute_signals`
where signal side effects slow or pollute tests (and a separate test
proving the signal fires). Query-count assertions
(`django_assert_num_queries`) on list endpoints guard N+1 regressions.
Suite speed budget: profile with `--durations=20`; usual culprits are
password hashing (fast hasher in test settings), migrations per run
(`--reuse-db`), excessive DB writes (build vs create), and integration
tests in the unit path. `pytest-xdist` parallel with per-worker DBs once
isolation is proven; `--create-db` in CI for a clean, migration-true run.

## CI pipeline shape
Jobs: lint/typecheck; unit+API tests with coverage gate; migration check
(`makemigrations --check --dry-run`, migrate from empty); integration
tests against production-engine DB (Postgres service container); coverage
report artefact. Fail on warnings configured as errors for deprecations
you intend to fix. Cache pip/poetry dependencies; test database created
fresh per CI run — `--reuse-db` is a local optimisation, not a CI one.

## Worked example: permission matrix as parametrization
```python
@pytest.mark.django_db
@pytest.mark.parametrize("actor,expected", [
    ("anonymous", 401), ("other", 403), ("owner", 200), ("admin", 200),
])
def test_product_detail_permissions(api_client, product, actors, actor, expected):
    user = actors[actor]
    if user is not None:
        api_client.force_authenticate(user)
    response = api_client.get(f"/api/products/{product.pk}/")
    assert response.status_code == expected
```
One test, four behaviours, failure names the actor — the matrix stays
visible and new roles add a row, not a new test method.
