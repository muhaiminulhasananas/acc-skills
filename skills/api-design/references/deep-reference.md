# API Design — Deep Reference

Worked detail behind the main skill: concrete shapes, decision tables,
implementation sketches in three stacks, and a review procedure.

## 1. Resource modelling checklist (detail)

For each proposed endpoint, answer in writing before coding:

1. What noun does it name, and is that noun plural, lowercase, kebab-case
   (`team-members`, not `team_members`, `teamMembers`, or `team-member`)?
2. Who owns it? Ownership nesting (`/users/{id}/orders`) is justified only
   when the child cannot exist or be addressed without the parent and the
   parent scopes authorization. Otherwise flatten and filter
   (`/orders?customer_id=…`).
3. Is any segment a verb? The only tolerated verbs are action
   sub-resources for transitions that are not field updates:
   `POST /orders/{id}/cancel`, `POST /auth/login`, `POST /auth/refresh`.
   If you find `get`, `create`, `fetch`, `list` in a path, the resource
   model is wrong.
4. Can the same resource be reached by two different URLs? Pick one
   canonical form; aliases double the authorization and caching surface.
5. Are identifiers opaque and non-sequential for public APIs? Sequential
   IDs invite enumeration; opaque IDs plus per-resource authorization
   checks are defence in depth, not a substitute for each other.

## 2. Status-code decision table

| Situation | Code | Notes |
|---|---|---|
| Read/update succeeded, body returned | 200 | Default success |
| Resource created | 201 + `Location` | Body = created resource |
| Success, nothing to return (typical DELETE) | 204 | No body at all |
| Body unparseable / malformed JSON | 400 | Not 422 — syntax, not semantics |
| No/invalid credentials | 401 | Include `WWW-Authenticate` where apt |
| Authenticated, not permitted | 403 | Or 404 to avoid existence leaks |
| Resource absent (or hidden) | 404 | Same shape either way |
| Duplicate / state conflict (email taken, already cancelled) | 409 | Machine code distinguishes sub-cases |
| Well-formed but semantically invalid | 422 | Field-level `details` |
| Rate limit exceeded | 429 + `Retry-After` | Standard error shape |
| Unexpected server fault | 500 | Generic message; log detail server-side |
| Upstream dependency failed | 502 | Distinguish from your own bug |
| Temporary overload/maintenance | 503 + `Retry-After` | Clients may retry later |
| Version/endpoint retired | 410 | After the announced sunset date |

Worked anti-pattern corrections: `200 {"success":false}` forces every
client to parse bodies for control flow — use the status line. A
validation failure returning 500 pages the on-call for a client mistake —
return 400/422 with field details. A create returning 200 without
`Location` makes clients guess the new URL — return 201 + `Location`.

## 3. Envelope variants, decided explicitly

- **Envelope (`data`/`meta`/`links`)**: best for public/partner APIs.
  Collections carry `meta` (total, page, per_page, total_pages for
  offset; has_next, next_cursor for cursor) and `links`
  (self/next/last) so clients never construct pagination URLs by hand.
- **Flat**: resource body directly; errors still use the error object;
  status code distinguishes. Fine internally, but pagination metadata
  then needs headers or a wrapper anyway — decide before the second
  list endpoint appears.
- Whichever you pick, a bare array from one endpoint and an envelope
  from another is a defect. Contract tests should assert the envelope
  on every route.

Example collection response (offset): data array of two users, meta
`{total:142, page:1, per_page:20, total_pages:8}`, links self/next/last
with fully-formed query strings. Example error: code
`validation_error`, message for humans, details array entries
`{field, code, message}` — e.g. email/invalid_format, age/out_of_range
(0–150). Clients branch on `code`, forms attach `details` to fields.

## 4. Pagination worked detail

Offset: `GET /users?page=2&per_page=20` → `LIMIT 20 OFFSET 20` ordered
by a stable key. Costs grow with offset (the server scans and discards),
and concurrent inserts shift rows between pages (duplicates/skips).

Cursor: encode the last seen sort tuple, e.g. base64 of
`{"id":143}`-style payload, fetch `LIMIT 21` when page size is 20; the
extra row proves `has_next` without a count query, and its key becomes
`next_cursor`. Requirements often missed:

- Sort must be total: add the primary key as tiebreaker, and the cursor
  predicate must compare the full tuple `(created_at, id)`.
- Cursors are opaque and must be validated; a forged cursor must never
  widen access — authorization filters apply on every page regardless.
- Changing filters mid-pagination invalidates the cursor; either bind
  filter state into the cursor or document that clients restart.

Choice table: admin dashboards/small sets (<10k rows) → offset;
infinite scroll/feeds/large or public datasets → cursor; search results
→ offset (users expect page numbers); public APIs → cursor default,
offset optional. Always cap `per_page`/`limit` server-side (e.g. max
100) and clamp rather than error where the contract says so.

