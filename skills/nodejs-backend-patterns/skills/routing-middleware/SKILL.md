---
name: routing-middleware
description: "Use when writing or fixing Node.js routes and middleware: route definitions, middleware order, Zod request validation, rate limiting, and structured request logging in Express or Fastify."
---

# Routing & Middleware (Node.js Backend Patterns, Phase 2)

Your job: write the routes and the middleware chain. You write no business logic, no auth rules, and no database code. A route handler parses the request, calls one service method, and returns one response.

## What you receive

The scaffolding return (framework, tree, config) plus the task: which resources and endpoints are needed.

## Steps

### 1. Define routes with schemas first

- Every route gets a Zod schema (Express) or a Fastify JSON schema covering `body`, `query`, and `params` before the handler is written. A route without a schema is incomplete.
- REST conventions, fixed: collection `GET /orders`, single `GET /orders/:id`, create `POST /orders` (201 + created resource), full replace `PUT /orders/:id`, partial `PATCH /orders/:id`, delete `DELETE /orders/:id` (204, empty body). Pagination is `?page=` + `?limit=` with a cap of 100; the response carries `pagination: { page, limit, total, pages }`.
- Route files contain routing only. No SQL, no bcrypt, no JWT verification inside a route file.

### 2. Order the middleware chain — this order is fixed

Express `app.use` order, top to bottom:

1. `helmet()` — security headers.
2. CORS with an explicit origin list from env — never `origin: "*"` in production, never `origin: true`.
3. `compression()`.
4. `express.json({ limit: "10mb" })` + `express.urlencoded({ extended: true })`.
5. Request logger (structured, Pino) — logs method, path, status, duration in ms. Never `console.log` per request.
6. Rate limiters (global limiter, then a stricter one on auth routes).
7. Routes.
8. 404 handler (throws `NotFoundError`).
9. Global error handler — last, always.

Fastify: register `@fastify/helmet`, `@fastify/cors` (explicit origin), `@fastify/compress` in the same order, then routes with schemas; Fastify's built-in error handling is configured with `setErrorHandler` once, at the end.

### 3. Write the validation middleware

- One `validate(schema)` middleware that parses `{ body, query, params }` with `schema.parseAsync`. On failure, throw `ValidationError` with the field list from `error.issues` (Zod's `issues` array — the old `.errors` property is deprecated and must not be used).
- Field errors carry `{ field: "items.0.quantity", message: "..." }` — a path the client can map to a form field, never a bare string.
- Never validate by hand in a controller (`if (!req.body.name) return res.status(400)...`). Hand-rolled checks drift; the schema is the single source of truth.

### 4. Add rate limiting

- Global limiter: 100 requests per 15 minutes per IP, Redis-backed store when Redis is configured, in-memory store only for local dev.
- Auth limiter: 5 attempts per 15 minutes per IP on login/refresh routes, `skipSuccessfulRequests: true`.
- Return `429` with `Retry-After` and a plain message. A limiter that returns HTML or a stack trace is a defect.

### 5. Log with structure, never with `console.log`

- Pino logger, JSON in production, `pino-pretty` only in local dev. Each request log line carries method, URL, status, duration, and request id. No passwords, tokens, or full request bodies in logs — ever.

## Verification gate

Before returning, confirm: (a) every route has a schema; (b) the middleware order matches the fixed list above; (c) `npx tsc --noEmit` passes; (d) one smoke request per route returns the expected status (200/201/400 for a bad body/404 for an unknown id) — run it with `curl` or a one-off script and quote the statuses. A route that was never hit with a request is unproven.

## Return contract

Return to the orchestrator:

- `routes:` method + path + schema file for each route.
- `middleware_order:` the chain as built, in order.
- `smoke_results:` each route hit, with the status code observed.
- `typecheck:` `npx tsc --noEmit` result, quoted.
- `gaps:` routes or middleware the task asked for that are still missing, with the reason.
