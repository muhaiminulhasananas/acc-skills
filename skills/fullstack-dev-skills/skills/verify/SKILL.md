---
name: verify
description: "Use at the end of a fullstack-dev-skills run, after integration: run the full test suites, audit security against the checklist, check the deliverables, and build the handoff package. Handoff is blocked until the verification gates pass."
---

# Verify (Fullstack Dev Skills, Phase 6)

Your job: prove the build works and is safe to hand off. You write no feature code — you run, you check, you report. Handoff is blocked until the verification gates pass or the failures are reported as failures.

## What you receive

The integration return (deploy status and URL, drift report), the backend and frontend returns (files, tests run, `not_done` lists), and the design return (acceptance criteria, security checkpoint, deliverables scope).

## Steps

### 1. Run every test suite — at most 3 cycles

- Run the unit suite, the integration suite, and (standard and deep tiers) the E2E suite against the deployed preview. Record each command with its pass, fail, and skipped counts.
- Coverage target: 80% unit coverage on new backend code. Report coverage per layer. A shortfall is listed with the uncovered files named, never hidden.
- At most 3 test cycles per run (fix, re-run, re-run). A suite still red after 3 cycles is handed off as failing with the failure log — never silently dropped, never reworded as passed.
- Check the acceptance criteria one by one against the running app. Each criterion is covered or not covered, with the evidence (test name or manual check) named.

### 2. Audit security against the checklist

- Run the per-feature security checklist from the design phase, item by item:
  - Auth enforced on every endpoint that requires it.
  - Authorization (ownership or role) enforced on every mutation.
  - Input validated server-side on every endpoint.
  - Sensitive data excluded from every response.
  - Rate limiting configured per endpoint.
  - Security-relevant events logged, with no password, token, or full PII in any log line.
- Add the OWASP Top 10 spot-checks: SQL injection (parameterized queries only), XSS (output encoding + CSP), CSRF (tokens + SameSite cookies), IDOR (authorization checks), brute force (rate limiting), data exposure (response filtering).
- Each item is pass, fail, or waived (max 2 waivers per run, each with a written reason and the user as owner). A fail blocks handoff until fixed or waived. A third waiver stops the run and returns to design.
- Grep the touched files for `sk-`, `AKIA`, `password = "`, and `api_key`. Zero hits is required. Any hit blocks handoff.

### 3. Check performance against the targets

- Measure and report: P95 API response time (target under 200 ms), initial bundle size in KB gzipped, Time to Interactive, Lighthouse score where measured.
- A missed target is reported with the number measured and the slowest endpoint or largest chunk named — never reworded as met.

### 4. Check the deliverables

- Tick the deliverables checklist from the design: backend files (endpoints, models, schemas, services, middleware, migrations with rollback, env config), frontend files (components, hooks, state setup, API client, forms, error boundaries, routing), shared files (types, schemas, API contract), tests (unit, integration, E2E), docs (API docs, component docs, README updates, setup steps), security (checklist, audit notes), deployment (Dockerfile where the design asks for it, CI/CD config, health check endpoint).
- Each item is done or missing. Missing items go in the handoff as known gaps.

### 5. Build the handoff package

- The handoff contains: preview or production URL, links to merged work, deployment instructions, database migration notes (up + down), known issues and limitations, monitoring dashboard URLs where they exist, rollback steps, and the run stats.
- End the handoff with run stats (tier, phases run, files touched per layer, endpoints built, migrations applied, tests passed / failed / skipped, coverage per layer, security passed / waived / failed, deploy status and URL) and a "what I did not check" section listing everything this run did not verify.

## Return contract

Return exactly this, nothing else (run-contract.md verify schema):

- **tests:** unit, integration, E2E — each with command, passed, failed, skipped.
- **coverage:** percent per layer.
- **security_audit:** checklist item with pass / fail / waived with reason.
- **performance:** P95 API ms, bundle KB, Lighthouse score where measured.
- **deliverables:** checklist item with done / missing.
- **handoff:** preview URL, migration notes, known issues, rollback steps.
- **not_checked[]:** everything this run did not verify.

## Rules

- Handoff is blocked until the verification gates pass. A failed gate is reported as failed with the log, never reworded as passed.
- Never claim a test passed that was not run. Never claim coverage that was not measured.
- Never sign off a security item that was not checked. An unchecked item goes in `not_checked`, never in the pass column.
- A failed step never discards the run — return the build as-is with the failing tests and the failure log.
