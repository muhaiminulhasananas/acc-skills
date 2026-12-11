---
name: scaffolding
description: "Use when starting a Node.js backend run, before any route is written: pick Express vs Fastify vs Vercel serverless, lay out the layered project tree, set up TypeScript, environment config, and package scripts."
---

# Scaffolding (Node.js Backend Patterns, Phase 1)

Your job: decide the shape of the service and create the skeleton. You write no routes, no auth, and no tests. You return a decision and a tree the later phases build on.

## What you receive

The task as asked, plus any context the orchestrator has (the project, its existing code, the user's stack: Vercel + Supabase, Stripe for payments).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the project name and the backend question first. The user's own records outrank a web guess — if ShopExample's model or an existing service layout is already recorded, reuse it and narrow the work to only what is still undecided.
- Read the existing code with `muse.read` when the task extends a service that already exists. Never scaffold a second service next to one that already does the job.

### 2. Pick the framework — decide with this table, then record the reason

| Choice | Pick when | Do not pick when |
|---|---|---|
| Fastify | New service, JSON APIs, validation and speed matter, schema-first routes wanted | The team or existing code is Express-only |
| Express | Existing Express code, a library that only ships Express middleware, the user asked for Express | A brand-new high-throughput JSON API with no legacy constraint |
| Vercel serverless functions | the user's ShopExample API or any small API deployed on Vercel, per-request scaling wanted, no long-lived connections | WebSockets, background jobs, or persistent connections are required |

- Default for the user's new services: Fastify on Vercel, Supabase (Postgres) for data. Say so in the return when the default applies, and say why when it does not.
- If the task needs WebSockets or background jobs, record that Vercel serverless is excluded and name the alternative (a long-running Node service or a queue worker) instead of silently picking serverless.

### 3. Lay out the layered tree

Write this tree (omit layers the task does not need, and say which were omitted):

```
src/
├── routes/        # Route definitions only — no business logic here
├── controllers/   # HTTP in/out: parse req, call service, send res
├── services/      # Business logic: rules, orchestration, transactions
├── repositories/  # Data access only: SQL / Supabase calls, no rules
├── middleware/    # Auth, validation, rate limit, logging, error handler
├── utils/         # errors.ts, response.ts, logger.ts, cache.ts
├── config/        # env parsing, db pool, redis client
└── types/         # Shared TypeScript types and Zod schemas
```

Rules for the tree: a controller never imports a repository; a service never reads `req` or writes `res`; a repository never throws an HTTP status — it returns `null` and the service throws `NotFoundError`. A file that breaks a layer rule is a defect, not a shortcut.

### 4. Set up TypeScript and config

- `tsconfig.json` with `"strict": true`, `"module": "NodeNext"`, `"moduleResolution": "NodeNext"`, `"outDir": "dist"`.
- `package.json` scripts, minimum: `dev` (tsx watch or ts-node-dev), `build` (`tsc`), `start` (`node dist/index.js`), `test` (Vitest).
- `src/config/env.ts`: parse every variable with Zod (`PORT`, `DATABASE_URL`, `JWT_SECRET`, `REFRESH_TOKEN_SECRET`, `REDIS_URL` when used). The process exits with a named error at boot when a required variable is missing — never halfway through the first request.
- `.env.example` listing every variable with an empty value. `.env` itself is gitignored and never committed, never pasted in chat.

### 5. Record the deployment target

- Vercel: note the entry point (`api/index.ts` or a Fastify serverless adapter) and that environment variables are set in the Vercel dashboard, never in code.
- Long-running service: note the process manager, the port, and the graceful-shutdown hook phase 5 will verify.

## Verification gate

Before returning, confirm: (a) the framework choice is recorded with one reason; (b) the tree exists on disk or is specified file by file; (c) `npx tsc --noEmit` passes on the skeleton, or the failure is named with the exact error. A skeleton that does not type-check is not handed to phase 2.

## Return contract

Return to the orchestrator:

- `framework:` Express / Fastify / Vercel serverless, with one reason.
- `tree:` the file tree created, with omitted layers named.
- `config:` env variables required, and where each secret lives (Vercel dashboard / local `.env`).
- `typecheck:` `npx tsc --noEmit` result, quoted.
- `open_questions:` anything the task left undecided (for example WebSocket need, background jobs).
