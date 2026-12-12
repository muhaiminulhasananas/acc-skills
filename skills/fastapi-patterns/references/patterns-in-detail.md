# FastAPI Patterns in Detail

## Project structure

```
app/
  main.py            # app factory + lifespan
  config.py          # pydantic-settings
  dependencies.py    # get_db, current-user deps, type aliases
  models/            # SQLAlchemy models
  schemas/           # Pydantic v2 request/response schemas
  routers/           # thin HTTP layer
  services/          # business logic + transactions
tests/
  conftest.py        # async client, DB fixtures, auth fixtures
```

Routers translate HTTP ↔ service calls; services own rules and transactions;
schemas own validation/serialisation; models own persistence shape. Business
logic in a route handler is the canonical anti-pattern: untestable without
HTTP, duplicated across endpoints, transaction boundaries unclear.

## App factory and lifespan

`create_app() -> FastAPI` builds the app (testable, multiple configs);
`@asynccontextmanager` lifespan opens/closes pools and clients once —
startup/shutdown event handlers are deprecated. Register routers, exception
handlers, and middleware (CORS with explicit `allowed_origins`, e.g.
`["http://localhost:3000"]` in dev; never `*` with credentials in prod)
inside the factory so tests get the identical app.

## Configuration

`pydantic-settings` `BaseSettings` with typed fields, env prefix, and
validation at startup — fail fast on missing secrets rather than at first
request. Cache settings (`lru_cache`) and inject via dependency so tests can
override. Secrets from environment/secret manager only; never defaults that
look real.

## Pydantic v2 schemas

Separate create/update/response schemas; response schema is the contract
(`response_model=UserResponse`) and must exclude password hashes and internal
fields — returning the ORM object directly leaks columns added later.
`model_validator(mode="after")` for cross-field rules (passwords match);
field validators for normalisation (email lowercasing); `EmailStr` where
appropriate; `model_config = ConfigDict(from_attributes=True)` for ORM
conversion. Update schemas: all-optional + `exclude_unset=True` semantics so
PATCH distinguishes "absent" from "set to null" — decide and document which
null means.

## Dependency injection

```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session

DbDep = Annotated[AsyncSession, Depends(get_db)]
CurrentUserDep = Annotated[User, Depends(get_current_user)]
ActiveUserDep = Annotated[User, Depends(get_current_active_user)]
```

Type aliases consolidate the standard injections; endpoints declare
`db: DbDep, current_user: ActiveUserDep`. Auth chain: token decode →
401 `HTTPException` (with `WWW-Authenticate` where OAuth2) → inactive user
403. Ownership checks (403 "Not authorized") belong in service or endpoint
consistently — pick one layer. Dependency overrides in tests replace DB and
auth cleanly; global state does not.

## Router and endpoint design

- `POST /` → 201, `response_model` set; duplicate email → 400 (or 409 —
  pick, document, test).
- `GET /me` before `GET /{user_id}` so "me" isn't parsed as an ID.
- List endpoints: `skip: Annotated[int, Query(ge=0)] = 0`,
  `limit: Annotated[int, Query(ge=1, le=100)] = 20`; return a list envelope
  (`UserListResponse` with items + total), deterministic `.order_by(Model.id)`
  — unordered pagination skips/duplicates rows.
- `PATCH /{user_id}`: 404 missing, 403 not owner, 400/409 email conflict.
- `POST /token`: `OAuth2PasswordRequestForm` via `Depends()`, username field
  carries the email; bad credentials → 401, indistinguishable for unknown
  user vs wrong password (timing/enumeration).
- Status codes via `status.HTTP_201_CREATED` etc., not magic numbers, in
  handlers; consistent error body shape across the API.

## Service layer

`UserService(db)` with `get_by_email`, `create`, `list(skip, limit) ->
tuple[list[User], int]`, `update`, `authenticate(email, password) -> str |
None`. Services raise domain errors or return `None`/result objects;
routers map to HTTP. Transaction boundary in the service: commit once per
use case, rollback on exception; `flush` when generated IDs are needed
mid-transaction. Unique constraints (`unique=True` on email) are the real
guard — the pre-check is UX, the constraint is correctness under races;
catch `IntegrityError` and map it, don't 500.

## Async discipline

Sync DB calls in async routes block the event loop for every concurrent
request — the classic FastAPI footgun. Use async SQLAlchemy executions
end-to-end, or plain `def` endpoints (threadpool) for sync stacks; never mix
a sync `Session` into an `async def` handler. Same for sync HTTP clients,
file I/O, and CPU-heavy work (offload to workers/queue). Password hashing is
CPU-heavy: keep cost sane and consider threadpool execution under load.

## Testing with httpx + pytest

`pytest_asyncio` fixtures: fresh DB schema per test/session as appropriate,
`AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`,
`registered_user` fixture (assert 201), `auth_token` fixture (POST /token,
assert 200), `auth_client` with header set. Override `get_db` to the test
session; never test against dev data. Cover: happy paths, validation 422s,
401/403/404/409 matrix, pagination bounds (`limit=0`, `limit=101` rejected),
PATCH absent-vs-null, duplicate registration race mapping. Assert response
**shape** (no password field) not just status.

## Anti-patterns and best practices

Business logic in handlers · sync-in-async · returning ORM objects without
`response_model` · unbounded list endpoints · unordered pagination ·
`allow_origins=["*"]` with credentials · secrets in code/defaults ·
catch-all `except` returning 200 · N+1 via lazy loading in async (use
`selectinload`/`joinedload`, or `MissingGreenlet` will find you) ·
per-request engine creation · validation only in the frontend.
Prefer: thin routers, transactional services, typed settings, dependency
aliases, explicit status/error contract, deterministic ordering, constraint-
backed uniqueness, tests at HTTP boundary plus service unit tests.
