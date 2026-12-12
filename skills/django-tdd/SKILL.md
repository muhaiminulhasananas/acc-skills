---
name: django-tdd
description: Drive Django and DRF development test-first with pytest-django — red-green-refactor workflow, factories, model/view/serializer/API tests, mocking external services, and coverage used as a signal rather than a target. Use when writing Django tests or building a feature test-first.
---

# Django TDD

Tests are the specification you can run. pytest-django + factory_boy,
red–green–refactor, mocking only at external boundaries, coverage as a
signal. Examples: [references/examples.md](references/examples.md);
setup/coverage: [references/setup-coverage.md](references/setup-coverage.md).

## When to use
New Django apps, DRF APIs, model/view/serializer tests, test infrastructure
setup, bug-fix regression tests.

## The loop
1. **RED**: write the failing test for the behaviour (e.g. a user is created
   with a normalised email); run it; confirm it fails on the assertion, not
   on imports/fixtures.
2. **GREEN**: minimal model/view/serializer code to pass — create the model
   or factory the test needs, nothing speculative.
3. **REFACTOR**: extract service/queryset methods, rename, deduplicate —
   suite green at every step.
One behaviour per test, descriptive names
(`test_user_cannot_delete_others_post`), edge cases (empty, `None`,
boundaries) and permission boundaries always included.

## Setup that stays fast
- `pytest.ini`/`pyproject.toml`: `DJANGO_SETTINGS_MODULE=config.settings.test`,
  test paths, markers registered, `--reuse-db` and `--nomigrations` options
  available for the inner loop.
- `config/settings/test.py`: migrations disabled for speed where safe
  (a `DisableMigrations` shim), fast password hasher (MD5 hasher in tests
  only), locmem email backend, Celery eager mode
  (`CELERY_TASK_ALWAYS_EAGER=True`) unless async behaviour is under test,
  in-memory cache. Warning: `--nomigrations`/disabled migrations hide
  migration bugs — CI must run the real migrations at least once.
- `tests/conftest.py`: shared fixtures — `api_client` (DRF `APIClient`),
  authenticated clients per role, user/product fixtures built on factories.
  Fixtures eliminate duplication; over-global fixtures hide dependencies —
  keep fixture scope as narrow as the sharing actually is.

## Factory Boy
Factories with `Faker` attributes, `LazyAttribute` for derived values
(`obj.name.lower()` email), `SubFactory` for relations, traits for states
(`admin`, `inactive`), `create_batch(n)` for multiples, `build()` when the
DB is not needed. One factory fix propagates to every test when the schema
grows; hand-built `objects.create(...)` in forty tests does not.

## What to test per layer
- **Models**: creation/defaults, `full_clean()` validation, custom
  QuerySet/manager methods (`Product.objects.active()`), relationships and
  counts (`product.tags.count()`), `refresh_from_db()` persistence claims,
  `__str__`, ordering.
- **Views (Django)**: status, redirects (`assertRedirects`), template used
  (`assertTemplateUsed`), context content, login-required behaviour,
  permission denials. Assert on content/data, not brittle HTML structure.
- **DRF serializers**: `is_valid()` true/false paths, error keys/messages,
  `save()` effects, read-only/write-only field behaviour, nested writes.
- **DRF API/viewsets**: list/detail/create/update/delete status codes,
  pagination, filtering/search params, `force_authenticate()` for unit-ish
  API tests plus at least one real-token test, owner-vs-other permission
  matrix, throttling where configured.
- **Integration**: full flows across layers (register → verify → login →
  create resource → email in `mail.outbox`), asserting each step's
  observable effect. Few, valuable, slower — keep them segregated by marker.

## Mocking discipline
Patch where the name is **looked up**, not where it is defined:
`@patch('apps.orders.views.stripe')` / `patch('module.function')`.
Mock external services (payment gateway `Charge.create`, HTTP APIs, SMS),
assert called once with expected arguments (`assert_called_once`), and test
the failure path (gateway raises → order not marked paid, user sees error).
Email: locmem backend + `mail.outbox` assertions, or
`@override_settings(EMAIL_BACKEND=...)`; assert recipient, subject, and
that no mail is sent on failure paths. Never mock the ORM or the code under
test; over-mocking produces tests that pass while the app is broken.

## Coverage, honestly
`pytest --cov=apps --cov-report=html` / `--cov-report=term-missing`.
Goals: models 90%+, serializers 85%+, views 80%+, services 90%+,
utilities 80%+, overall 80%+. Configure `.coveragerc`/`pyproject` source
and exclusions (migrations, settings, `manage.py`) explicitly. Review
missing lines for untested branches; branch coverage on permission and
validation logic matters more than line coverage on happy paths.

## Do / don't
Do: factories; one assertion focus per test; descriptive names; edge and
permission cases; mock externals; fixtures; `--reuse-db`/`--nomigrations`
for speed in the inner loop.
Don't: test Django/third-party internals; ignore failing tests; order-
dependent tests; over-mock; test private methods; use the production
database; assert on implementation details that refactor should be free
to change.

## Quick reference
| Pattern | Usage |
|---|---|
| `@pytest.mark.django_db` | enable DB access |
| `client` / `api_client` | Django / DRF test clients |
| `factory.create_batch(n)` | multiple objects |
| `patch('module.function')` | mock external dependency |
| `override_settings` | temporary settings change |
| `force_authenticate()` | bypass auth in API tests |
| `assertRedirects`, `assertTemplateUsed` | view assertions |
| `mail.outbox` | sent-email assertions |

## Anti-patterns
Tests that pass only in suite order; `time.sleep` for async work (use eager
mode or await signals); asserting status code but not DB/side effects;
factory defaults so magical nobody knows what data a test has; coverage
chasing with assertion-free tests.

## Verification gate
- [ ] Test seen RED for the right reason before implementation
- [ ] Permission allow/deny matrix covered for the endpoint
- [ ] External services mocked incl. failure path; no network in tests
- [ ] CI runs real migrations + coverage gate; suite order-independent

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
