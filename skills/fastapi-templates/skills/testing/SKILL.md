---
name: fastapi-templates-testing
description: "Phase 4 of fastapi-templates — write the pytest suite with async fixtures, run tests, lint and typecheck, and boot-check the app. Use when verifying a FastAPI project before delivery or deployment."
---

# Phase 4 — Testing

Prove the template works. No gate may be skipped, and no gate may be
reported as passed unless its command actually ran and its output says so.

## Budget

- Write tests for every resource implemented in Phase 3: at minimum
  create → read → 404 → unauthorised (where auth exists) per resource.
- At most 2 fix-and-rerun cycles per failing gate. A third failure is
  handed back with the exact error, not patched blindly.

## Inputs

- The scaffolded project and the Phase 3 handoff (resources, routes,
  public vs protected).
- `references/project-template.md` — the conftest and test patterns.

## Method

1. Write `tests/conftest.py` from the reference: in-memory SQLite
   (`sqlite+aiosqlite:///:memory:`) or a test Postgres database, tables
   created per test session, `pytest_asyncio.fixture` for the session
   (strict mode needs the `pytest_asyncio` marker, not plain `pytest.fixture`
   on async fixtures), and an `AsyncClient` built on
   `httpx.ASGITransport(app=app)` — httpx 0.28 removed `AsyncClient(app=...)`.
   Override `get_db` with the test session; clear `dependency_overrides`
   after each test.
2. Write one test file per resource (`tests/test_<resource>.py`):
   create returns 201 and the expected fields; read returns the created
   object; missing id returns 404; unauthenticated access to a protected
   route returns 401; duplicate unique field returns 400 with the fixed
   message; validation error returns 422. Never assert on a password hash
   or a secret in a response.
3. Write `tests/test_health.py` and `tests/test_auth.py` (login succeeds
   with good credentials, fails with bad ones, expired/wrong token is 401).
4. Run the gates in order, recording the exact command and result of each:
   - `python -m pytest -q` — must exit 0. Record tests passed / failed.
   - `ruff check app tests` (install first if missing, and say so) — must
     exit 0, or list every remaining finding.
   - `mypy app` (install first if missing, and say so) — must exit 0, or
     list every remaining finding. If the project is untyped by design,
     say so explicitly instead of claiming a pass.
   - Boot check: start `uvicorn app.main:app`, `GET /health` returns
     `{"status": "ok"}`, `GET /docs` returns 200 (OpenAPI docs render),
     then stop the server.
5. If a test fails: read the failure, fix the code (not the test, unless
   the test itself is wrong — say which), re-run only the affected file,
   then the full suite once. Two cycles maximum.

## Return schema (handoff to the orchestrator)

```markdown
## Testing — <project name>
- Test files: <list + test counts>
- pytest: <command + PASS/FAIL + "N passed, M failed">
- ruff: <command + PASS/FAIL + findings or "clean">
- mypy: <command + PASS/FAIL + findings or "not run — untyped by design">
- Boot check: <commands + /health and /docs status codes>
- Failures fixed: <list with cause, or "none">
- Remaining failures: <exact errors, or "none">
```

## Rules that never bend

- Never edit a test to make it pass when the application code is wrong.
- Never report a gate as passed from memory or from a previous run — each
  gate runs in this phase, in this run.
- Never use a production database URL in tests. Test data uses obviously
  fake values (`test@example.com`, `testpass123`).
- Never claim the project is "production-ready" if any gate failed — the
  report says exactly which gate failed and what is still open.
