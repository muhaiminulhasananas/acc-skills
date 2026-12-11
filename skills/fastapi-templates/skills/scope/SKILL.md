---
name: fastapi-templates-scope
description: "Phase 1 of fastapi-templates — decide tier, template shape, database, auth and deploy target, and record the decisions before any file is written. Use when starting a fastapi-templates run."
---

# Phase 1 — Scope

Decide what gets built before any file is written. A wrong scope decision
costs more than every later phase combined; this phase is cheap, so spend
the effort here.

## Budget

- At most 1 round of clarifying questions. If the user does not answer,
  proceed with the defaults below and record that they are defaults.
- No web research unless the user named a library or version you do not
  recognise — then one `browser.search` to check it exists and is current.

## Inputs (from the orchestrator brief)

- Project name and target directory.
- What the API does (resources, who calls it).
- Database, auth, deploy target, tier — or "use defaults".

## Defaults (the user's stack)

| Decision | Default | Why |
|---|---|---|
| Tier | standard | A new service or resource set |
| Database | Supabase Postgres (`postgresql+asyncpg`) | the user's stack is Vercel + Supabase |
| Auth | JWT login (OAuth2 password flow, Argon2 hashes) | Fits a mobile/web client |
| Deploy target | Vercel serverless | the user's preferred host |
| Python | 3.12+ | `X \| Y` unions, `asyncio` improvements |
| ORM | SQLAlchemy 2.0 async | Async all the way down |
| Validation | Pydantic v2 + `pydantic-settings` | Settings from environment |
| Tests | pytest + pytest-asyncio + httpx ASGI transport | No live server needed |

## Decisions to record

1. **Tier** — quick / standard / full. Quick skips the scaffold phase
   (the app already exists) and runs only a smoke test.
2. **Template shape** — minimal (single resource, flat layout) or full
   (layered: api / core / models / schemas / services / repositories).
   Minimal only when the API has one resource and no auth.
3. **Resources** — the nouns of the API (for example `shops`, `orders`,
   `riders`). Each resource gets a router, schemas, service, repository,
   model, and tests. More than 6 resources: split the job and say so.
4. **Database** — Supabase Postgres / local Postgres / SQLite (local-only
   or tests) / none (no persistence yet). If Supabase: the connection string
   comes from the user's environment, never pasted in chat and never written
   into a file — `.env.example` carries only the variable name.
5. **Auth** — JWT / API key / none. JWT means a `users` resource plus a
   login route; API key means one key checked per request; none means every
   route is public — flag that explicitly in the report.
6. **Background work** — does anything run after the response (notifications,
   receipts, emails)? If yes, FastAPI `BackgroundTasks` for quick tier,
   a task queue note for full tier.
7. **Deploy target** — Vercel / VPS or container / local-only. Vercel means
   the deploy phase writes `vercel.json` + an ASGI entrypoint note;
   local-only means the deploy phase is a hardening checklist only.

## Method

1. Read the orchestrator brief. Fill in every decision from it; mark each
   one "given" or "default".
2. If a decision is missing and changes the shape (database, auth, deploy
   target), ask once, briefly, listing the default you will use if there is
   no reply. Then proceed.
3. Check `muse.memory_search` for the project if it is an existing one
   (ShopExample, ExampleApp backend) — the user's own records outrank a
   web guess about what the API should do.
4. Write the scope record to `<project-dir>/SCOPE.md` (or, for a quick tier
   on an existing app, to the phase handoff only) — see the return schema.
5. Stop. Do not write application code in this phase.

## Return schema (handoff to the orchestrator)

```markdown
## Scope — <project name>
- Tier: <quick|standard|full> (given|default)
- Template shape: <minimal|full>
- Resources: <list, each with its key fields>
- Database: <choice + connection source>
- Auth: <choice>
- Background work: <yes/no + what>
- Deploy target: <choice>
- Target directory: <path>
- Open questions: <none | list>
- Scope file: <path to SCOPE.md>
```

## Rules that never bend

- Never invent a resource the user did not name or that the brief does not imply.
- Never put a real secret, password, token, or database URL in the scope
  record or the handoff.
- Never claim a decision the user made when it was a default — label it.
- If the brief is too vague to scope (no idea what the API does at all),
  ask one question and stop — do not guess the whole product.
