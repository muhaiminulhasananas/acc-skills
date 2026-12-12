# Core depth: Laravel security beyond the checklist

## Production posture

`APP_ENV=production`, `APP_DEBUG=false`, a real `APP_KEY` generated per
environment and never shared, HTTPS enforced at the edge and in URL
generation, secure/httponly/samesite session cookies, encrypted session
payload where the driver allows. Validate required environment
variables at boot so a misconfigured deploy fails immediately instead
of serving with a fallback secret. `.env` never enters version control;
`.env.example` carries placeholders only.

## AuthN/AuthZ separation

Authentication answers "who", policies/gates answer "may they, on this
record". Check authorisation in policies per model, not by role checks
scattered in controllers. Sanctum for first-party SPA/mobile tokens
(abilities scoped narrowly, expiration set, revocation on password
change); Passport only when full OAuth2 delegation is genuinely
needed. Regenerate the session on login and privilege change; hash
passwords with bcrypt/argon2 via the framework, enforce a sane
password policy, and throttle login attempts.

## Data-layer defences

`$fillable` allow-lists, never `$guarded = []`; feed models
`$request->validated()`, never `$request->all()`. Eloquent bindings
everywhere; raw queries only with bound parameters and a comment
explaining why. Casts for types that must not drift (booleans, dates,
encrypted attributes for secrets at rest). Hide sensitive attributes
from serialisation explicitly.

## Output and browser defences

Blade `{{ }}` escaping by default; `{!! !!}` only for sanitised HTML
with the sanitiser named. Context-aware escaping for JS/URL contexts.
Security headers (CSP, X-Content-Type-Options, frame protection,
referrer policy) via middleware. CSRF tokens on every state-changing
web route; exclusions only for stateless token APIs, documented.
CORS allow-list per environment, never `*` with credentials.

## Uploads, APIs, operations

Validate uploads by MIME sniffing and extension allow-list, store
outside the web root or on a private disk, randomise names, cap size
(e.g. images 2MB, documents 10MB as starting points), scan where risk
warrants. Rate-limit APIs per user/IP with stricter limits on auth
endpoints. `composer audit` in CI, dependencies updated on a cadence,
security events logged to a dedicated channel without secrets, backups
encrypted and restore-tested.

## Verification

- [ ] Debug off, key set, cookies secure in production config.
- [ ] Negative tests: unauthorised user cannot view/edit another's record.
- [ ] Mass-assignment probe cannot set privileged columns.
- [ ] Upload of a disguised script is rejected or inert.
- [ ] Audit script reports no critical/high findings.
