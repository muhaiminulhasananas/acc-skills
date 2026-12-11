---
name: errors-data
description: "Use when writing or fixing Node.js error handling and data access: typed error classes, the global error handler, the async wrapper, PostgreSQL/Supabase repositories, transactions, and Redis caching."
---

# Errors & Data (Node.js Backend Patterns, Phase 3)

Your job: make failure predictable and data access safe. You write the error taxonomy, the global handler, the repository layer, transactions, and caching. You write no routes and no auth rules.

## What you receive

The scaffolding return and the routing return (routes, schemas, service surface the routes expect).

## Steps

### 1. Write the error taxonomy — one file, `src/utils/errors.ts`

```
AppError (message, statusCode, isOperational)
├── ValidationError      400, carries `errors: [{ field, message }]`
├── UnauthorizedError    401
├── ForbiddenError       403
├── NotFoundError        404
└── ConflictError        409
```

- Every error a service throws is one of these. A service never throws a bare `Error` with a status hidden inside a string, and never returns an HTTP response itself.
- `isOperational = false` marks programmer errors (a null dereference, a failed assertion). Those crash the process after logging — they are never sent to the client as a 500 with details.

### 2. Write the global error handler — the only place errors become HTTP

- Signature `(err, req, res, next)`, registered last in the middleware chain.
- `AppError` → `res.status(err.statusCode).json({ status: "error", message, errors? })`.
- Anything else → log the full error server-side, then `500 { status: "error", message: "Internal server error" }` in production. In development only, the message may carry the real error text. A stack trace or database error text reaching a client in production is a P0 defect.
- Wrap every Express async handler with `asyncHandler(fn)` — `Promise.resolve(fn(req, res, next)).catch(next)`. Fastify handlers are async by design and need no wrapper; verify that claim in the code rather than assuming it.

### 3. Write the repository layer — data access only

- One repository per table/collection. Methods: `create`, `findById`, `findByEmail` (or the lookup the service needs), `update`, `delete`. Parameterised queries only (`$1, $2` with `pg`) — string-built SQL is forbidden.
- **Column allowlist on update.** The original wshobson code built `SET ${field} = ...` from raw `Object.keys(updates)` — any key a caller passed became a column name, which is an injection hole. Fix it: the repository keeps a fixed `ALLOWED_COLUMNS` list and rejects any key outside it before the query is built. See `references/patterns.md`.
- Repositories return `null` for "not found". They never throw `NotFoundError` — the service decides what "not found" means for the request.
- Supabase: use the Supabase JS client with Row Level Security on, and the service-role key only on the server, from env, never in client-side code.

### 4. Transactions for multi-table writes

- Any service method that writes to more than one table (for example ShopExample: create order + insert order items + decrement stock) runs inside one transaction: `BEGIN`, work, `COMMIT`, `ROLLBACK` on error, `client.release()` in `finally`. A missing `release()` leaks pool connections until the service stops responding — check for it in review.
- Never run a transaction across two different database connections. One client, one transaction.

### 5. Connection pool and caching

- `pg` Pool: `max: 20`, `idleTimeoutMillis: 30000`, `connectionTimeoutMillis: 2000`. `pool.on("error")` logs and exits — a dead pool must not serve half-broken requests.
- Redis `CacheService` with `get` / `set(ttl)` / `delete` / `invalidatePattern`. Cache keys are namespaced (`orders:user:<id>`). Cache invalidation happens in the same service method that writes the data — never in a controller, never "later".
- Graceful shutdown closes the pool and Redis client. Phase 5 verifies the shutdown path actually runs.

## Verification gate

Before returning, confirm: (a) `npx tsc --noEmit` passes; (b) the error handler is hit by a forced error and returns the typed body (run it, quote the body); (c) a bad production-mode error returns no stack trace; (d) every `update` path passes the column allowlist; (e) every multi-table write is inside a transaction with `release()` in `finally`. Any gate that fails is named, not skipped.

## Return contract

Return to the orchestrator:

- `errors:` the error classes added, with status codes.
- `handler_checks:` forced-error test results (status + body shape), production and dev.
- `repositories:` one line per repository (table, methods, allowlist columns).
- `transactions:` each multi-table write and its transaction boundaries.
- `typecheck:` `npx tsc --noEmit` result, quoted.
- `gaps:` data or error paths still uncovered, with the reason.
