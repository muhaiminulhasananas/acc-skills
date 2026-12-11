---
name: fullstack-dev-skills
description: "Use when the user asks to build a web app end to end or a full-stack feature spanning frontend and backend, build a REST API with its UI, wire a frontend to a database, create CRUD operations with forms, or choose a full-stack architecture (monolith vs microservices, REST vs GraphQL, database choice). Covers scoping and stack choice, three-perspective design (frontend, backend, security), API and data implementation, UI implementation, end-to-end wiring and deployment on Vercel plus Supabase, and verified handoff with tests and a security audit. Do NOT use for a frontend-only change, a backend-only script, an Android-only change, or a single quick fact — use the narrower skill or answer directly instead."
---

# Fullstack Dev Skills (Muse)

Build a web app end to end — frontend, backend, and data — in one checked run, with security enforced at every layer instead of bolted on at the end.

The spine is Jeffallan's `fullstack-guardian` skill (read in full from `jeffallan/claude-skills`, 2026-11-16): its three-perspective workflow (Frontend / Backend / Security), its security checklist, its design template, its API standards, its architecture-decision matrices, and its backend, frontend, integration, error-handling, and deliverables references. This version keeps that spine and adds what the original lacks: a deterministic run contract with fixed budgets and verification gates, effort tiers so a one-form change never pays for a whole-app run, Muse-native dispatch and tools, the user's stack defaults (Vercel + Supabase), and a verify phase that blocks handoff until tests pass and the security checklist is ticked or explicitly waived.

## When to use

- The user asks to build a web app end to end (example: a ShopExample ordering page with its API and database).
- A feature spans frontend and backend (example: a shop dashboard that lists orders from the database).
- An API needs its UI, or a UI needs its API and data flow.
- The user asks which stack, monolith or microservices, REST or GraphQL, or which database to use for a web app.

## When NOT to use

- Frontend-only work (a component, styling, a static page) — use `frontend-design` or `webapp-testing`.
- Backend-only work (a script, a migration, a query) — use the matching backend skill or answer directly.
- API-only design with no UI and no data flow — use `api-designer`; architecture-only questions with no build — use `architecture-designer`.
- Android-only work (ExampleApp UI in Kotlin) — this skill covers the web app and any API the Android app consumes, never the Kotlin UI itself.
- A single quick fact or a live price, stock, or availability check — answer with a search or check the live source directly.

## Effort tiers — scale to the job

Read `references/run-contract.md` for the full contract. The tiers:

| Tier | When | Phases run | Design doc | Verification |
|---|---|---|---|---|
| quick | One endpoint plus its UI, or one CRUD form | design (short form), backend, frontend, verify (light) | One-paragraph design in the reply | Typecheck + one happy-path test + security checklist |
| standard | One feature end to end (the default) | All 6 phases | `specs/{feature}_design.md` | Full verify phase: unit + integration tests, security audit, deliverables checklist |
| deep | A whole app, or a multi-service change | All 6 phases, with scoping split into 2 agents (stack decision + scope) | Design doc plus architecture-decision record | Full verify phase plus a critic read of the design before build starts |

Never run a deep tier on a quick job. Never present a quick tier as a fully verified build.

## Phases — one subagent per phase

Every phase reads `references/run-contract.md` and `references/stack-defaults.md` and follows them exactly. Every agent brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Memory check first, acceptance criteria in EARS form, stack decision from the decision matrices, effort tier, scope boundary |
| 2. Design | `skills/design/SKILL.md` | Three-perspective design doc (Frontend / Backend / Security), API contract, data model, security checkpoint before any code |
| 3. Backend | `skills/backend/SKILL.md` | API endpoints, validation schemas, data layer with parameterized queries, error handling, logging |
| 4. Frontend | `skills/frontend/SKILL.md` | Components, data fetching, forms with validation, loading and error states, accessibility |
| 5. Integration | `skills/integration/SKILL.md` | Shared types and schemas, end-to-end wiring, environment config, deployment to Vercel |
| 6. Verify | `skills/verify/SKILL.md` | Tests (unit, integration, E2E), security audit against the checklist, deliverables checklist, handoff package |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Phase 3 and phase 4 may run in parallel only after the design phase has frozen the API contract — both agents receive the frozen contract verbatim, and neither changes it. A subagent's "success" report is never evidence on its own — verify the files on disk and the test output before the next phase starts.

## Worked examples

**Example 1 — standard tier.** User: "Build a ShopExample shop page where a shop owner sees today's orders." Scoping (memory first: ShopExample's Phase 1 cluster is example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate–Kolabagan; stack default is Vercel + Supabase) fixes acceptance criteria in EARS form and picks the standard tier. Design writes `specs/shop-orders_design.md` with the three perspectives and the security checkpoint (owner sees only their own shop's orders). Backend builds `GET /api/v1/shops/:id/orders` with a parameterized Supabase query and a response schema that excludes customer phone numbers from the list view. Frontend builds the orders table with loading, empty, and error states. Integration wires the shared order type and deploys a preview to Vercel. Verify runs the tests, ticks the security checklist, and hands off with the preview URL and the test report.

**Example 2 — quick tier.** User: "Add a delivery-fee field to the checkout form." Scoping picks the quick tier: a one-paragraph design in the reply, backend adds the validated field to the order schema and endpoint, frontend adds the input with client-side validation, verify runs the typecheck plus one happy-path test plus the security checklist. No design doc file, no deployment — the change ships in the next standard run.

## Rules that never bend

- No code before the security checkpoint passes. The design phase must confirm auth, authorization, input validation, and output encoding before the backend or frontend phase writes a line of implementation code.
- Validate input on the server on every endpoint. Client-side validation is a convenience for the user, never the gate.
- Parameterized queries only. No string-built SQL, no raw interpolation of user input into a query.
- Response schemas exclude sensitive fields explicitly. No password hash, token, secret, or internal identifier leaves the API.
- No secret in code, in a file, or in chat. Keys and connection strings live in environment variables set by the user; a deploy that needs a key stops and asks the user to set it.
- Approval before any outward action. Deploying to Vercel, sending an email, posting, or messaging needs the user's explicit approval for that action.
- Never claim what was not run or seen. A test that was not executed is reported as not executed, never as passed. A build that was not deployed is reported as not deployed.
- Evidence lives on disk (`~/workspace/<project>/specs/` for designs, test output in the verify return), never in chat alone.
- Say what was not checked. Every handoff ends with run stats and a "what I did not check" section.
- Study and exam material is delivered in Bengali. Code, identifiers, and comments stay in English.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; backend and frontend in parallel only after the API contract is frozen.
- `muse.memory_search` — check what is already known (ShopExample model, ExampleApp state, stack choices) before scoping; the user's own records outrank a web guess.
- `muse.read` / `muse.write` / `muse.edit` / `muse.exec` — read the codebase, write code and specs, run typecheck, tests, and builds.
- `browser.search` / `browser.open` — framework and library docs when the stack decision needs a current fact; copy URLs verbatim from tool results.
- Vercel connector — deploy previews and production, only with the user's approval.
- Artifact tools — write the design doc or the handoff as a document when the user asked for a file.
