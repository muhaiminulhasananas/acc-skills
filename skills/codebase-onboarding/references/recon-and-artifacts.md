# Reconnaissance checklist and artifact templates

Use when: first time opening a project with an AI coding tool, joining a
team/repo, "help me understand this codebase", "generate a CLAUDE.md /
agent-instructions file", "onboard me", "walk me through this repo".

## Phase 1 — Recon (parallel, shallow, evidence-based)

Run these checks in parallel; read selectively only where signals conflict.

1. **Package manifests:** `package.json`, `go.mod`, `Cargo.toml`,
   `pyproject.toml`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`,
   `mix.exs`, `pubspec.yaml`. Note version constraints, not just presence.
2. **Framework fingerprints:** `next.config.*`, `nuxt.config.*`,
   `angular.json`, `vite.config.*`, Django settings module, Flask app
   factory, FastAPI main, Rails `config/`.
3. **Entry points:** `main.*`, `index.*`, `app.*`, `server.*`, `cmd/`,
   `src/main/`. In monorepos, one entry per deployable.
4. **Directory snapshot:** top 2 levels, ignoring `node_modules`, `vendor`,
   `.git`, `dist`, `build`, `__pycache__`, `.next`.
5. **Config/tooling:** `.eslintrc*`, `.prettierrc*`, `tsconfig.json`,
   `Makefile`, `Dockerfile`, `docker-compose*`, `.github/workflows/`,
   `.env.example`, other CI configs. `.env.example` reveals required services
   without touching secrets — never read a real `.env` for onboarding.
6. **Tests:** `tests/`, `test/`, `__tests__/`, `*_test.go`, `*.spec.ts`,
   `*.test.js`, `pytest.ini`, `jest.config.*`, `vitest.config.*`.

Use glob/grep-style search, not reading every file. Verify, don't guess: if
config says one framework but the code uses another, trust the code and note
the discrepancy — that discrepancy is itself onboarding gold.

## Phase 2 — Architecture map

Extract: languages + versions; frameworks/major libraries; databases/ORMs;
build tools/bundlers; CI/CD platform. Classify the shape: monolith,
monorepo, microservices, or serverless; frontend/backend split vs full-stack;
API style REST / GraphQL / gRPC / tRPC. Map key directories to purpose
(e.g. `src/components/` UI, `src/api/` route handlers, `src/lib/` shared
utilities, `src/db/` models+migrations, `scripts/` build/deploy) — skip
directories whose name already says it.

Trace **one request** end to end: where it enters (router/handler/
controller) → validation (middleware/schemas/guards) → business logic
(services/models/use cases) → persistence (ORM/raw queries/repositories) →
response. Pick the most representative flow, name real files at each hop.
Edge case: event-driven systems — trace one message instead, including the
queue/topic and the consumer's idempotency story.

## Phase 3 — Conventions actually in force

- **Naming:** file case (kebab/camel/Pascal/snake), component/class naming,
  test-file naming (`*.test.ts` vs `*.spec.ts` vs `*_test.go`).
- **Code patterns:** error handling (try/catch, Result types, error codes),
  dependency injection vs direct imports, state management, async style
  (callbacks/promises/async-await/channels).
- **Git:** branch naming from recent branches, commit style from recent
  commits, PR workflow (squash/merge/rebase). No commits or shallow clone
  (`--depth 1`) → state "git history unavailable or too shallow to detect
  conventions" rather than inventing them.

Sample, don't census: 5–10 representative files per convention beats a
repo-wide statistic nobody trusts. Flag unknowns explicitly — "could not
determine test runner" beats a confident wrong command.

## Phase 4a — Onboarding guide template

Scannable in ~2 minutes; detail belongs in the code.

```markdown
# Onboarding Guide: <Project>
## Overview            (2–3 sentences: what, for whom)
## Tech Stack          (table: layer | technology | version)
## Architecture        (how components connect; diagram if it earns it)
## Key Entry Points    (API routes, UI pages, DB schema, config — real paths)
## Directory Map       (top-level dir → purpose)
## Request Lifecycle   (the traced request, file by file)
## Conventions         (naming, errors, testing, git)
## Common Tasks        (dev / test / lint / migrate / build — verified commands)
## Where to Look       ("I want to add an endpoint/page/table/test → look at…")
```

Verify every command in Common Tasks against the manifest/Makefile/CI —
ideally by running the harmless ones (`--help`, lint, a single test). A
guide whose first command fails teaches the reader to distrust the rest.

## Phase 4b — Starter agent-instructions file (CLAUDE.md)

If one exists: read it first, enhance it, preserve project-specific
instructions, and call out what was added/changed. Never silently replace.
Keep it under ~100 lines, focused on what changes how code is written:

```markdown
# Project Instructions
## Tech Stack        (detected summary)
## Code Style        (naming + patterns to follow)
## Testing           (run command, test-file convention, coverage command if any)
## Build & Run       (dev / build / lint commands)
## Project Structure (key directory → purpose)
## Conventions       (commit style, PR workflow, error handling — if detectable)
```

## Worked example (shape, not content to copy)

Next.js + Prisma repo → stack table (TypeScript 5.x, Next.js 14.x,
PostgreSQL 16, Prisma 5.x, Jest + Playwright); entry points `src/app/api/`,
`src/app/(dashboard)/`, `prisma/schema.prisma`, `next.config.ts`; tasks
`npm run dev`, `npm test`, `npm run lint`, `npx prisma migrate dev`,
`npm run build`. Replace every cell with detected reality.

Three request shapes, three scopes: "onboard me" → full 4 phases, guide in
conversation + instructions file written; "generate CLAUDE.md" → phases 1–3,
instructions only; "update CLAUDE.md" → read existing, phases 1–3, merge with
additions marked.

## Anti-patterns

Instructions file over 100 lines · listing every dependency (only ones that
shape how you write code) · explaining obvious directory names · copying the
README (the guide adds structural insight the README lacks) · presenting
detected-but-unverified commands as fact · onboarding a monorepo as if it
were one app (map workspaces, then onboard the requested one deeply).

Verification gate: every path named exists · every command sourced from
manifest/CI or actually run · unknowns flagged, not guessed · existing
instructions preserved with changes called out · guide readable in 2 minutes.
