# Fullstack Dev Skills — Run Contract

The deterministic spine of every fullstack run. Every phase reads this file and follows it exactly — it is what makes runs checkable instead of vibes. Ported from Jeffallan's `fullstack-guardian` workflow (read in full from `jeffallan/claude-skills`, 2026-11-16: SKILL.md plus all 10 references) and adapted to Muse's tools; the parts the original lacks (effort tiers, fixed budgets, verification gates, frozen API contracts, structured returns, handoff stats) are defined here.

## Effort tiers — scale to the job

| Tier | When | Phases | Design doc | Verification |
|---|---|---|---|---|
| quick | One endpoint plus its UI, or one CRUD form | design (short form), backend, frontend, verify (light) | One-paragraph design in the reply | Typecheck + one happy-path test + security checklist |
| standard | One feature end to end (the default) | All 6 phases | `specs/{feature}_design.md` | Full verify phase |
| deep | A whole app, or a multi-service change | All 6 phases; scoping split into 2 agents | Design doc plus architecture-decision record | Full verify plus a critic read of the design before build |

Never run a deep tier on a quick job. Never present a quick tier as a fully verified build.

## Constants — fixed for every run

- `MAX_DESIGN_REVISIONS = 3` — the design phase revises at most 3 times, then returns the best version with the open points listed.
- `MAX_BACKEND_FILES = 12` — one feature touches at most 12 backend files; more means the scope was wrong — return to scoping.
- `MAX_FRONTEND_FILES = 12` — same cap for frontend files.
- `MAX_TEST_CYCLES = 3` — the verify phase runs the test suite at most 3 times (fix, re-run, re-run); a suite still red after 3 cycles is handed off as failing with the failure log, never silently dropped.
- `UNIT_COVERAGE_MIN = 80` — unit test coverage target for new backend code, in percent.
- `P95_API_MS = 200` — performance target: 95th-percentile API response under 200 ms on the standard tier.
- `SECURITY_WAIVERS_MAX = 2` — at most 2 security-checklist items may be waived per run, each with a written reason and an owner (the user). A third waiver stops the run and returns to design.
- `MAX_PARALLEL_BUILD_AGENTS = 2` — backend and frontend only, and only after the API contract is frozen.

## The API contract freeze

- The design phase publishes the API contract: endpoints (method + path), request schemas, response schemas, error codes, auth rules.
- Once published, backend and frontend agents receive the contract verbatim and neither changes it. A change the build uncovers goes back to design as a contract-change request with the reason stated; design republishes the contract and both build agents re-read it.
- Shared types and validation schemas are generated from the contract (one source: `packages/shared/` or the Supabase-generated types), never hand-copied in two places. If the two layers disagree on a field name or type, the contract wins and the disagreeing code is fixed.

## Structured returns — every agent returns exactly these fields

Prose is not a return contract. Each phase's sub-skill repeats its own schema; the shapes below are the shared vocabulary.

**Scope return:** `feature` (verbatim or lightly normalized), `acceptance[]` (EARS form: "While <precondition>, when <trigger>, the system shall <response>"), `stack` (frontend, backend, database, auth, hosting — each with one line why), `effort_tier`, `in_scope`, `out_of_scope`, `today` (date, injected into every brief below).

**Design return:** `design_path` (`specs/{feature}_design.md`), `api_contract` (endpoints, schemas, error codes, auth rules), `data_model` (tables, columns, relations, indexes), `security_checkpoint` (auth, authorization, validation, output encoding — each: addressed / waived with reason), `open_points[]`.

**Backend return:** `files[]` (each: path, what it does), `endpoints[]` (each: method, path, auth rule, validation schema), `migrations[]` (each: up + down), `tests_run` (command, pass/fail counts), `not_done[]`.

**Frontend return:** `files[]` (each: path, what it does), `routes[]`, `states_covered` (loading, empty, error, success — each: covered or missing), `a11y_checks` (keyboard, labels, focus, contrast — each: pass or fail), `tests_run`, `not_done[]`.

**Integration return:** `shared_types_path`, `deploy_target` (preview or production), `deploy_status` (deployed with URL / not deployed with reason), `env_vars_needed[]` (names only, never values), `contract_drift[]` (empty, or each drift with the fix applied).

**Verify return:** `tests` (unit, integration, E2E — each: command, passed, failed, skipped), `coverage` (percent, per layer), `security_audit` (checklist item: pass / fail / waived with reason), `performance` (P95 API ms, bundle KB, Lighthouse score where measured), `deliverables` (checklist item: done / missing), `handoff` (preview URL, migration notes, known issues, rollback steps), `not_checked[]`.

## Security checkpoint — before any code

The design phase confirms all four, in writing, before backend or frontend starts:

1. **Auth** — which endpoints require authentication, and how (Supabase Auth JWT, session, API key).
2. **Authorization** — who may call each mutation: ownership check, role check, or both. State the rule per endpoint.
3. **Input validation** — server-side schema per endpoint (Zod on the frontend stack, Supabase/Postgres constraints plus Zod on the backend). Client-side validation is listed separately and never counted as the gate.
4. **Output encoding** — the response schema per endpoint, with sensitive fields named as excluded.

A checkpoint item that cannot be confirmed is recorded as a waiver with a reason and an owner. More than 2 waivers stops the run.

## Verification gates — handoff is blocked until all pass

1. Typecheck passes on every touched package.
2. Unit tests pass; new backend code meets the 80% coverage target or the shortfall is listed in `not_checked`.
3. Integration tests pass for every endpoint in the contract.
4. E2E tests pass for the main user journey on the standard and deep tiers.
5. Security audit: every checklist item passes or is waived (max 2 waivers, each with reason and owner).
6. No secret appears in code, in a file, or in a log. A grep for `sk-`, `AKIA`, `password = "`, and `api_key` across touched files returns zero hits.
7. Deploy target is stated: deployed with URL, or not deployed with the reason (usually "awaiting the user's approval").

A gate that fails is reported as failed with the log, never reworded as passed.

## Salvage — a failed step never discards the run

- If the verify phase fails, return the build as-is with the failing tests and the failure log — do not throw the code away.
- If the design phase cannot resolve a stack decision, return the two best options with the trade-off table and let the user decide — do not pick silently.
- If a deploy is refused or fails, the handoff still ships: code, tests, migration notes, and the deploy command the user runs later.

## Run stats — every run reports them

Append to every handoff, in the handoff doc, and in the run log:

- tier, phases run, files touched (backend / frontend / shared counts)
- endpoints built, migrations applied, tests run (passed / failed / skipped), coverage per layer
- security checklist: passed / waived (with reasons) / failed
- deploy status and URL, agent calls (1 scope + 1 design + builds + 1 integration + 1 verify)

Stats are how the next run knows what this run actually did — and what it did not do.

## Brief discipline — every agent brief carries the same five things

1. **WHO** — who the build is for and the relevant context (the user's project, goals, constraints).
2. **WHY** — what the feature will be used for. Agents that know why produce better results.
3. **WHAT** — the phase's job, with an explicit boundary: what it covers AND what it does not cover (another agent handles that).
4. **TODAY** — today's date, so agents check current docs and date their claims.
5. **HOW** — the tools, the stack defaults, and the run contract.

A brief missing any of the five is an incomplete brief — fix it before dispatching.
