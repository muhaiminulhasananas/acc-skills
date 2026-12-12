---
name: django-security
description: Harden Django applications — production settings, authentication and authorisation, CSRF/XSS/SQL-injection defences, file-upload safety, API throttling, secrets handling, and security logging. Use when reviewing Django auth, permissions, input handling, or deployment configuration.
---

# Django Security

Django's defaults are strong; most breaches come from turning them off, misconfiguring production, or trusting user input in the gaps Django doesn't cover. Work this list against the actual settings and code, not intentions.

## Production settings (verify, don't assume)

`DEBUG=False`, explicit `ALLOWED_HOSTS`, `SECRET_KEY` from environment (rotated if ever committed), HTTPS enforced with HSTS, secure + HttpOnly session/CSRF cookies, `X-Content-Type-Options`/frame protections via SecurityMiddleware, and `manage.py check --deploy` clean or every warning explained in writing.

## Authentication

- Custom user model early; strong password validators; Argon2/bcrypt hasher preferred where available.
- Session cookie flags set, session expiry sane, password reset tokens single-use and expiring (Django's are — don't roll your own).
- Login throttling/lockout and generic error messages (no user-enumeration oracle).
- MFA for admin/staff accounts; admin URL obscurity is not a control.

## Authorisation

Authentication answers "who", permissions answer "may they, on this object". Check object-level permission in every view/API action — the classic IDOR is a detail view fetching by ID without scoping to the requester. Prefer querysets pre-scoped to the user so forgetting a check fails closed. Role checks in one place (permission classes/mixins), tested with a matrix of role × action.

## Injection & XSS

- ORM parameterises; raw SQL only with bound parameters, never string formatting of user input. Audit `.extra()`, `RawSQL`, and f-string queries specifically.
- Templates autoescape — `|safe`/`mark_safe` on user-influenced data is a vulnerability until proven sanitised with a real sanitiser; use `format_html` for composed markup.
- Content-Security-Policy header to blunt XSS impact; test it doesn't break the app in report-only first.

## CSRF

Middleware on, tokens in forms/AJAX headers. `@csrf_exempt` requires a written justification and an alternative defence (token auth + SameSite); exempting "because the frontend was hard" is how CSRF ships.

## File uploads

Validate extension *and* content type, cap size, store outside the web root / on separate domain or object storage, serve with safe content disposition, randomise stored names. Never execute or render uploaded files as code/templates. Scan where the threat model warrants.

## APIs & secrets

Throttling per user/IP on auth and expensive endpoints; token auth over session for cross-origin APIs with CORS allow-listed narrowly (never reflect arbitrary origins with credentials). Secrets in env/secret manager, `.env` gitignored, example file with dummy values only. Rotate anything that touched a repo, log, or screenshot.

## Logging & response

Log auth events, permission denials, and admin actions — without passwords/tokens/PII beyond need. Alert on spikes. Know the incident basics before you need them: how to rotate `SECRET_KEY` (invalidates sessions), revoke tokens, and force password resets.

## Verification gate

`check --deploy` clean · permission matrix tests pass including IDOR cases · grep audit for `mark_safe`, `csrf_exempt`, raw SQL formatting, `DEBUG=True` · upload tests with disguised files · dependency audit (`pip-audit`) clean or accepted.

## Pitfalls

Object fetched by ID without owner scoping · `|safe` on user content · CORS `*` with credentials · secrets in settings.py · security by hidden admin URL.

## Reference files

Load the reference that matches the sub-task; the main skill above is the map, these carry the depth.

- `references/input-uploads-api.md`
- `references/settings-and-auth.md`
