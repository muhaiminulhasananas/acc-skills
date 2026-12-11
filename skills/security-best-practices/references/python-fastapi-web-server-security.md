# FastAPI Web Security Checklist

Load this file when the scope includes a FastAPI service. Load it
ALONGSIDE `python-web-security.md` (shared Python rules — injection,
auth, authorisation, secrets, deserialisation, dependencies). Each item
carries the original rule ID so a finding can cite it.

## 1. Deployment and docs exposure

- **Look for:** auto-reload / dev-only server modes in production; debug
  mode enabled in production; `/docs`, `/redoc`, and `/openapi.json`
  publicly reachable for an internal/admin API. (`FASTAPI-DEPLOY-001`,
  `FASTAPI-DEPLOY-002`, `FASTAPI-OPENAPI-001`)
- **Fix:** production server mode only, debug off. Disable the docs
  endpoints in production (`docs_url=None`, `redoc_url=None`,
  `openapi_url=None`) or protect them with auth / network allowlists.
  Docs exposure is an information-disclosure amplifier, not obscurity.

## 2. Authentication and JWTs

- **Look for:** an endpoint with no auth dependency; auth enforced
  inconsistently (some routes protected, some not); secrets in URLs;
  passwords stored weakly; JWTs accepted without strict signature,
  issuer, audience, and expiry checks, or JWTs carrying secrets.
  (`FASTAPI-AUTH-001`, `FASTAPI-AUTH-002`, `FASTAPI-AUTH-003`,
  `FASTAPI-AUTH-004`)
- **Fix:** authentication explicit and consistently enforced via
  dependencies on every protected route; standard auth transports only;
  `bcrypt` / `argon2` for passwords; strict JWT validation on every
  request; never put a secret inside a JWT.

## 3. Authorisation — per object, per property

- **Look for:** an endpoint that checks "is logged in" but not "owns this
  object"; a response that includes fields the caller may not see.
  (`FASTAPI-AUTHZ-001`)
- **Fix:** enforce authorisation per object and per property, against the
  session user, before returning or mutating anything.

## 4. Sessions and CSRF

- **Look for:** cookie sessions without secure attributes in production;
  sensitive secrets stored in a signed session cookie; cookie-authenticated
  state-changing requests with no CSRF protection.
  (`FASTAPI-SESS-001`, `FASTAPI-SESS-002`, `FASTAPI-CSRF-001`)
- **Fix:** `Secure` (production TLS only), `HttpOnly`, `SameSite` cookies;
  never store a secret in a session cookie; CSRF-protect every
  cookie-authenticated mutation.

## 5. Validation, mass assignment, and over-exposure

- **Look for:** `await request.json()` / `dict`- or `Any`-typed bodies
  passed straight into a model or a DB write (`Model(**payload)`,
  `db.update(**payload)`); Pydantic models that silently accept unknown
  fields on write endpoints; endpoints that return ORM objects or dicts
  containing internal columns (`password_hash`, `is_admin`).
  (`FASTAPI-VALID-001`, `FASTAPI-RESP-001`)
- **Fix:** explicit Pydantic models with allowlisted fields; reject extras
  on write endpoints. Define response models with only the intended
  fields — separate "create input", "db/internal", and "public output"
  models. Validate and normalise identifiers before using them for access
  control or side effects.

## 6. XSS, templates, headers, CORS, host, proxy

- **Look for:** unescaped user data in HTML responses/templates; untrusted
  template strings rendered (SSTI); missing security headers; CORS `*` or
  reflected origins with credentials; Host header trusted without
  validation; reverse-proxy trust misconfigured. (`FASTAPI-XSS-001`,
  `FASTAPI-SSTI-001`, `FASTAPI-HEADERS-001`, `FASTAPI-CORS-001`,
  `FASTAPI-HOST-001`, `FASTAPI-PROXY-001`)
- **Fix:** escape by default; never render an untrusted template; set
  essential headers in the app or at the edge; CORS explicit and
  least-privilege; validate the Host header in production; configure
  proxy trust to match the real deployment.

## 7. Limits, files, uploads, injection, SSRF, redirects

- **Look for:** no request/multipart size limits; path traversal in file
  serving (`StaticFiles` exposing more than intended); Range-header DoS on
  file endpoints; uploads saved under a user-controlled name; string-built
  SQL; shell commands from user input; `httpx`/`requests` calls with a
  user-controlled URL; user-controlled redirect targets.
  (`FASTAPI-LIMITS-001`, `FASTAPI-FILES-001`, `FASTAPI-FILES-002`,
  `FASTAPI-UPLOAD-001`, `FASTAPI-INJECT-001`, `FASTAPI-INJECT-002`,
  `FASTAPI-SSRF-001`, `FASTAPI-REDIRECT-001`)
- **Fix:** enforce request and multipart limits; serve files from an
  allowlisted base path; bound Range handling; validate uploads
  server-side and store under a random server-side name; parameterised
  queries only; argument-list subprocess calls; allowlist hosts/schemes
  for outbound requests and block localhost/private addresses; allowlist
  redirect targets.

## 8. WebSockets

- **Look for:** a `@app.websocket` endpoint that accepts a connection with
  no auth check; no Origin validation for browser clients; no rate
  limiting on messages. (`FASTAPI-WS-001`)
- **Fix:** authenticate during the handshake and authorise every
  action/message; validate Origin for browser-based clients; rate-limit
  message frequency and close idle/abusive connections. Never rely on a
  query-string token alone without considering leakage and rotation.