## 5. Filtering, sorting, search, sparse fields

- Equality: `?status=active&customer_id=abc-123`.
- Ranges via bracket operators: `?price[gte]=10&price[lte]=100`,
  `?created_at[after]=2025-01-01`. Define the operator set
  (gte/lte/gt/lt/after/before/ne/in) once, document it, reject others.
- Multi-value: comma-separated `?category=electronics,clothing` —
  define escaping if values can contain commas.
- Nested: dot notation `?customer.country=US` only for documented paths.
- Sorting: `?sort=-created_at` descending; multiple keys
  `?sort=-featured,price,-created_at`. Allowlist sortable fields; an
  unlisted field is a 400, not a silent ignore or a raw column name in
  SQL.
- Search: `?q=wireless+headphones` for full-text; field search
  (`?email=alice`) is just a filter — don't build two mechanisms.
- Sparse fieldsets: `?fields=id,name,email`, optionally
  `&include=customer.name` for expansions. Add only when payload size is
  measured to hurt; they multiply cache keys and contract variants.

Security note: every filter/sort/field name is client input. Map through
an allowlist to columns; never interpolate into query text.

## 6. Auth, authorization, rate limiting detail

Bearer tokens in the `Authorization` header for user sessions; API keys
(`X-API-Key`) for server-to-server. Never in URLs (logs, referers,
browser history). Authorization patterns, both needed: resource-level
ownership (load order, compare owner, 403/404 if mismatch) and
role-based gates on destructive routes (admin-only DELETE). Check
authorization after authentication on every request — including
paginated continuations and action endpoints.

Rate-limit headers on success (`X-RateLimit-Limit`,
`X-RateLimit-Remaining`, `X-RateLimit-Reset` as epoch seconds, or the
standardized `RateLimit` fields); on excess, 429 + `Retry-After: 60`
and error code `rate_limit_exceeded` with a human message naming the
wait. Reference tiers to adapt, not copy blindly: anonymous 30/min per
IP; authenticated 100/min per user; premium 1000/min per API key;
internal 10000/min per service. Limits must be enforced in a shared
store (gateway/Redis) or they multiply by instance count. Decide and
document whether limits are fixed-window, sliding, or token-bucket —
clients retry differently against each.

## 7. Versioning and deprecation procedure

URL versioning (`/api/v1/…`) is explicit, routable, cacheable; header
versioning (`Accept: application/vnd.myapp.v2+json`) keeps URLs clean
but is forgettable and harder to test in a browser. Pick one.

Procedure: start at v1 and do not create v2 until a breaking change
forces it. Maintain at most two active versions (current + previous).
Deprecation: announce (six months' notice is the public-API norm), add
`Sunset: Sat, 01 Jan 2026 00:00:00 GMT` headers, monitor per-version
usage, contact remaining consumers, return 410 after sunset.
Non-breaking (no new version): adding response fields, optional query
parameters, new endpoints, new error codes for new cases. Breaking (new
version): removing/renaming fields, changing types or semantics,
changing URL structure, changing auth, tightening validation. State in
the contract that clients must ignore unknown fields — that sentence is
what makes additive change safe.

## 8. Implementation sketches (own implementations)

TypeScript/Next.js shape: parse body, validate with a schema (Zod
`safeParse`), map issues to `{field: path.join("."), message, code}`
with status 422; on success create and return 201 with `Location`
header and `{data}` body. Python/DRF shape: separate create serializer
(email, name max 100) from read serializer (id, email, name,
created_at), `IsAuthenticated` permission, `is_valid(raise_exception)`,
201 + Location. Go/net-http shape: decode JSON (400 `invalid_json` on
failure), validate (422), map domain errors explicitly (email-taken →
409 `email_taken`, default → 500 `internal_error` with no detail), set
Location, write 201 envelope. The invariant across stacks: boundary
validation, deliberate domain-error→status mapping, envelope, Location.

## 9. Review procedure and verification

Walk a new endpoint through: naming convention; method semantics
(including idempotency and `Idempotency-Key` support for retryable
POSTs such as payments/orders); status codes per the table above;
schema validation at the boundary; standard error shape with stable
codes; pagination present and capped on lists; authentication required
or explicitly public; per-resource authorization; rate limit configured
and advertised; no leaked internals (stack traces, SQL); field-naming
consistency with sibling endpoints; OpenAPI updated with examples and
error responses. Then verify behaviourally: contract tests assert shape
+ status for success and each error class; a second tenant's token
cannot read the first tenant's resource (403/404); deep pagination
stays fast; unknown-field tolerance demonstrated by an old client
fixture. Ship only when all of that is evidence, not intention.
