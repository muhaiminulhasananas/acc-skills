---
name: design
description: "Use when a fullstack-dev-skills run has a frozen scope: write the three-perspective design doc (frontend, backend, security), freeze the API contract, and pass the security checkpoint before any code is written."
---

# Design (Fullstack Dev Skills, Phase 2)

Your job: turn the scope into a design that two build agents can implement without guessing. You write no implementation code. You return a design doc, a frozen API contract, and a passed security checkpoint.

## What you receive

The scope return: feature, EARS acceptance criteria, stack, effort tier, in-scope / out-of-scope, today's date.

## Steps

### 1. Read the contract and the stack defaults

- Read `references/run-contract.md` and `references/stack-defaults.md`. The API contract freeze rules and the security checkpoint rules in the run contract bind this phase.
- On the deep tier, write an architecture-decision record as well (monolith vs microservices, REST vs GraphQL, database, auth) with the decision matrix and the rejected options.

### 2. Write the three-perspective design

- Create `specs/{feature}_design.md` (standard and deep tiers; on the quick tier, write the one-paragraph design in your return instead of a file).
- The doc has exactly three sections, one per perspective, each with its own checklist:
  - **[Frontend]** — UI components needed; client-side validation; loading, empty, and error states; optimistic updates where they apply; accessibility considerations.
  - **[Backend]** — API endpoints (method, path); request and response schemas; database operations; business logic; external service calls.
  - **[Security]** — authentication requirements; authorization rules; input sanitization; rate limiting; audit logging.
- Add the implementation plan as a checkbox list, ordered so the backend and frontend agents can work from it (schemas first, then endpoints, then UI, then error handling, then tests).
- Worked shape (from the original's design template): a user profile update lists a form with name, email, bio, and avatar fields on the frontend; a `PUT /api/users/:id` endpoint with schema validation, a database transaction with rollback, and audit logging on the backend; and owner-only authorization, XSS sanitization, rate limiting at 10 requests per minute per user, avatar file validation, and CSRF protection under security.

### 3. Freeze the API contract

- Publish the contract inside the design doc: endpoints (method + path), request schemas, response schemas, error codes, auth rule per endpoint.
- The contract follows the API standards: plural nouns in URLs (`/api/v1/users`, never `/api/v1/user`); RESTful methods (GET read, POST create, PUT/PATCH update, DELETE delete); semantic status codes (200 success, 201 created, 204 no content, 400 malformed, 401 unauthenticated, 403 unauthorized, 404 not found, 409 conflict, 422 validation failed, 429 rate limited, 500 server error); one consistent error shape (`{ error: { code, message, details, requestId, timestamp } }`); pagination as `{ data, meta: { page, limit, total, totalPages }, links }`; URL path versioning (`/api/v1/...`).
- State the shared-types source: one `packages/shared/` module (or Supabase-generated types) that both layers import. No field is defined twice.

### 4. Model the data

- List tables, columns, relations, and indexes. State the RLS policy per table (Supabase default): who reads, who writes, and the policy expression in one line each. No table ships without an RLS policy.
- List migrations as up + down pairs. A migration without a down step is listed as open, never silently shipped.

### 5. Pass the security checkpoint

- Confirm all four in writing before any build agent starts:
  1. **Auth** — which endpoints require authentication, and how.
  2. **Authorization** — the rule per mutation: ownership check, role check, or both.
  3. **Input validation** — the server-side schema per endpoint. Client-side validation is listed separately and never counted as the gate.
  4. **Output encoding** — the response schema per endpoint, with sensitive fields named as excluded.
- A checkpoint item that cannot be confirmed is recorded as a waiver with a reason and an owner (the user). More than 2 waivers stops the run — return the design with the open points and do not dispatch the build.
- On the deep tier, a critic read runs before build: re-read the design against the acceptance criteria and list every criterion with no covering endpoint or component. A criterion with no coverage stops the run until the design covers it.

## Return contract

Return exactly this, nothing else (run-contract.md design schema):

- **design_path:** `specs/{feature}_design.md` (or "inline in this return" on the quick tier).
- **api_contract:** endpoints, request schemas, response schemas, error codes, auth rules.
- **data_model:** tables, columns, relations, indexes, RLS policies.
- **security_checkpoint:** auth, authorization, validation, output encoding — each: addressed / waived with reason.
- **open_points[]:** anything unresolved, each with who resolves it and by when in the run.

## Rules

- No implementation code — schemas and contract shapes are design, not code.
- The API contract is frozen when this phase returns. A later change goes through a contract-change request with the reason stated; this phase republishes the contract.
- Never write a design that trusts client-side validation alone, exposes a sensitive field in a response, or leaves a table without an RLS policy.
- At most 3 design revisions per run. After the third, return the best version with the open points listed.
