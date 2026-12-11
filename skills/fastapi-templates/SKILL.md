---
name: fastapi-templates
description: "Use when starting a new FastAPI backend, adding a structured API to an existing project, or turning prototype endpoints into a production-ready service — async SQLAlchemy 2.0, dependency injection, JWT auth with Argon2 hashing, global error handling, pagination, pytest tests, and Vercel deployment. Do NOT use for a single throwaway endpoint, a frontend-only task, or an Android app."
---

# FastAPI Templates (Muse)

Turn a backend idea into a production-ready FastAPI project: scaffolded, typed,
tested, and deployable — one phase at a time, one dedicated agent per phase,
with verification gates that stop a broken template from being delivered.

This skill is Muse-native. It does not run Claude Code commands, lifecycle
hooks, or slash commands. It works with Muse's real tools: `subagent.spawn`
for phase dispatch, `muse.read` / `muse.write` / `muse.exec` for files and
commands, `browser.search` / `browser.open` for checking current FastAPI,
SQLAlchemy and Pydantic versions, and artifact tools for the final report.

## When to use

- Starting a new FastAPI backend from scratch (for example the ShopExample API:
  shops, orders, riders, deliveries).
- Adding a structured API to an existing project instead of a single-file prototype.
- Turning prototype endpoints into a layered service (routers → services →
  repositories → database).
- Setting up auth, error handling, pagination, background tasks, or tests on a
  FastAPI app that has none.
- Preparing a FastAPI service for deployment (Vercel serverless, a VPS, or a
  container) with Supabase Postgres as the database.

## When NOT to use

- A single throwaway endpoint or a 30-line script — write it directly, no template.
- A frontend-only task — use the frontend skill set instead.
- An Android/Kotlin task (ExampleApp) — FastAPI is a Python backend, not an app.
- A live price, availability, or account check — check the live source directly.

## Effort tiers — scale to the job

| Tier | When | Phases run | Verification |
|---|---|---|---|
| quick | One endpoint or a tiny CRUD resource on an existing app | scope → patterns (scaffold skipped) | Smoke test only: app imports, endpoint answers |
| standard | The default: a new service or a new resource set | All 5 phases | Full gates: import, test suite, lint/typecheck, boot check |
| full | A service that will go to production / real users | All 5 phases + deploy hardening | Full gates + deploy checklist signed off in the report |

Never run the full tier on a quick question. Never present a quick tier as
production-ready.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait for
the previous handoff. A subagent's "success" report is never evidence on its
own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Decide tier, template shape, database, auth, deploy target; record the decisions |
| 2. Scaffold | `skills/scaffold/SKILL.md` | Write the project tree, settings, database wiring, app factory, health endpoint |
| 3. Patterns | `skills/patterns/SKILL.md` | Implement routers, services, repositories, auth, error handling, pagination, background tasks |
| 4. Testing | `skills/testing/SKILL.md` | Test suite, fixtures, lint/typecheck, boot check — every gate must pass |
| 5. Deploy | `skills/deploy/SKILL.md` | Environment secrets, CORS, hardening, deployment config, go-live checklist |

## Inputs the orchestrator must collect before Phase 1

- Project name and where it lives (`~/workspace/<name>/`, or an existing repo path).
- What the API does, in one or two sentences (resources, who calls it).
- Database: Supabase Postgres (default for the user), SQLite for local-only, or none yet.
- Auth: JWT with login (default), API key, or none.
- Deploy target: Vercel serverless (default for the user), VPS/container, or local-only.
- Tier: quick / standard / full (default standard).

If the user did not say, ask once, briefly — then proceed with the defaults
above. Never block the whole job on one unanswered question.

## Rules that never bend

- **Secrets live in environment variables, never in code.** No real secret,
  password, token, or database URL in any file, chat message, or skill file.
  `.env` is git-ignored from the first commit; `.env.example` carries only
  placeholder names. Never ask the user to paste a secret in chat.
- **Never claim what wasn't run.** A template is "working" only after the
  import check, the test suite, and the boot check actually ran and passed.
  Report the exact command and its result for each gate.
- **Async all the way down.** Async route handlers, async SQLAlchemy 2.0
  (`AsyncSession`, `asyncpg`), async tests. Never call a blocking sync
  function inside an async handler without `anyio.to_thread.run_sync`.
- **No sync/async mix-ups.** `Depends(get_db)` yields an `AsyncSession`;
  never use the sync `Session` in the same codebase.
- **Errors never leak internals.** Handlers return a fixed, safe message;
  exception text, stack traces, and password hashes never reach the client.
- **Versioned API.** All routes live under `/api/v1` (or the next version),
  never at the root.
- **Approval before any outward action.** Deploying, pushing to GitHub, or
  sending anything to a service needs the user's explicit approval first.
  Building files locally needs none.
- **Token discipline.** Fixed budgets per phase (see each sub-skill). If a
  phase cannot finish inside its budget, stop, report what is done and what
  is missing, and ask — never retry endlessly or pad the work.
- **Explain in the user's language.** the user works in Bengali for study/exam
  work; code, identifiers and file names stay in English, explanations follow
  the language he is using in the chat.

## Reference material

- `references/project-template.md` — the full template: file tree, settings,
  database wiring, app factory, auth, repository/service/endpoint patterns,
  error handling, pagination, and the test setup. Phases read it; they do not
  re-derive the template from memory.
- `improvements.md` — what this skill does better than the GitHub original,
  and the audit history.

## Worked examples

**Example 1 — standard tier, ShopExample orders API.** User: "Build the FastAPI backend for
ShopExample orders." Scope picks standard tier, Supabase Postgres, JWT auth,
Vercel target, resources `shops`, `orders`, `riders`. Scaffold writes the
tree under `~/workspace/shop-example-api/` with settings, async database wiring,
and a `/health` endpoint. Patterns implements the orders CRUD with the
repository/service/router layers, JWT login, a global error handler, and
cursor pagination. Testing writes pytest + httpx fixtures, runs the suite
(12 tests pass), runs `ruff` and `mypy`, and boots the app with uvicorn to
confirm `/health` answers. Deploy writes `.env.example`, Vercel config,
a CORS allow-list, and the go-live checklist. The report lists every gate
with its command and result — nothing claimed that wasn't run.

**Example 2 — quick tier, one endpoint on an existing app.** User: "Add a
`GET /api/v1/shops/nearby?lat=..&lng=..` endpoint to my ShopExample API."
Scope picks quick tier (the app already exists) and records one resource
slice, no scaffold. Patterns adds the router + service query with a
distance filter and a capped `limit`, reusing the existing repository.
Testing runs the smoke check only: the app imports, the route appears in
the route list, and a test call returns 200 with shops inside the radius
and 422 for a missing coordinate. The report says plainly this was a quick
tier — no full test suite, no deploy step — so nobody mistakes it for a
production review.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.write` / `muse.edit` / `muse.exec` — scaffold files,
  run `python -m compileall`, `pytest`, `ruff`, `mypy`, `uvicorn`.
- `browser.search` / `browser.open` — check current FastAPI / SQLAlchemy /
  Pydantic versions when the template's pinned versions look stale; copy
  URLs verbatim, never guess them.
- `muse.skill_search` — find the deploy skill (`deploy-to-vercel`) when the
  deploy phase needs Vercel specifics.
- Artifact tools — write the final handover (tree, gates, how to run) as a
  document when the user asked for a file.
