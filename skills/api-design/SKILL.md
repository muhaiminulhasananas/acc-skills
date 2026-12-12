---
name: api-design
description: Design or review REST APIs that clients can rely on — resource naming, HTTP method/status semantics, response and error shapes, pagination, filtering/sorting, auth, rate limiting, and versioning/deprecation strategy. Use when creating endpoints, reviewing an API contract, adding pagination or filtering, or planning how an API will evolve without breaking clients.
---

# API Design

An API is a promise other people's code depends on. Good design is mostly
consistency and honesty: URLs that name things, status codes that mean
what they say, errors a client can act on, and evolution rules decided
before the first breaking change forces the question.

## Resources and URLs

- Nouns, plural, lowercase, kebab-case: `GET /api/v1/team-members`.
  No verbs in URLs (`/getUsers` is an RPC call in denial), no singular
  collections, no snake_case paths.
- Nest for ownership: `/users/{id}/orders`. Keep nesting shallow — beyond
  two levels, reference by ID instead (`/orders?customer_id=…`).
- Actions that genuinely aren't CRUD get a verb sub-resource, sparingly:
  `POST /orders/{id}/cancel`. If everything is an action, you don't have
  a resource model yet.
- Query params filter/sort/paginate collections; they never identify the
  primary resource.

## Methods and Status Codes — Mean Them

| Method | Semantics |
|---|---|
| GET | Safe, idempotent read. No side effects, cacheable. |
| POST | Create, or trigger an action. Not idempotent — support `Idempotency-Key` for retryable creates (payments, orders). |
| PUT | Full replacement, idempotent. |
| PATCH | Partial update; design it to be idempotent where feasible. |
| DELETE | Idempotent removal; deleting twice is not an error cascade. |

Status codes clients actually branch on: `200` read/update with body ·
`201` created (+ `Location` header) · `204` success, no body · `400`
malformed request · `401` unauthenticated · `403` authenticated but not
allowed · `404` not found (also use for resources the caller may not know
exist) · `409` state conflict / duplicate · `422` well-formed but
semantically invalid · `429` rate-limited (+ `Retry-After`) · `500`
unexpected (never leak internals) · `503` temporary overload.

Anti-patterns: `200` with `{"success": false}`; `500` for validation
errors; `201` without `Location`; error details that expose SQL, stack
traces, or framework internals.

## Response Shapes

Pick one envelope style and use it everywhere. For public APIs, a `data`
wrapper with `meta`/`links` for collections ages well; flat resource
bodies are fine for internal APIs. Either way:

- Field naming consistent across the whole API (camelCase *or* snake_case).
- Timestamps ISO 8601 UTC; IDs opaque strings; money as integer minor units
  + currency, never floats.
- Collections always paginated — an unbounded list endpoint is a future
  outage. Include what's needed to continue: total/page info for offset,
  `next_cursor`/`has_next` for cursor.

Errors are part of the contract, with stable machine-readable codes:

```json
{ "error": { "code": "validation_error",
             "message": "Request validation failed",
             "details": [ { "field": "email", "code": "invalid_format",
                            "message": "Must be a valid email address" } ] } }
```

Clients branch on `code`, humans read `message`, forms map `details` to
fields. Changing an error code is a breaking change.

## Pagination, Filtering, Sorting

- **Offset** (`?page=2&per_page=20`): simple, jump-to-page, fine for admin
  UIs and small sets; degrades on deep offsets and shifts under inserts.
- **Cursor** (`?cursor=…&limit=20`): stable under inserts, constant cost;
  right for feeds, infinite scroll, large/public datasets. Cursors are
  opaque — encode position, never expose raw SQL/IDs clients can forge
  into other tenants' data; always re-check authorization per request.
- Cap page size server-side regardless of what the client asks.
- Filtering: equality by default (`?status=active`), bracket operators for
  ranges (`?price[gte]=10&price[lte]=100`), comma lists for multi-value.
  Allowlist filterable/sortable fields — never pass client field names
  straight into queries.
- Sorting: `?sort=-created_at,price` (minus = descending), with a
  deterministic tiebreaker (usually ID) so pages don't overlap or skip.
- Sparse fieldsets (`?fields=id,name`) only if payload size is a measured
  problem; they complicate caching and contracts.

## Auth and Authorization

- Bearer tokens for user/session auth; API keys for server-to-server —
  in headers, never in URLs (URLs get logged).
- Authorization is per-resource, checked on every request: ownership
  ("does this order belong to the caller?") plus role/permission where
  needed. Authentication passing is not authorization.
- Return `404` rather than `403` when revealing existence would leak
  information across tenants.

## Rate Limiting

Limit by identity (user/API key), with IP limits for anonymous traffic.
Advertise state (`X-RateLimit-Limit/Remaining/Reset` or the standardized
`RateLimit` headers) and answer `429` with `Retry-After` and the standard
error shape. Tiers by plan are fine; surprise limits are not — document
them. Use a shared store (gateway/Redis) so limits hold across instances.

## Versioning and Evolution

- Start at `/api/v1/` (URL versioning: explicit, routable, cacheable) and
  don't create v2 until a breaking change forces it. Header versioning
  keeps URLs clean but is easier for clients to forget — pick one.
- **Non-breaking, no new version:** adding response fields, optional
  params, new endpoints, new error codes for new cases.
- **Breaking, new version:** removing/renaming fields, changing types or
  semantics, changing auth, tightening validation on existing inputs.
- Clients must ignore unknown fields — state that in the contract; it's
  what makes additive change safe.
- Deprecate with notice: announce, add `Sunset` headers, monitor usage,
  then `410 Gone`. Support at most current + previous version.

## Design Workflow

1. Model resources and relationships before endpoints.
2. Write the contract (OpenAPI) with examples, errors, and pagination —
   review it as a client would use it.
3. Decide auth, authorization, rate limits, and idempotency per endpoint.
4. Implement behind the contract; validate input with a schema at the
   boundary; map domain errors to status/code deliberately.
5. Contract-test responses (shape + status) so drift fails CI.

## Verification Gate

Before shipping an endpoint: naming follows convention; method/status
semantics correct; input schema-validated; error shape standard with
stable codes; list endpoints paginated with capped size; authn + per-
resource authz enforced; rate limit configured; no internal details leak;
OpenAPI/docs updated; existing clients unaffected (or version bumped).

## Pitfalls

- Designing endpoints around database tables instead of client tasks.
- Inconsistent envelopes between endpoints ("this one returns a bare array").
- Filtering/sorting fields passed through unsanitized.
- Breaking changes shipped as "small fixes" without a version or notice.
- Documenting the happy path only; errors are where clients actually suffer.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
