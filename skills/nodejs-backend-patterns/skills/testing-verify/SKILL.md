---
name: testing-verify
description: "Use at the end of a Node.js backend run, and whenever a fix must be proven: write unit, integration, and E2E tests with Vitest and supertest, run the full suite, check health and graceful shutdown, and issue the final pass/fail verdict."
---

# Testing & Verify (Node.js Backend Patterns, Phase 5)

Your job: prove the service works and say plainly what is still unproven. You are the last phase. Nothing is declared done on the strength of a subagent report — only on test output you ran and read.

## What you receive

All earlier phase returns (framework, routes, errors, auth) plus the code on disk.

## Steps

### 1. Test pyramid — fixed shape

| Level | Tool | What it covers | Count target |
|---|---|---|---|
| Unit | Vitest | Services and utils in isolation, repositories mocked | Every service method, every error class path |
| Integration | Vitest + supertest | HTTP routes against a test database (separate DB, never production) | Every route: happy path + one failure path each |
| E2E | Vitest + supertest | Full user flows (register → login → create order → list orders) | One per core flow |

- Tests live in `tests/` mirroring `src/` (`tests/services/user.service.test.ts`). A test that imports from `src/` with a relative path that breaks on move is a defect — use the same alias the source uses.
- Boundary: generic Jest/Vitest setup and mocking patterns belong to the javascript-testing-patterns skill. This phase covers only backend-specific testing: supertest routes, transaction rollback tests, error-handler tests, health checks, and graceful shutdown.
- Test database: a separate Postgres database (or Supabase test project) created for tests, wiped before each run. Tests never run against the development database, and never against production. If no test database exists, say so in the return and mark integration tests as unproven — do not fake them with mocks and call them integration tests.

### 2. Write the tests the earlier phases promised

- Every route: happy path (correct status + body shape), validation failure (400 + field list), auth failure (401 without token, 403 with wrong role), not-found (404 for an unknown id).
- Every transaction: a test that forces a failure mid-transaction and asserts no partial rows exist afterwards.
- Error handler: a test that forces a 500 in production mode and asserts the body contains no `stack` field.
- Auth: a test that logs in with a wrong password and asserts the generic 401 message.

### 3. Run the suite and quote the result

- Run `npm test` once, in full, and quote the exact output: files passed, tests passed, tests failed, duration. Then run `npx tsc --noEmit` and `npm run build` and quote both results.
- A failing test is fixed in the code or the test — never deleted to make the suite green, never skipped with `.skip` without a named reason in the return.
- Coverage is a signal, not a verdict: report the coverage numbers if the project collects them, and name any uncovered route or service method.

### 4. Health checks and graceful shutdown

- `GET /health` returns `{ status: "ok", uptime: <seconds> }` and, when a database is configured, the result of `SELECT 1` against the pool. A health endpoint that never touches the database cannot detect a dead database.
- Graceful shutdown: on `SIGTERM`/`SIGINT`, stop accepting requests, finish in-flight requests, close the pool and Redis client, then exit. Verify by starting the server, sending `SIGTERM`, and confirming the process exits within 10 seconds with the pool closed — quote the observation.
- Deployment check (Vercel): `vercel --prod` is run only after the user approves. The deploy log is read and the live `/health` endpoint is hit once to confirm the deployment answers.

### 5. Final verdict

- PASS only when: typecheck passes, build passes, the full suite is green, every route has a happy-path and a failure-path test, and the security checklist from phase 4 is green.
- Otherwise the verdict is FAIL with the exact failing items listed. A FAIL verdict never becomes a PASS by rewording it.

## Return contract

Return to the orchestrator:

- `verdict:` PASS or FAIL.
- `test_run:` exact `npm test` output (files, passed, failed, duration), plus `tsc` and `build` results.
- `coverage:` numbers if collected, plus uncovered routes/methods named.
- `health_shutdown:` `/health` result and the SIGTERM observation.
- `not_checked:` everything the run did not verify (for example no test database, deploy not run, E2E flow skipped), each with the reason.
