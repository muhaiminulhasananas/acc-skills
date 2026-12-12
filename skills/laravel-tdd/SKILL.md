---
name: laravel-tdd
description: Test-driven Laravel development with PHPUnit or Pest — factories, feature/HTTP and JSON API tests, Sanctum auth testing, fakes for mail/queue/storage/events, authorization tests, and coverage. Use when writing Laravel tests or driving a feature test-first.
---

# Laravel Testing / TDD

Write the test that describes the behaviour, watch it fail for the right
reason, make it pass with the smallest change, refactor. PHPUnit and Pest
share the same Laravel testing layer — pick one style per project and stay
consistent. Worked tests: [references/examples.md](references/examples.md);
fakes/coverage/commands: [references/fakes-and-coverage.md](references/fakes-and-coverage.md).

## When to use
New Laravel features/endpoints (incl. Sanctum/Passport APIs), Eloquent
models/relationships/scopes/accessors, HTTP controllers and form requests,
mocking queues/mail/notifications/HTTP, setting up test infrastructure.

## Red–green–refactor in Laravel terms
1. **Red**: feature test first for user-visible behaviour
   (`test_guests_cannot_create_products`), run it, confirm the failure is
   the missing behaviour — not a typo, missing factory, or DB error.
2. **Green**: route + controller + validation + model change, minimum to pass.
3. **Refactor**: extract action/service, tighten validation, rename — suite
   green throughout. Add unit tests for extracted logic with edge cases.
Bug fix = regression test reproducing the bug first, then fix.

## Setup
- `phpunit.xml`: `Unit` and `Feature` suites (`tests/Unit`, `tests/Feature`),
  testing env (`APP_ENV=testing`), in-memory/SQLite or dedicated test DB,
  array drivers for cache/session/mail, sync queue unless queue behaviour
  itself is under test. Never run tests against a development/production DB.
- Base `TestCase` uses `RefreshDatabase` (migrate + wrap/refresh per test)
  for feature tests; helpers like `actingAsUser()` / `actingAsAdmin()`
  built on factories; `withoutExceptionHandling()` temporarily while
  debugging a 500 to see the real stack trace — remove before committing.
- Speed: SQLite `:memory:` is fastest but differs from MySQL/Postgres
  (JSON, full-text, strict types); use the production engine in CI at
  least. Parallel testing (`php artisan test --parallel`) once the suite
  grows; each process needs its own test database.

## Factories over manual creation
Define factories with realistic defaults (`fake()->name()`,
`fake()->unique()->safeEmail()`), states (`unverified()`, `outOfStock()`,
`admin()`), and relationships. In tests:
`User::factory()->create()`, `Product::factory()->count(5)->create()`,
`->make()` when persistence is not needed, `->for($user)` /
`->has(Post::factory()->count(3))` for relations, `sequence()` for varied
attributes. Factories keep tests readable and resilient to schema additions
— a new non-nullable column is fixed in one factory, not forty tests.

## What to test, per layer
- **Models**: relationships (`belongsTo`, `hasMany` — assert type and
  linkage), scopes (`active()`, `admin()` include/exclude correctly),
  accessors/casts, hidden attributes not in `toArray()`/JSON, soft deletes.
- **Feature/HTTP**: guest redirects to login, authorised happy path,
  validation errors (`assertSessionHasErrors`), forbidden for other users'
  resources (`assertForbidden`), redirects and flash/session state.
- **JSON API**: status (`assertOk`, `assertCreated`, `assertUnprocessable`,
  `assertUnauthorized`), structure (`assertJsonStructure`), fragment
  (`assertJsonFragment`), pagination meta, error shape consistency.
- **Sanctum auth**: register/login happy paths, wrong password → 422,
  bearer token authenticates (`withToken($token)`), revoked/expired token
  rejected, abilities/scopes enforced where used. `actingAs($user,
  'sanctum')` for session-style tests vs real token issuance tests — test
  real issuance at least once end to end.
- **Artisan commands**: `$this->artisan('newsletter:send')
  ->expectsOutput(...)->assertExitCode(0)`; empty-state case (no
  subscribers) and failure exit codes.
- **Authorization**: policies/gates per role — owner can, other user
  cannot, admin/super-admin via `Gate::before` can; test both allow and
  deny, on every sensitive action (view/update/delete).

## Fakes over mocks for framework services
`Http::fake()`, `Mail::fake()`, `Notification::fake()`, `Queue::fake()`,
`Storage::fake('public')`, `Event::fake()` — assert with
`Mail::assertSent`, `Queue::assertPushed`, `Storage::assertExists`,
`Event::assertDispatched`, plus `assertNothingSent`/`assertNotPushed` on
error paths. Fake at the boundary you own; mock your own service classes
(Mockery) only where a fake does not exist, and assert behaviour, not
internal call choreography. Details and HTTP fake sequences (success,
gateway failure, retry-on-timeout): reference file.

## Pest feature tests
Same capabilities, functional syntax: `it('stores a product', function () {
... })`, `beforeEach` for setup, datasets for input matrices, expectations
(`expect($response->status())->toBe(201)`), architecture tests
(`arch()->expect('App\Http\Controllers')->not->toUse(...)`) where useful.
Do not mix Pest and PHPUnit styles in one file; shared helpers live in
`tests/Pest.php`.

## Coverage goals (floor, not target)
Models 95%+, actions/services 90%+, form requests 90%+, policies 95%+,
controllers 85%+, overall 80%+. Generate with Xdebug/PCOV:
`vendor/bin/phpunit --coverage-clover=coverage.xml` for CI thresholds, or
`vendor/bin/pest --coverage --min=80`. Review uncovered lines for missing
behaviour tests; do not write assertion-free tests to move the number,
and exclude genuinely untestable glue explicitly rather than silently.

## Do / don't
Do: factories over `create()` arrays; one logical assertion focus per test;
descriptive names (`test_users_cannot_modify_others_products`); edge cases
and authorization boundaries; fakes for external services;
`RefreshDatabase` clean state; `assertDatabaseHas` / `assertSoftDeleted`
for persistence claims.
Don't: test Laravel internals or third-party code; make tests depend on
each other or execution order; over-mock (boundaries only); test private
methods (go through the public interface); couple tests to HTML structure
(assert text/data, not markup); leave `withoutExceptionHandling()` or
`dd()` in committed tests.

## Quick reference
| Pattern | Usage |
|---|---|
| `RefreshDatabase` | reset DB between tests |
| `$this->actingAs($user)` | authenticate (web guard) |
| `$this->withToken($token)` | Sanctum bearer auth |
| `Model::factory()->count(5)->create()` | bulk fixtures |
| `Http::fake([...])` / `Mail::fake()` / `Queue::fake()` | trap externals |
| `Event::fake()` / `Storage::fake('public')` / `Notification::fake()` | trap effects |
| `assertDatabaseHas`, `assertSoftDeleted` | persistence assertions |
| `assertSessionHasErrors`, `assertForbidden`, `assertUnauthorized` | HTTP outcomes |

## Pitfalls
Tests passing only because of leftover DB state; asserting status but not
side effects (mail queued, row written); validation tested only for
missing fields, not wrong types/boundaries; time-dependent tests without
`travel()`/`Carbon::setTestNow`; file-upload tests writing to the real disk.

## Verification gate
- [ ] New test failed for the right reason before the change
- [ ] Allow **and** deny paths tested (guest, owner, other, admin)
- [ ] Side effects asserted via fakes/database, not just status codes
- [ ] Suite passes from a clean checkout; coverage thresholds met
