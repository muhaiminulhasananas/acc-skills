---
name: laravel-security
description: Laravel security review — production config, authentication (Sanctum/session), authorization policies, Eloquent mass-assignment and SQL-injection safety, CSRF/XSS, file uploads, rate limiting, CORS, and secure deployment. Use when auditing or hardening a Laravel app.
---

# Laravel Security

Review in layers: configuration, identity, authorization, data handling,
browser protections, deployment. A finding needs a location and a fix, not
just a category name.

## Production configuration
`APP_DEBUG=false`, strong `APP_KEY` (rotating it invalidates sessions/encrypted
data — plan), HTTPS enforced with HSTS at the proxy/app, secure + httpOnly +
sameSite session cookies, `.env` never committed, `config:cache` in prod.
Validate required env at boot so misconfiguration fails loudly, not open.

## Authentication
- Web: built-in session auth with login throttling, email verification where
  it matters, password hashing via `Hash` (bcrypt/argon2), breached-password
  checks (`Password::defaults()` rules) for new credentials.
- API: Sanctum tokens with abilities (scopes), expiration, and revocation on
  logout/password change; Passport only when full OAuth2 is required. Tokens
  stored hashed, shown once, never logged.
- 2FA for privileged accounts; session invalidation on password change.

## Authorization
Policies/Gates for every model action; authorize in controllers/Form Requests
*and* scope queries (`$user->orders()`) so listing endpoints cannot leak.
Route-model binding is not authorization. Test the 403 paths, including
ID-swapping another user's resource id.

## Data layer
- Mass assignment: explicit `$fillable`, pass only `$request->validated()`.
- SQL injection: query builder/Eloquent bindings always; `whereRaw` only with
  bound parameters, never string interpolation of input. Order-by columns
  from user input go through an allowlist.
- Casts for types; encrypted casts for sensitive fields at rest where needed.

## Browser protections
CSRF token on state-changing web routes (exclusions justified per route,
typically signed webhooks with signature verification instead). Blade `{{ }}`
escaping by default; `{!! !!}` only for sanitized HTML with a named sanitizer.
Security headers (CSP, X-Content-Type-Options, frame protection) via
middleware. CORS: explicit origins, credentials only with exact origins.

## Input, uploads, abuse
Form Request validation everywhere input enters. Uploads: validate mime by
content, random filenames, store outside web root or on object storage,
serve via controller/signed URLs, size limits, virus scanning where risk
warrants. Rate-limit auth, password reset, and expensive endpoints; queue
and throttle outbound mail.

## Example finding format
"[High] `OrderController@show` binds any order id without policy check —
authenticated users can read others' orders. Fix: `$this->authorize('view',
$order)` + test with a second user expecting 403."

## Pitfalls
- `APP_DEBUG=true` or exposed `.env`/`storage` in production.
- Authorization checked in Blade (hidden button) but not on the endpoint.
- Sanctum tokens with `*` abilities and no expiry.

## Verification gate
Negative tests pass (403/401/429 where expected); `composer audit` clean or
findings triaged; debug off and headers present on the deployed response;
upload of a disguised script is rejected; secrets absent from repo and logs.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)
- [references/deep-04.md](references/deep-04.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- Laravel Security Best Practices
- When to Activate
- Production Configuration
- Essential Production Settings
- Environment File Security
- HTTPS Enforcement
- Authentication
- Sanctum (API Token Authentication)
- Password Security
- Session Management
- Authorization
- Gates
- Policies
- Middleware Authorization
- Eloquent Security
- Mass Assignment Protection
- SQL Injection Prevention
- Attribute Casting
- Model Security
- CSRF Protection
- Default Protection
- Excluding Routes (Carefully)
- CSRF with JavaScript
- XSS Prevention
- Blade Templating Security
- Safe HTML Handling
- JavaScript Context Escaping
- HTTP Headers for XSS Protection
- Input Validation
- Form Request Validation
- Custom Validation Rules
- API Security
- Rate Limiting
- API Authentication — Sanctum vs Passport
- CORS Configuration
- File Upload Security
- Validation
- Secure Storage
- Dependencies and Secrets
- Composer Security
- Secret Management
- Queue Security
- Logging Security Events
- Quick Security Checklist
- Related Skills
