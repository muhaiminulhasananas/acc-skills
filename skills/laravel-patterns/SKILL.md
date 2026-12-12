---
name: laravel-patterns
description: Laravel application architecture — routing/controllers, Form Requests, Eloquent patterns without N+1, service/action layers, queues/events, caching, API Resources, and migrations. Use when building or reviewing production Laravel apps.
---

# Laravel Patterns

Keep controllers thin and the domain explicit: route → Form Request →
controller → action/service → Eloquent, with API Resources shaping output.

## Structure
- Controllers orchestrate; business operations live in Action classes (one
  use case each) or services (cohesive domain area). Bind interfaces in the
  container only where swapping/testing genuinely needs it — indirection
  without a second implementation is ceremony.
- Route model binding with scoped bindings for nested resources so a child
  from another parent 404s instead of leaking. Name routes; generate URLs by
  name, never hardcode paths.

## Eloquent without the traps
- Define `$fillable` (or guarded) consciously, casts for dates/enums/JSON,
  and relationships with explicit keys where conventions bend.
- Eager load (`with`, `withCount`) for anything rendered in a loop; enable
  lazy-loading prevention in development (`Model::preventLazyLoading`) to
  catch N+1 early. Query scopes for reusable filters; query objects when
  filter combinations explode.
- Global scopes and soft deletes only with a clear rule — both surprise
  future readers; document why. Transactions around multi-step writes;
  dispatch jobs after commit (`afterCommit`) so workers see the data.
- Migrations: reversible where feasible, indexes with foreign keys, no data
  seeding inside schema migrations, expand-then-contract for zero-downtime
  column changes.

## Input and output
- Form Requests own validation + authorization (`authorize()`), returning
  validated data only — never pass `$request->all()` into models.
- API Resources/collections define the public shape; version the API when the
  shape must change. Consistent error format for API consumers.

## Async and caching
- Events for facts that happened, jobs for work to do; queues with retries,
  backoff, failed-job handling, and idempotent handlers (jobs can run twice).
- Cache with explicit keys/TTL and invalidation on write; remember cache is
  not a database — code must work cold. Config cached in production
  (`config:cache`), env read only inside config files.

## Example
```php
public function store(StoreOrderRequest $request, CreateOrder $create): JsonResponse
{
    $order = $create->handle($request->user(), $request->validated());
    return OrderResource::make($order)->response()->setStatusCode(201);
}
```

## Pitfalls
- Fat models doing HTTP, mail, and billing; logic hidden in observers.
- N+1 in Blade loops; `::all()` on growing tables without pagination.
- Queue jobs capturing models that change before execution — pass ids and
  re-fetch, handle missing records.

## Verification gate
Feature tests cover the endpoint incl. authorization failures; query count
checked on list pages; `php artisan route:list` matches intent; migrations
run fresh + rollback in CI; queue workers process a test job end to end.

## References
- `references/patterns-in-detail.md` — layering, routing/scoped bindings, container, Eloquent, transactions, migrations, Form Requests, resources, queues, cache, config.
- `references/worked-examples.md` — decision tables, order/conversation examples, gate.
