# Worked Examples, Decision Tables, Verification

Pattern detail: `references/patterns-in-detail.md`.

## Decision tables

Sync vs async:

| Stack | Endpoint form |
|---|---|
| Async SQLAlchemy + async clients | `async def` throughout |
| Sync SQLAlchemy / sync SDKs | Plain `def` (threadpool), no async pretence |
| Mixed | Isolate sync calls behind `run_in_threadpool`-style offload, measure |
| CPU-heavy (hashing, images, ML) | Worker queue; endpoint enqueues and returns 202 where honest |

Where does a rule live?

| Rule | Layer |
|---|---|
| Shape/format of input | Pydantic schema |
| Cross-field input consistency | Schema `model_validator` |
| Uniqueness, state transitions, ownership | Service (+ DB constraint) |
| Status code / error body | Router mapping |
| Auth identity | Dependency |
| Authorisation for this record | Service or endpoint — one consistent place |

Pagination: offset (`skip`/`limit`, cap `limit` at 100, default 20) for
admin/small lists; cursor/keyset for large or fast-changing feeds. Either
way deterministic `order_by` and a total/next indicator in the envelope.

## Worked example: registration → login → profile update

1. `POST /users/` with `UserCreate` (email, password, confirm via
   `model_validator(mode="after")`). Service checks existing email → 400
   "Email already registered"; creates with hashed password; DB unique
   constraint catches the race → `IntegrityError` mapped to the same 400.
   Response 201 `UserResponse` — assert no password/hash field in tests.
2. `POST /token` form login (`username` = email). Unknown user and wrong
   password both 401 with identical body; timing kept similar (verify
   against a dummy hash when user absent). Returns bearer token.
3. `GET /me` with `ActiveUserDep`; inactive account → 403.
4. `PATCH /users/{id}`: other user's ID → 403; missing → 404; email change
   to a taken address → 400; partial fields only, `exclude_unset` semantics.
5. `GET /users/?skip=0&limit=20`: envelope with total; `limit=101` → 422.

Test fixtures mirror this flow: `registered_user` (201 asserted),
`auth_token`, `auth_client`; each test gets an isolated DB via dependency
override, so order independence holds.

## Worked example: adding a field safely

New column + migration; add to response schema only when clients should see
it; add to create/update schemas separately (a field can be readable but not
writable — `is_admin` must never be in a create schema); backfill/default
for existing rows; update service mapping; tests for absent-vs-null on
PATCH. The response-model discipline is what prevents "added a column,
leaked it to the internet".

## Edge cases

- **Trailing-slash/redirect surprises:** define routes consistently;
  redirects can drop auth headers in some clients.
- **422 vs 400:** schema validation is 422 automatically; domain conflicts
  are your chosen 400/409 — document the split for API consumers.
- **Large payloads/uploads:** stream, cap size, don't load into memory via
  schema fields.
- **Background tasks:** `BackgroundTasks` for trivial post-response work;
  anything retryable/durable belongs in a real queue (Celery et al.).
- **WebSockets:** auth at handshake, authorisation per message/channel,
  backpressure and disconnect cleanup are your problem, not the framework's.
- **Versioning:** prefix (`/v1`) from day one or accept painful migrations;
  additive changes preferred over breaking ones.

## Performance notes

Profile before tuning: usual wins are eager loading (`selectinload`) to kill
N+1, indexes matching filter/order columns, connection-pool sizing matched
to DB limits, response-model trimming, and caching read-heavy endpoints with
explicit invalidation. `async` is not a performance feature by itself; a
blocked event loop is slower than honest threads.

## Verification gate

- [ ] App factory + lifespan; typed settings fail fast; CORS explicit.
- [ ] Schemas split create/update/response; no secret fields serialised.
- [ ] Dependency aliases used; auth 401/403 contract tested.
- [ ] Thin routers, transactional services, constraint-backed uniqueness.
- [ ] No sync I/O in async handlers; pagination bounded and ordered.
- [ ] httpx async tests cover success + 401/403/404/409/422 matrix.
