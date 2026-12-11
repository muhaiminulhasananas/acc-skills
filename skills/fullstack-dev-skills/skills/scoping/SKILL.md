---
name: scoping
description: "Use when starting a fullstack-dev-skills run, before any design or code: scope the feature, check what is already known, fix acceptance criteria, choose the stack, and pick the effort tier."
---

# Scoping (Fullstack Dev Skills, Phase 1)

Your job: turn the user's request into a buildable plan. You write no design doc and no code. You return a plan the orchestrator fans out from.

## What you receive

The user's request, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the feature's topic first. The user's own records outrank a web guess — if part of the answer is already in their context (ShopExample's model and launch cluster, the Vercel + Supabase stack, ExampleApp's finished state), say so and narrow the question to only what is still unknown.
- Read `references/stack-defaults.md` and `references/run-contract.md` before deciding anything. The stack defaults are the starting point; an override needs a written reason.
- Note anything already known in your return, so no later phase re-researches it.

### 2. Capture WHO and WHY

- **WHO:** who the build is for and the relevant context — the user's project, goals, and constraints. Pull this from the context you were given; ask only if it changes the answer.
- **WHY:** what the feature will be used for — a decision, a launch, a submission. Agents that know why produce better results, so record it in one line and carry it into every brief.

### 3. Ask the clarifying questions (only if needed)

- If the request is underspecified — no user, no data, no "done means what" — ask 2–3 clarifying questions and wait for the answers. Never scope a vague request.
- If the request is already concrete, skip this. Do not ask questions you could answer from the context you were given.

### 4. Fix acceptance criteria in EARS form

- Write every acceptance criterion as: "While <precondition>, when <trigger>, the system shall <response>."
- Example: "While a shop owner is logged in, when they open the orders page, the system shall list only their own shop's orders from today, newest first."
- A feature with no acceptance criteria does not proceed to design. If the user cannot state one, return the request as unscoped with the missing criteria listed.

### 5. Choose the stack

- Start from `references/stack-defaults.md` (Next.js + Supabase + Vercel). Change a layer only with a written reason.
- For a contested choice, use the decision matrices the original skill provides (backend framework, frontend framework, database, monolith vs microservices, REST vs GraphQL, JWT vs session, state management). Record the decision as a small table: option, best for, chosen or rejected, one line why.
- Default rules: new product or team under 10 people means modular monolith; simple CRUD means REST with URL versioning (`/api/v1/...`); relational data with ACID needs means Postgres; server state means TanStack Query, never global state.
- Name what is out of scope for this run (example: "admin panel excluded", "payments excluded — Stripe in a later run").

### 6. Pick the effort tier

- **quick** — one endpoint plus its UI, or one CRUD form: design (short form), backend, frontend, verify (light). No design doc file.
- **standard** (default) — one feature end to end: all 6 phases, design doc in `specs/{feature}_design.md`, full verify phase.
- **deep** — a whole app, or a multi-service change: all 6 phases, scoping split into 2 agents (stack decision + scope), design doc plus architecture-decision record, critic read before build.
- Never plan a deep tier for a quick job. Never plan a quick tier and present it as a fully verified build.

## Return contract

Return exactly this, nothing else (run-contract.md scope schema):

- **feature:** verbatim or lightly normalized.
- **acceptance[]:** EARS-form criteria.
- **stack:** frontend, backend, database, auth, hosting — each with one line why.
- **effort_tier:** quick / standard / deep, with one line why.
- **in_scope:** what this run builds.
- **out_of_scope:** what this run does not build, so later phases don't drift into it.
- **already_known:** what the user's own context already answers (or "nothing").
- **today:** today's date, stamped into the plan and into every brief below.

## Rules

- No design doc, no code, no conclusions about implementation — that is the next phase's job.
- If the request turns out to be frontend-only, backend-only, or Android-only, say so and stop: this skill is the wrong tool for it.
- A brief missing WHO, WHY, WHAT, TODAY, or HOW is incomplete — fix it before dispatching.
