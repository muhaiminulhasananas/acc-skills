---
name: django-patterns
description: Structure production Django applications — project layout, split settings, model and QuerySet design, DRF serializers/viewsets, a service layer, caching, signals vs explicit calls, middleware, and ORM performance. Use when building or reviewing Django apps, DRF APIs, or ORM-heavy code.
---

# Django Patterns

Django rewards convention and punishes cleverness: structure for
maintainability, keep business logic out of views/models' save methods,
and treat query count as a design constraint. Code patterns:
[references/patterns.md](references/patterns.md); performance/caching depth:
[references/performance-caching.md](references/performance-caching.md).

## When to use
Building/reviewing Django apps or DRF APIs, ORM-heavy code, project
structure, caching, signals, middleware, production settings.

## Project shape
```
config/settings/{base,development,production,test}.py
config/{urls,wsgi,asgi}.py
apps/<domain>/{models,views,serializers,services,selectors,urls,admin,tests}.py
```
Apps by domain (orders, users, billing), not by technical layer across the
whole project. Split settings: `base` shared, environment modules import
and override; secrets from environment variables, never committed;
`DEBUG=False`, explicit `ALLOWED_HOSTS`, secure cookie/HSTS settings in
production; logging configured (structured, level per logger, no PII).
Settings accessed via `django.conf.settings`, not imported modules.

## Models and QuerySets
- Models hold data + simple invariants; `__str__`, `Meta.ordering` only
  where always wanted (it taxes every query), indexes on filtered/joined
  fields, constraints (`UniqueConstraint`, `CheckConstraint`) in the
  database — validation in Python alone races.
- Custom QuerySet with chainable methods (`active()`, `with_category()`,
  `in_stock()`) exposed via `as_manager()`; manager methods for
  table-level operations. Query logic lives here, reusable from views,
  services, and shell — not copy-pasted filter chains in views.
- `select_related` for FK/one-to-one (SQL join), `prefetch_related` for
  M2M/reverse FK (separate query + Python join), `only/defer` sparingly
  (deferred fields cause surprise queries), `values/values_list` for
  read-only aggregates, `annotate` for computed fields instead of Python
  loops over querysets.
- Avoid logic in `save()` that callers cannot see (emails, external calls):
  it fires from admin, fixtures, and bulk paths inconsistently — bulk
  operations skip `save()` entirely. Use services/signals deliberately.

## DRF APIs
- Serializers: explicit field lists (never `fields = "__all__"` on user-
  facing APIs), `SerializerMethodField` for computed read-only data,
  validation in `validate_<field>`/`validate` for shape, state validation
  in services. Separate read/write serializers when shapes diverge.
- ViewSets: `get_queryset` scoped to the requesting user/tenant by default
  (object-level permission is not a substitute for queryset scoping),
  `get_serializer_class` per action, custom `@action` endpoints for
  non-CRUD operations (`POST /orders/{id}/cancel/`), permission classes
  per action. Thin views: parse, authorise, call service, serialize.
- Pagination on every list endpoint; filtering/search/ordering via
  declared backends with allow-listed fields; consistent error shape;
  versioning strategy chosen before clients depend on the API.

## Service layer
Business operations as functions/classes in `services.py`:
`create_order(user, cart) -> Order` wrapped in `transaction.atomic`,
raising domain exceptions views translate to HTTP. Services own
multi-model writes, external calls (with outbox/queue for reliability),
and invariants spanning models. Selectors (`selectors.py`) own complex
reads. Views and serializers never contain transaction logic; models never
call services (circular, hidden). Test services directly without HTTP.

## Caching strategies
- View-level: `cache_page` for anonymous, mostly-static responses;
  `Vary` headers correct or users see each other's pages.
- Template fragment caching for expensive partials with invalidation keys.
- Low-level: `cache.get/set` around expensive computations/queries
  (featured products, category trees) with TTL + explicit invalidation on
  write; cache stampede protection (lock/jitter) on hot keys.
- QuerySet caching is per-queryset-instance only — re-evaluating a fresh
  queryset re-queries; `list(qs)` materialises deliberately.
- Redis in production; cache is an optimisation with a correctness budget:
  decide staleness tolerance per datum, never cache permission decisions
  without invalidation.

## Signals vs explicit calls
Signals (`post_save`, `pre_delete`, custom) decouple, but hide control
flow: receivers registered in `apps.py` `ready()`, `dispatch_uid` to avoid
double registration, `sender=` scoping. Prefer explicit service calls when
the caller must know about failure (email that must send, audit that must
write); signals for genuinely optional side effects (cache invalidation,
profile creation on user creation — and even there, explicit creation in
the registration service is easier to test). Signal receivers must be
idempotent and fast; heavy work goes to a queue.

## Middleware
Custom middleware for cross-cutting request/response concerns: request-id/
logging context, active-user/last-seen tracking, tenant resolution,
security headers beyond defaults. Order matters (security first, session
before auth). Middleware runs on **every** request including health checks
— keep it cheap, no DB writes per request without throttling, and handle
exceptions via `process_exception` sparingly (DRF exception handling is
usually the right layer for API errors).

## Performance essentials
N+1 is the default Django performance bug: list views touching relations
in loops/templates. Fix with `select_related`/`prefetch_related`
(including nested `Prefetch` querysets), `annotate` counts instead of
per-object `.count()`, and query-count assertions in tests for hot
endpoints. Index fields used in filters/ordering/joins; composite indexes
match query shapes. Bulk operations (`bulk_create`, `bulk_update`,
queryset `update/delete`) for batch work — remembering they skip
`save()`, signals, and auto timestamps unless handled. `iterator()` for
large result sets. Detail and worked examples in the reference.

## Quick reference
| Pattern | Use |
|---|---|
| Split settings | dev/prod/test separation |
| Custom QuerySet | reusable chainable queries |
| Service layer | business logic + transactions |
| ViewSet + `@action` | REST endpoints + operations |
| Serializer validation | shape at the boundary |
| `select_related` / `prefetch_related` | FK / M2M N+1 prevention |
| Cache with TTL + invalidation | expensive reads |
| Signals | optional decoupled side effects |
| Middleware | cross-cutting request concerns |

## Pitfalls
Fat views/models with hidden side effects; `__all__` serializers leaking
fields; unscoped querysets (IDOR); caching authenticated pages; signals
doing transactional work; indexes added by hope instead of query plans
(`EXPLAIN`); migrations edited after deployment.

## Verification gate
- [ ] Query count checked on list/detail endpoints (no N+1)
- [ ] Querysets scoped to user/tenant; permission matrix tested
- [ ] Writes transactional in services; external effects queued/outboxed
- [ ] Production settings: DEBUG off, secrets from env, logging sane

Additional worked material: [references/extra-depth.md](references/extra-depth.md).
