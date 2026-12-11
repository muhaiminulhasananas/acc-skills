# Django Web Security Checklist

Load this file when the scope includes a Django app. Load it ALONGSIDE
`python-web-security.md` (shared Python rules — injection, auth,
authorisation, secrets, deserialisation, dependencies). Each item carries
the original rule ID so a finding can cite it.

## 1. Deployment settings

- **Look for:** Django's development server in production; `DEBUG = True`
  in production; a weak, committed, or never-rotated `SECRET_KEY`.
  (`DJANGO-DEPLOY-001`, `DJANGO-DEPLOY-002`, `DJANGO-CONFIG-001`)
- **Fix:** a production WSGI/ASGI server; `DEBUG = False` in production;
  a strong `SECRET_KEY` from the environment only, rotated if it was ever
  committed. Keep settings in the documented settings-management pattern
  (dev/prod split), not one file with live secrets.

## 2. Host, proxy, HTTPS, and sessions

- **Look for:** `ALLOWED_HOSTS = ["*"]` (or an env var that expands to
  `*`) in production; `SECURE_PROXY_SSL_HEADER` misconfigured so the app
  trusts a Host or scheme header from anyone; session/CSRF cookies without
  secure attributes on a TLS deployment; CSRF cookie settings left at
  defaults without a deliberate choice. (`DJANGO-HOST-001`,
  `DJANGO-PROXY-001`, `DJANGO-HTTPS-001`, `DJANGO-SESS-001`,
  `DJANGO-SESS-002`)
- **Fix:** `ALLOWED_HOSTS` lists only the real hosts (Django uses Host for
  URL construction — a fake Host enables CSRF, cache poisoning, and
  poisoned email links). Configure proxy trust to match the real reverse
  proxy. On TLS: `Secure`, `HttpOnly`, `SameSite` cookies. Decide the CSRF
  cookie settings deliberately (`HttpOnly` on the CSRF cookie has
  trade-offs — record the choice).

## 3. CSRF, XSS, and templates

- **Look for:** a state-changing view with cookie auth and no CSRF
  protection; unescaped user data in templates or HTML generation;
  untrusted template source strings rendered. (`DJANGO-CSRF-001`,
  `DJANGO-XSS-001`, `DJANGO-TEMPLATE-001`)
- **Fix:** CSRF protection on every cookie-authenticated mutation; rely on
  Django's template auto-escaping and never mark untrusted data safe;
  never render an untrusted template string.

## 4. SQL, commands, uploads, paths, redirects

- **Look for:** raw SQL with string interpolation; shell commands built
  from user input; uploads saved under a user-controlled name/path;
  static/media confusion that exposes user files or code; `next` /
  `return_to` / `redirect` params used unchecked. (`DJANGO-SQL-001`,
  `DJANGO-CMD-001`, `DJANGO-UPLOAD-001`, `DJANGO-PATH-001`,
  `DJANGO-REDIRECT-001`)
- **Fix:** ORM or parameterised raw SQL only; argument-list subprocess
  calls; validate uploads server-side, store under a random server-side
  name, keep media separate from static; allowlist redirect targets.

## 5. Headers and CSP

- **Look for:** SecurityMiddleware not enabled; clickjacking protection
  missing; no Content Security Policy. (`DJANGO-HEADERS-001`,
  `DJANGO-CSP-001`)
- **Fix:** enable SecurityMiddleware with the essential headers and
  clickjacking protection; deploy a CSP as defence-in-depth.

## 6. Auth, authorisation, and the admin

- **Look for:** passwords stored with a weak hasher or no password policy;
  authorisation that is implicit or inconsistent across views; the Django
  admin exposed to the internet with weak auth or over HTTP.
  (`DJANGO-AUTH-001`, `DJANGO-AUTHZ-001`, `DJANGO-ADMIN-001`)
- **Fix:** Django's secure password hashers with a configured password
  policy; explicit, consistent authorisation on every view; treat the
  admin as a high-value target — strong auth, HTTPS-only, and restrict
  exposure (network allowlist, VPN, or SSO) where possible. Audit
  installed admin extensions and third-party apps for XSS/CSRF exposure.

## 7. Logging and supply chain

- **Look for:** logs or error reports that include secrets; outdated
  Django or security-critical dependencies with known advisories.
  (`DJANGO-LOG-001`, `DJANGO-SUPPLY-001`)
- **Fix:** never log a secret, token, or password; update flagged
  dependencies or record an accepted risk with the reason.
