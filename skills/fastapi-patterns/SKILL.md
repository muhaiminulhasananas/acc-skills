---
name: fastapi-patterns
description: Build and review FastAPI services that stay maintainable — app factory and lifespan, Pydantic v2 schemas, dependency injection, thin routers over a transactional service layer, async-safe data access, auth, and httpx/pytest testing. Use when creating or reviewing a FastAPI app, its schemas, dependencies, authentication, or tests.
---

# FastAPI Patterns

FastAPI makes the first endpoint easy and the fiftieth a mess — unless
boundaries are set early. The organising idea: routers translate HTTP,
services own business rules and transactions, schemas define the contract,
dependencies wire it together.

## Layout that scales

```
app/
  main.py          # app factory, lifespan, router registration
  config.py        # pydantic-settings, environment-driven
  dependencies.py  # db session, current user, shared guards
  routers/         # one module per resource, thin handlers
  schemas/         # Pydantic request/response models
  services/        # business logic, transaction boundaries
  models/          # ORM models
tests/             # httpx AsyncClient + pytest fixtures
```

Small apps can collapse folders; keep the responsibilities separate even
when the files are not.

## App factory and lifespan

Create the app in a factory function so tests can build isolated instances
with overridden settings/dependencies. Use the lifespan context manager for
startup/shutdown resources (connection pools, clients) instead of deprecated
event handlers, and close what you open.

## Schemas are the contract

Pydantic v2 models for every request and response: separate create, update,
and read schemas; never return ORM objects directly (they leak columns and
lazy-load surprises). Use field constraints and validators for shape rules,
`model_config` for strictness where it matters, and examples in schema
metadata so the OpenAPI docs teach correct usage. Response models also act
as a filter — a new sensitive column cannot leak by accident.

## Dependencies do the wiring

Database session, authenticated user, pagination, and permission checks are
dependencies (`Depends`), composed and overridable in tests. Auth: verify
credentials in one dependency, authorise per-resource in the service (the
router knows the user; the service knows whether this user may touch this
record). Return 401 for unauthenticated, 403 for authenticated-but-not-allowed,
404 where revealing existence is itself a leak.

## Routers thin, services transactional

A handler parses input, calls one service function, maps the result to a
response. Business rules, multi-step writes, and commit/rollback live in the
service, which receives a session and raises typed domain errors that one
exception handler converts to the API error envelope. This keeps rules
testable without HTTP and prevents half-committed writes from handler code.

## Async honesty

`async def` handlers must not call blocking code: sync ORM, `requests`, or
CPU-heavy work will stall the event loop for every concurrent request. Use
async SQLAlchemy sessions, async HTTP clients, and offload CPU work to a
process pool or background task queue. Plain `def` handlers run in a
threadpool and are the honest choice for sync stacks — mixing models
unknowingly is the bug.

## Testing

`httpx.AsyncClient` against the app with dependency overrides for the
database (test database or transactional rollback per test) and auth.
Cover: happy path, validation errors (422 shape), auth failures, permission
boundaries, and one concurrency-sensitive path if the service has one.
Fixtures build data through services/factories, not raw SQL sprinkled in
tests.

## Worked shape

`POST /orders` → router validates `OrderCreate` → service checks stock,
creates order + line items in one transaction, raises `OutOfStock` (409) →
handler returns `OrderRead` with 201. The test suite exercises the same
flow plus the out-of-stock and unauthenticated cases.

## Pitfalls

- Business logic in handlers; untestable and duplicated across routes.
- Returning ORM models; schema drift becomes API drift.
- Sync database calls inside async handlers.
- Catching all exceptions per-route instead of one error envelope handler.
- Settings read from `os.environ` scattered through modules.

## Verification gate

OpenAPI docs match actual responses; tests pass including auth/permission
cases; no blocking calls on async paths (review or lint); error responses
share one envelope with stable codes.

## References
- `references/patterns-in-detail.md` — structure, factory/lifespan, settings, schemas, DI, routers, services, async, testing.
- `references/worked-examples.md` — decision tables, end-to-end auth flow, edge cases, gate.
