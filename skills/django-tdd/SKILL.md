---
name: django-tdd
description: Drive Django and DRF development test-first with pytest-django — red-green-refactor workflow, factories, model/view/serializer/API tests, mocking external services, and coverage used as a signal rather than a target. Use when writing Django tests or building a feature test-first.
---

# Django TDD

Tests are the specification you can run. Write the failing test that describes the behaviour, make it pass with the smallest honest implementation, then refactor with the suite as a safety net.

## The loop

1. **Red** — one test, one behaviour, failing for the right reason (assertion, not import error). If you can't write the test, the design isn't clear yet; that's the test working.
2. **Green** — minimal code to pass; no speculative generality.
3. **Refactor** — improve names/structure/duplication while green; commit at green points.

Test at the highest level that still runs fast: service/domain logic as unit tests, HTTP behaviour through the test client/API client, a few full-flow integration tests for critical journeys. A pyramid, not a trophy of slow end-to-end tests.

## Setup that stays fast

- pytest-django with test settings: fast password hasher, in-memory email backend, eager Celery, migrations disabled only if schema creation stays faithful (it can hide migration bugs — keep a CI job with migrations on).
- Factories (factory_boy) over fixtures: explicit, composable, no stale JSON. Traits for common states (`OrderFactory(paid=True)`); `build()` when the DB isn't needed.
- `django_db` markers scoped per test; transaction tests only where commit behaviour is the subject.

## What to test per layer

- **Models** — invariants, constraints, custom QuerySet methods, `__str__` sanity. Not Django's own field machinery.
- **Services** — business rules, transaction rollback on failure, idempotency where promised. This is where most tests belong.
- **Views/API** — status codes, permission matrix (including other users' objects), serializer validation errors, pagination shape, query counts on list endpoints.
- **Serializers** — field exposure (no accidental leaks), write validation, read/write shape differences.
- **Tasks** — body logic directly, retry/idempotency policy, on-commit enqueueing via captured callbacks.

## Mocking discipline

Mock at the boundary you own (your email/payment/HTTP client wrapper), not deep inside libraries. Assert behaviour ("confirmation email queued for this order") not implementation trivia. If mocking is painful, the code is coupled — fix the seam, not the test. Never mock the database for logic that is really about queries.

## Coverage, honestly

Track coverage to find untested branches, especially error paths; a percentage target alone produces assertion-free tests. Require coverage on changed code in review; investigate drops in critical modules. 100% of a trivial module matters less than the failure branch of payments.

## Anti-patterns

Tests that mirror implementation line-by-line · shared mutable state between tests · factories creating half the database per test · sleeping/waiting on real time (freeze or inject clocks) · asserting only status 200 · testing Django/DRF internals.

## Verification gate

Suite green from a clean checkout with one command · new behaviour arrived with a test that failed before the change · permission/IDOR cases covered · no test depends on order or wall-clock · runtime budget respected (slow tests marked and justified).

## Example rhythm

"Users can cancel their own pending order" → API test: owner cancels (200, status cancelled, refund task queued), other user gets 404, shipped order gets 409 → implement service + view → refactor status transitions into the model/service → suite green.
