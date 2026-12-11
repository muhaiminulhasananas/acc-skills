---
name: fastapi-templates-deploy
description: "Phase 5 of fastapi-templates — environment secrets, CORS and security hardening, deployment config and the go-live checklist. Use when preparing a FastAPI project for deployment."
---

# Phase 5 — Deploy

Make the tested project safe to put on the internet, and hand over a
deployment the user can run — or a checklist they can approve.

## Budget

- One deployment config set (Vercel, or VPS/container, or local-only
  hardening — per the Phase 1 scope). No parallel deploy attempts.
- Nothing in this phase deploys, pushes, or sends anything without the
  user's explicit approval. Writing config files is fine; running a deploy
  is not.

## Inputs

- Phase 1 scope (deploy target), Phase 4 handoff (all gates green — if any
  gate failed, stop and say so; do not deploy a failing project).
- `muse.skill_search` for `deploy-to-vercel` when the target is Vercel —
  follow that skill for the Vercel specifics instead of guessing them.

## Method

1. **Secrets.** Confirm `.env` is git-ignored and `.env.example` lists
   only variable names. `SECRET_KEY` must be a long random value set in the
   hosting environment, never in the repo. For Supabase: the database URL
   comes from the Supabase dashboard connection string, pasted by the user
   into their own environment — never in chat, never in a file the agent
   writes. If the user has not supplied it, the checklist says so and the
   deploy is "not ready", not faked.
2. **CORS.** `CORS_ORIGINS` is an explicit allow-list of the real frontend
   origins (for example the Vercel frontend URL). Never `["*"]` with
   credentials. Record the origins in the handoff.
3. **Hardening checklist** — verify each item on the real files, not from
   memory:
   - [ ] `SECRET_KEY` set in the hosting environment, not in code
   - [ ] `DEBUG` / `echo=True` off in production settings
   - [ ] Global error handler returns a generic 500, no tracebacks
   - [ ] Auth on every route except the listed public ones
   - [ ] Pagination limit capped (max 100)
   - [ ] Rate limiting noted (middleware or gateway — state which, or
         record it as a known gap)
   - [ ] `/health` endpoint present for the host's health checks
   - [ ] OpenAPI docs (`/docs`) restricted or accepted as public — record
         the decision
   - [ ] Dependencies pinned (or a lockfile) so the deploy is reproducible
   - [ ] Database migrations strategy stated (Alembic, or "create_all for
         prototype only — Alembic before real users")
4. **Deployment config.**
   - Vercel: `vercel.json` with the Python runtime and the ASGI entrypoint,
     plus a note that long-lived connections and background workers do not
     fit serverless — background tasks stay short or move to a queue.
     Long-running WebSockets are out of scope for Vercel serverless; say so.
   - VPS/container: `Dockerfile` (python slim, non-root user, `uvicorn`
     with `--workers` only behind a process manager note) and a
     `docker-compose.yml` if Postgres runs beside it locally.
   - Local-only: no config files; the checklist plus run instructions.
5. **Go-live checklist** — a short ordered list the user can follow:
   set env vars → run migrations → boot → hit `/health` → smoke the login
   route → check logs. Each step states how to confirm it worked.
6. If the user approved a deploy in this run: run it, capture the URL and
   the deploy log result, and verify `/health` on the live URL. If not
   approved: deliver the config + checklist and stop — do not deploy.

## Return schema (handoff to the orchestrator)

```markdown
## Deploy — <project name>
- Target: <Vercel | VPS/container | local-only>
- Secrets: <confirmed git-ignored + env-only, or "BLOCKED: <missing value>">
- CORS origins: <explicit list>
- Hardening: <each item PASS / GAP with a note>
- Config files: <list>
- Deployed: <yes — live URL + /health check | no — awaiting approval>
- Go-live checklist: <ordered steps with confirmation for each>
```

## Rules that never bend

- Never deploy, push, or send anything without explicit user approval.
- Never write a real secret, password, token, or database URL into any file.
- Never mark the project "ready for production" while a hardening item is
  a GAP — list the gap and what closes it.
- Never claim a live URL works unless `/health` was actually fetched from it.
- If Phase 4 had any failing gate, this phase writes the checklist only and
  says plainly: not deployable yet.
