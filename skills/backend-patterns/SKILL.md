---
name: backend-patterns
description: Server-side architecture patterns for Node.js/Express/Next.js-style backends — layered handlers/services/repositories, database query discipline, caching, centralized errors and retries, authn/authz, rate limiting, background jobs, and structured logging. Use when building or reviewing API routes and their data access, or fixing N+1s, cache, and error-handling problems.
---

# Backend Patterns

Backend quality is mostly about boundaries: handlers that only translate
HTTP, services that own business rules, repositories that own data access,
and cross-cutting concerns (auth, errors, logging, limits) applied
uniformly instead of reinvented per route. The patterns below assume a
TypeScript Node stack but transfer to any server framework.

## Layering

```
route/handler → service → repository → database / external APIs
     ↑ middleware: auth, rate limit, request logging, error handling
```

- **Handlers** parse/validate input, call one service method, shape the
  response. No business rules, no queries.
- **Services** own business logic and orchestrate repositories/external
  calls. They don't know about HTTP status codes.
- **Repositories** own data access behind an interface
  (`findById`, `create`, `update`…), so storage can change and services
  can be unit-tested with fakes. Don't build a repository that merely
  mirrors the ORM one-to-one with no added boundary — that's indirection
  without value; add the layer when it hides something real.

Resource-shaped routes (`GET/POST /api/markets`, `GET/PATCH/DELETE
/api/markets/:id`, filters via query params) — see `api-design` for the
contract side.

## Database Discipline

- **Select what you need.** Explicit columns over `SELECT *`: smaller
  payloads, stable contracts when schemas grow, index-friendly queries.
- **Kill N+1s by batching:** collect IDs, one query, join in memory with a
  map. Any `await` inside a loop over rows is a suspect — justify it or
  batch it.
- **Index for your query shapes** (filters + sort together), and check
  with `EXPLAIN` before/after on realistic data volume.
- **Transactions for multi-write invariants:** if two writes must succeed
  or fail together, they're one transaction (or one RPC/stored function
  where the platform requires it). Never simulate atomicity with
  try/catch and compensating deletes.
- **Pool connections** with sane limits; a serverless function opening
  unbounded connections will exhaust the database before it exhausts itself.
- **Paginate every list**, cap page size, deterministic sort with tiebreaker.

## Caching

Cache-aside is the default: check cache → miss → load → store with TTL →
return. Invalidate on write (delete the key; don't try to update it in
place from multiple paths). Rules:

- Cache only what's measurably hot or expensive; every cache is a
  consistency liability with a TTL-shaped apology.
- Keys include every dimension the value depends on (tenant, locale,
  version) — a key missing the tenant is a data leak with good hit rates.
- TTLs chosen by staleness tolerance, stated in code; stampede protection
  (locking/jitter) for hot keys expiring under load.
- Never cache per-user authorized data in a shared key. When in doubt,
  don't cache; measure first.

## Errors and Retries

- **One centralized error handler.** Domain errors carry a type/code;
  the handler maps them to status + standard error body. Unexpected
  errors log with context and return a generic 500 — internals never leak.
- Distinguish operational errors (expected: not found, conflict,
  validation) from programmer errors (bugs: crash loudly in logs, alert).
- **Retry only what's retryable:** transient network/5xx/timeout on
  idempotent operations, with exponential backoff + jitter and a cap.
  Never blindly retry non-idempotent writes — use idempotency keys.
- Timeouts on every outbound call. A dependency without a timeout is a
  queue of hung requests waiting for traffic.

## Authn / Authz

- Authenticate in middleware (verify token/session, attach principal),
  authorize per-resource in the service/handler: ownership and role
  checks on *this* resource, every request. Route-level "logged in"
  checks do not stop user A reading user B's data by ID.
- Passwords hashed with a real KDF (argon2/bcrypt); tokens short-lived
  with refresh rotation; secrets from env/secret store, never code.
- Role checks as named permissions (`requirePermission('markets:delete')`)
  rather than scattered role-string comparisons.

## Rate Limiting

Shared store (Redis/gateway) so limits hold across instances; key by
identity for authenticated traffic, IP for anonymous; return `429` with
`Retry-After` and standard headers. Stricter limits on auth and expensive
endpoints. In-memory per-instance limiters are decoration in any
multi-instance deployment.

## Background Jobs

Work that's slow, retryable, or bursty leaves the request path: enqueue
with a payload of IDs (not whole objects), process idempotently (jobs
*will* run twice), with bounded retries, backoff, and a dead-letter path
someone monitors. The request returns after enqueue — `202` where the
client polls, or a status resource/webhook for completion. A job queue
without visibility (depth, failures, age) is a place work goes to be
forgotten.

## Logging and Monitoring

Structured logs (JSON) with request ID, principal, route, status,
latency — and no secrets, tokens, or personal data. Log at boundaries
(request in/out, external calls, job outcomes), not inside loops. Metrics
for rate/errors/duration per route; alerts on error-rate and latency
shifts, not on individual errors. If you can't answer "what happened to
request X?" from logs, observability isn't done.

## Verification Gate

Before shipping backend changes: handlers thin, rules in services, queries
batched and column-explicit; multi-write invariants transactional; cache
keys tenant-safe with stated TTLs; errors centralized with no internal
leakage; authz checked per resource (test cross-user access explicitly);
rate limits on a shared store; jobs idempotent with a dead-letter path;
logs structured and secret-free. Load-test or `EXPLAIN` anything claimed
to be a performance fix.

## Pitfalls

- Business logic in handlers; HTTP concepts leaking into services.
- `await` in a loop over rows (N+1) shipped because test data had 3 rows.
- Caching before measuring; shared cache keys for private data.
- Retrying everything, including validation errors and unsafe writes.
- Authenticated ≠ authorized; ID-guessing across tenants.
- Fire-and-forget jobs with no retries, visibility, or idempotency.

## Deep-dive references

- `references/pattern-catalogue.md`
