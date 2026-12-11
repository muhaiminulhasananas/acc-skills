---
name: django-patterns
description: Structure production Django applications — project layout, split settings, model and QuerySet design, DRF serializers/viewsets, a service layer, caching, signals vs explicit calls, middleware, and ORM performance. Use when building or reviewing Django apps, DRF APIs, or ORM-heavy code.
---

# Django Patterns

Django rewards convention and punishes cleverness. The patterns below keep a growing codebase navigable: thin views, explicit services, queries you can reason about.

## Project shape

- Apps by domain (`orders`, `users`, `billing`), each with models/views/services/tests; shared utilities in a `core` app that imports nothing domain-specific.
- Split settings (`base` / `development` / `production` / `test`), secrets and environment differences from env vars, `base` importable without side effects.
- Custom user model from day one — retrofitting `AUTH_USER_MODEL` later is a migration epic.

## Models & QuerySets

- Business rules that are invariants live on the model/constraints (`CheckConstraint`, `UniqueConstraint` with conditions); workflow logic lives in services.
- Custom QuerySet methods (`Order.objects.open().for_customer(c)`) compose better than manager one-offs and read like the domain.
- `__str__`, explicit `related_name`s, `db_index` only where query patterns justify it — every index taxes writes.
- Money as integer minor units or `Decimal`, never float. Timezone-aware datetimes always.

## ORM performance

- `select_related` for FK/one-to-one you will traverse; `prefetch_related` for reverse/M2M; `only()`/`defer()` sparingly (they cause surprise queries).
- Prove N+1 absence with query-count assertions in tests for list endpoints, not vibes.
- Bulk operations (`bulk_create`, `bulk_update`, queryset `update`) for batch work, remembering they skip `save()` and signals.
- Aggregate/annotate in the database instead of Python loops over querysets; paginate every list that can grow.

## DRF APIs

- Serializers validate shape; services enforce business rules; viewsets orchestrate. Validation duplicated in serializer and service drifts — pick one owner per rule.
- Explicit serializer fields (never `__all__` on write paths), separate read/write serializers when shapes differ.
- Permissions per viewset/action, throttling on expensive or auth endpoints, consistent error envelope.
- Version the API in the URL or header from the first external consumer.

## Service layer

Functions like `place_order(customer, items) -> Order` in `services.py`: one transaction boundary, explicit inputs/outputs, no request objects. Views, tasks, and management commands all call the same service — that's the test that the layer is real.

## Caching

Cache at the narrowest correct level: computed fragments/values with explicit invalidation, then view caching, then HTTP caching headers. Every cache entry needs an owner and an invalidation story; "TTL will handle it" is acceptable only when staleness is genuinely harmless. Cache stampede protection on hot keys.

## Signals vs explicit calls

Signals decouple but hide control flow and complicate testing/ordering. Prefer explicit service calls; reserve signals for truly cross-cutting reactions (audit, cache busting) where the sender must not know. Never put critical business logic solely in a signal.

## Middleware

Order matters and is part of the design: security → session → auth → your middleware. Keep middleware fast, exception-safe, and free of database writes on every request unless that's its documented job.

## Verification gate

Query counts asserted on list/detail endpoints · migrations reviewed · service layer covered without HTTP · settings import cleanly per environment · no float money, no naive datetimes (lint for both).

## Pitfalls

Fat views doing workflow inline · `__all__` serializers leaking fields · signals as invisible architecture · caching without invalidation owner · indexes added by superstition.
