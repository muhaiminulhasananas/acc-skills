---
name: fastapi-templates-patterns
description: "Phase 3 of fastapi-templates — implement routers, services, repositories, JWT auth, error handling, pagination and background tasks. Use when building the API resources of a FastAPI project."
---

# Phase 3 — Patterns

Implement the resources: one vertical slice per resource (model → schema →
repository → service → router), plus auth, error handling, pagination, and
background tasks. Follow `references/project-template.md` — it holds the
canonical code for each pattern.

## Budget

- At most 6 resources in one run. More than 6: implement the first 6,
  list the rest as remaining work, and stop.
- One resource at a time, in scope order. Verify each resource imports
  before starting the next.

## Inputs

- Phase 1 scope handoff (resources and their key fields).
- Phase 2 scaffold (the tree on disk — verify it exists before writing).
- `references/project-template.md`.

## Method — one vertical slice per resource

1. **Model** (`app/models/<resource>.py`): SQLAlchemy 2.0 typed model
   (`Mapped[...]`, `mapped_column`), `id` primary key, `created_at` /
   `updated_at` timestamps with `server_default`. No business logic here.
2. **Schemas** (`app/schemas/<resource>.py`): Pydantic v2 `Create`, `Update`
   (all fields optional), and `Read` (with `model_config =
   ConfigDict(from_attributes=True)`). Never include a password hash or any
   secret field in a `Read` schema. `Create` carries the plain password only
   where the resource is a user — it is hashed in the service, never stored.
3. **Repository** (`app/repositories/<resource>.py`): subclass the generic
   `BaseRepository` from the reference (`get`, `get_multi`, `create`,
   `update`, `delete` + resource-specific lookups like `get_by_email`).
   Async only. `get_multi` always takes `skip`/`limit` with a hard cap
   (`limit = min(limit, 100)`).
4. **Service** (`app/services/<resource>.py`): business rules only —
   uniqueness checks, hashing, state transitions. Raise a domain exception
   (for example `EmailAlreadyRegisteredError`); never raise `HTTPException`
   from a service — the router translates domain errors into HTTP responses.
5. **Router** (`app/api/v1/endpoints/<resource>.py`): `APIRouter`, CRUD
   routes with `response_model`, correct status codes (201 on create,
   204 on delete, 404 when missing, 403 when not the owner). Auth on every
   route except explicitly public ones; record which routes are public and why.
   Register the router in `app/api/v1/router.py`.
6. **Auth** (once, not per resource): `core/security.py` — Argon2 hashing
   via `pwdlib`, JWT creation/verification with `PyJWT`, `sub` as a string
   user id; `api/dependencies.py` — `get_current_user` decoding the token
   and loading the user, raising a fixed 401 message on any failure.
   Login route `POST /api/v1/auth/login` using `OAuth2PasswordRequestForm`.
7. **Error handling** (`core/errors.py`): a global handler that maps domain
   exceptions to fixed messages and statuses, and turns anything unexpected
   into a generic 500 — never `str(exception)`, never a traceback, never a
   password hash in a response.
8. **Pagination**: list endpoints accept `skip`/`limit` (or cursor params
   for the full tier) and return `{items, total, skip, limit}`.
9. **Background tasks**: anything after the response (receipt, notification)
   goes through FastAPI `BackgroundTasks` injected into the route — never
   `await` slow work inside the handler, never fire-and-forget with
   bare `asyncio.create_task`.

## Verification gates — run after the last resource

- `python -m compileall app` — exit 0.
- `python -c "from app.main import app; print(sorted(r.path for r in app.routes))"` —
  every scoped resource route must appear under `/api/v1`.
- One manual smoke call per resource against the running app (or the test
  client in Phase 4): create → read → 404 on a missing id. Record the
  status codes.

## Return schema (handoff to the orchestrator)

```markdown
## Patterns — <project name>
- Resources implemented: <list, each with routes>
- Public routes: <list + why public>
- Auth: <JWT/API key/none + login route if any>
- Error handling: <handler location + generic-500 rule confirmed>
- Pagination: <offset/cursor + cap>
- Background tasks: <list or none>
- Route check: <command + PASS/FAIL + route list>
- Smoke calls: <per resource: create/read/404 status codes>
- Remaining: <resources not done, if any>
```

## Rules that never bend

- Async all the way down. No sync DB calls, no blocking I/O in handlers.
- Services never import FastAPI request/response objects and never raise
  `HTTPException`.
- Fixed error messages only. Exception text can carry request data or a
  password hash — it never reaches the client.
- Passwords are hashed with Argon2 at creation and verified, never stored,
  logged, or returned.
- Never claim a resource works unless its routes appear in the route list
  and its smoke calls returned the expected codes.
