---
name: nodejs-backend-patterns
description: "Use when building or fixing a Node.js backend with Express or Fastify — a new REST API, route, middleware, error handler, JWT auth flow, database layer, or test suite — or when reviewing backend code for structure, security, or test coverage. Use when the user asks for a production-ready Node service, a layered controller-service-repository layout, or a Vercel + Supabase API. Do NOT use for frontend work, for Next.js App Router route handlers that need Next.js-specific patterns, or for Python/FastAPI backends."
---

# Node.js Backend Patterns (Muse)

Build production-ready Node.js backends the deterministic way: scaffold once, route and validate in the open, fail with typed errors, authenticate with short-lived tokens, and prove it all with tests that run before anything is declared done.

This skill replaces the flat wshobson/agents original (one short SKILL.md plus two reference dumps, no phases, no verification, no deployment target) with a phased, verified workflow grounded in Muse's real tools and in the user's stack: TypeScript, Vercel for hosting, Supabase (Postgres) for data, Stripe for payments.

## When to use

- Building a new REST API, microservice, or GraphQL server in Node.js (Express or Fastify).
- Adding or fixing routes, middleware, validation, error handling, auth, or a database layer.
- Reviewing backend code for structure, security holes, or missing tests.
- Setting up the backend for ShopExample (orders, shops, riders, delivery tiers) or any other the user project.
- Choosing between Express, Fastify, and Vercel serverless functions for a new service.

## When NOT to use

- Frontend work (React, Next.js pages, UI components) — use the frontend skill for that job.
- Next.js App Router route handlers — those follow Next.js conventions, not Express/Fastify ones.
- Python/FastAPI backends — use the FastAPI skill.
- A one-line "what does this middleware do?" question — answer directly, no phases.
- Generic JavaScript testing setup (Jest/Vitest config, mocking patterns beyond backend tests) — use the javascript-testing-patterns skill; this skill's phase 5 covers only backend-specific testing (supertest routes, transaction tests, health and shutdown).
- Deploying or configuring a live production service without the user's explicit approval — this skill writes code and tests; it never deploys, never sends mail or messages, and never touches a live database on its own.

## Effort tiers — scale to the task

| Tier | When | Phases run |
|---|---|---|
| quick | One endpoint, one middleware, one bug fix in existing code | 2 (routing-middleware) or 3 (errors-data) or 4 (auth-security) only — the single phase that owns the job, then the verify gate inside that phase |
| standard | A new service, a new resource (CRUD + auth + tests), a review | All 5 phases in order |
| deep | A full backend for a real product (ShopExample API), or a security-critical review | All 5 phases + a second pass of phase 5 with a fresh read of the code |

Never run all 5 phases for a one-endpoint fix. Never present a quick-tier fix as a verified service.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scaffolding | `skills/scaffolding/SKILL.md` | Pick Express vs Fastify vs Vercel serverless; lay out the layered tree; TypeScript, env config, package scripts |
| 2. Routing & middleware | `skills/routing-middleware/SKILL.md` | Routes, middleware order, Zod validation, rate limiting, structured logging |
| 3. Errors & data | `skills/errors-data/SKILL.md` | Typed error classes, global handler, async wrapper, pg/Supabase access, transactions, caching |
| 4. Auth & security | `skills/auth-security/SKILL.md` | JWT access + refresh, bcrypt, RBAC, helmet/CORS, secret discipline |
| 5. Testing & verify | `skills/testing-verify/SKILL.md` | Unit, integration, E2E tests; health checks; graceful shutdown; final verification gate |

## Worked examples

**Example 1 — standard tier.** the user: "Build the ShopExample orders API: create an order, list my orders, cancel an order." Scaffolding picks Fastify + Supabase (Vercel deploy), lays out `src/routes`, `src/services`, `src/repositories`. Routing writes the three routes with Zod schemas (order items, delivery tier quick/express, shop radius). Errors-data adds `NotFoundError`/`ValidationError`, a pg transaction that creates the order, decrements stock, and rolls back on failure. Auth-security adds JWT auth plus a rider/customer role check. Testing writes Vitest + supertest integration tests against a test database and runs them — green before the report.

**Example 2 — quick tier.** the user: "My Express error handler leaks stack traces in production." Only phase 3 runs: it reads the handler, replaces the leak with a production-safe generic message, adds a regression test that asserts the 500 body contains no `stack` field, runs the test, and reports the one-file diff.

## Rules that never bend

- **No secret ever appears in code, chat, or a skill file.** Secrets live in environment variables (Vercel dashboard or `.env` locally, never committed). A JWT secret, DB password, or API key written into source is a P0 defect — stop and fix it before anything else.
- **Validate at the boundary, trust nothing inside.** Every request body, query string, and route param passes a Zod schema (or a Fastify JSON schema) before any service code sees it.
- **Every async route handler is wrapped.** An unhandled promise rejection crashes the process or hangs the request. Use the `asyncHandler` wrapper (Express) or Fastify's built-in async handling — never a bare `try/catch` repeated in every controller.
- **Errors are typed, never strings.** Controllers throw `AppError` subclasses with a status code. The global handler is the only place that turns an error into an HTTP response. No `res.status(500).json({ error: err.message })` scattered through services.
- **Database writes that touch more than one table run in one transaction.** Partial writes are data corruption. `BEGIN` / `COMMIT` / `ROLLBACK` with `client.release()` in `finally`.
- **Never claim a test passed unless it ran.** Run `npm test` (or the project's test script) and quote the result. A test file that was written but never executed is unproven.
- **Never deploy, never send, never touch live data without explicit approval.** This skill produces code and tests. Deployment, emails, messages, and production database changes need the user's explicit go-ahead each time.
- **Bengali for study and exam work; English for code.** Code, identifiers, and comments stay in English. Explanations for the user's HSC work are in Bengali; backend explanations follow the language the user used for the request.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; brief = sub-skill file + full task context.
- `muse.read` / `muse.write` / `muse.edit` — read and write the backend source in `~/workspace/`.
- `muse.exec` — run `npm install`, `npm test`, `npx tsc --noEmit`, `npm run build`. Never run a command that deletes data or touches a live database.
- `muse.memory_search` — check what is already known about the project (ShopExample model, Vercel + Supabase stack) before deciding architecture.
- `browser.search` / `browser.open` — check current Express/Fastify/Supabase docs when a version question arises; copy URLs verbatim from tool results.
- `vercel` connector — deploy only after the user approves; read its connector doc first.
- `references/patterns.md` — the condensed corrected pattern reference every phase reads (allowlisted updates, `roles` in the JWT payload, Zod `.issues`, explicit CORS origins).

## Return contract

Every run returns, in this order: (1) what was built or changed, file by file; (2) the framework and layering decision and why; (3) the test command run and its exact result (pass/fail counts); (4) the security checklist result (secrets, CORS, auth, validation); (5) what was NOT checked or NOT done. If a phase was skipped (quick tier), say which and why.
