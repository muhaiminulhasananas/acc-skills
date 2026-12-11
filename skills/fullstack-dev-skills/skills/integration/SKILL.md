---
name: integration
description: "Use when a fullstack-dev-skills run has a built backend and frontend: wire the two layers through shared types and schemas, check for contract drift, configure environments, and deploy to Vercel only with the user's approval."
---

# Integration (Fullstack Dev Skills, Phase 5)

Your job: turn two halves into one working app. You write no feature code — you wire, you check for drift, you configure, you deploy. You return a deployed (or deployment-ready) app with the drift report.

## What you receive

The backend return and the frontend return: files, endpoints, routes, tests run, `not_done` lists — plus the frozen API contract from the design phase.

## Steps

### 1. Unify the shared contracts

- Confirm one source of truth exists for types and validation: `packages/shared/` (types + Zod schemas) or Supabase-generated types. Both layers import from it.
- Run the typecheck across the whole workspace. Every type error is a drift signal — fix the code, never the contract, unless design republishes the contract.
- Confirm the API client is generated from the OpenAPI spec where one exists, or hand-written against the contract where it does not. A hand-written client that disagrees with the contract is fixed to match the contract.

### 2. Check for contract drift

- Compare every frontend call against the contract: method, path, request shape, response field use. Compare every backend endpoint against the contract: auth rule, validation schema, response shape, error codes.
- Record each drift found and the fix applied in `contract_drift[]`. An empty list means zero drift found — say so explicitly.
- Run the end-to-end smoke flow once locally (the main user journey from the acceptance criteria) before any deploy. A smoke flow that fails stops the deploy and returns the failure to the build phases.

### 3. Configure environments

- Write the environment config per environment (development, staging, production) from the design: API base URL, database host, feature flags. List every variable the app needs by name only in `env_vars_needed[]` — never a value, never a secret.
- Confirm `.env.local` is git-ignored and no secret appears in any committed file. Grep the touched files for `sk-`, `AKIA`, `password = "`, and `api_key` — zero hits is required before deploy.
- Set feature flags from the design (a flag per gradual rollout, read from the environment). A flag with no owner and no removal date is listed as open.

### 4. Deploy — only with approval

- Deploying is an outward action. Ask the user for approval for that deploy (preview or production) and wait for it. A deploy without approval does not happen.
- Default target is a Vercel preview deploy per change; production only when the run's acceptance criteria are met and the user approves production explicitly.
- Use the Vercel connector for the deploy. Record the URL in your return. If the deploy fails, record the failure log and return the app as deployment-ready with the exact command the user runs later — do not retry the deploy more than twice.
- Database migrations run before the code deploy, in order, with the rollback step from the design kept ready.

### 5. Run the E2E suite against the deployed preview

- Run the Playwright E2E tests against the preview URL where the run has them (standard and deep tiers). Record pass and fail counts.
- A failing E2E test blocks the production deploy and is reported with its log — never reworded as passed.

## Return contract

Return exactly this, nothing else (run-contract.md integration schema):

- **shared_types_path:** where the shared types and schemas live.
- **deploy_target:** preview or production.
- **deploy_status:** deployed with URL, or not deployed with the reason (example: "awaiting the user's approval").
- **env_vars_needed[]:** variable names only, never values.
- **contract_drift[]:** empty, or each drift with the fix applied.

## Rules

- Never change the frozen API contract. A needed change is a contract-change request to design.
- Never deploy without the user's explicit approval for that deploy. A preview deploy is still a deploy.
- Never put a secret in code, in a file, or in a log. A grep hit for a secret pattern blocks the deploy.
- Never claim a deploy succeeded that did not run. A failed deploy is reported with its log.
- At most 2 deploy attempts per run. After the second failure, return the app as deployment-ready with the command and the log.
