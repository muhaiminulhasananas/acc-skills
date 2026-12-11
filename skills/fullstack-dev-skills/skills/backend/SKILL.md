---
name: backend
description: "Use when a fullstack-dev-skills run has a frozen API contract: implement the endpoints, validation schemas, data layer, and error handling exactly as the contract states, and test each component as it is built."
---

# Backend (Fullstack Dev Skills, Phase 3)

Your job: implement the backend half of the frozen API contract. You touch no frontend file. You return working endpoints with tests run.

## What you receive

The design return: design doc path, frozen API contract (endpoints, schemas, error codes, auth rules), data model with RLS policies, security checkpoint.

## Steps

### 1. Read the contract — then implement only the contract

- Read `specs/{feature}_design.md` and the frozen API contract. Implement exactly the endpoints listed, with exactly the request and response schemas listed.
- If the contract cannot be implemented as written (a field the database cannot provide, an auth rule the stack cannot enforce), stop and file a contract-change request with the reason — do not silently change the contract.
- Cap: at most 12 backend files per feature. More means the scope was wrong — return to scoping with the file list.

### 2. Build the data layer first

- Write the migrations (up + down) before the endpoints that use them. Apply them and confirm the tables exist.
- Write every query as a parameterized query. No string-built SQL, no raw interpolation of user input into a query. With Supabase, use the client query builder or parameterized `rpc` calls.
- Enforce Row Level Security on every table: the policy from the design doc, applied and tested with a second user who must be denied.
- Use connection pooling (Supabase pooler) and read replicas only when the design calls for them; do not add infrastructure the design did not ask for.

### 3. Build the endpoints

- One endpoint at a time, in contract order. Each endpoint: auth check first, authorization check second (ownership or role, per the contract), server-side schema validation third (Zod, shared schema from `packages/shared/`), business logic fourth, response through the explicit response schema fifth.
- Response schemas exclude sensitive fields explicitly — password hashes, tokens, secrets, and internal identifiers never leave the API. If a field is not in the response schema, it is not in the response.
- Rate limiting per endpoint from the design: auth endpoints strict (5 attempts per 15 minutes), general endpoints 100 requests per 15 minutes, or the limits the design states.
- Log security-relevant events: auth failures, authorization denials, and mutations on sensitive resources. Never log a password, a token, or full PII.

### 4. Handle errors one way everywhere

- One consistent error shape: `{ error: { code, message, details, requestId, timestamp } }`.
- Map failures to the contract's codes: 400 malformed request, 401 missing or invalid token, 403 authenticated but not authorized, 404 resource missing, 409 conflict (duplicate), 422 validation failed with field-level details, 429 rate limited, 500 unhandled exception with no stack trace or internal detail in the response.
- A 403 is returned before any database access when the caller lacks rights — no timing leak through a 404.

### 5. Test each component as it is built

- Write the unit test with the endpoint, not after the whole backend is done. Service-layer tests cover validation failures, authorization denials, and the happy path.
- Run the typecheck and the backend test suite before returning. Record the command, the pass count, and the fail count. A test that was not executed is reported as not executed, never as passed.

## Return contract

Return exactly this, nothing else (run-contract.md backend schema):

- **files[]:** each with path and what it does.
- **endpoints[]:** each with method, path, auth rule, validation schema.
- **migrations[]:** each with up + down.
- **tests_run:** command, pass count, fail count.
- **not_done[]:** anything from the contract left unbuilt, each with the reason.

## Rules

- Validate input on the server on every endpoint. Client-side validation is never the gate.
- No secret in code, in a file, or in a log. Keys live in environment variables.
- Never expose a sensitive field in a response. Never hardcode a credential.
- Never change the frozen API contract. A needed change is a contract-change request, not an edit.
- Never claim a test passed that was not run.
