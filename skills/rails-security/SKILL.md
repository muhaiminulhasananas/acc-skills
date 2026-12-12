---
name: rails-security
description: Ruby on Rails (7.1+/8.x) security practice — production config, authentication and account recovery, authorization by scoping, strong parameters, SQL injection, XSS/CSP, CSRF, file uploads, API security, credentials, and dependency scanning. Use when writing or reviewing Rails auth, input handling, uploads, APIs, or deployment configuration.
---

# Rails Security

Rails ships strong defaults; most Rails breaches come from opting out of
them or from authorization gaps the framework can't guess. Work the
boundaries: who is this, what may they touch, what did they send, what
do we render back.

## Production configuration

`force_ssl`, secure cookies, HSTS; `filter_parameter_logging` extended to
your sensitive fields (tokens, passwords, PII) so logs don't become the
leak. Host authorization configured, error pages generic (no stack
traces or SQL to users), secrets in encrypted credentials / env — never
in the repo, never in client-visible config.

## Authentication

- Use the framework generator or a maintained library (Devise etc.)
  rather than hand-rolling password storage: bcrypt/argon2 digests,
  secure token generation, session rotation on login/privilege change.
- Login responses must not reveal whether an email exists — same message
  and comparable timing for unknown user vs wrong password. Rate-limit
  login and recovery endpoints; lockout/backoff designed so attackers
  can't trivially lock out victims.
- Account recovery: single-use, expiring, high-entropy tokens; invalidate
  sessions on password reset; notify the account holder of security
  changes. MFA where the risk profile warrants it.

## Authorization

Scope through the owner so unauthorized records are simply not found:

```ruby
# Bad: any signed-in user can load any invoice
@invoice = Invoice.find(params[:id])
# Good: 404 for other people's records
@invoice = current_account.invoices.find(params[:id])
```

Add a policy layer (Pundit-style or plain objects) when rules outgrow
scoping; default-deny, exempt public actions explicitly, and test denied
cases for every role — including the "logged in but not owner" case that
IDOR exploits.

## Input: parameters, SQL, XSS, CSRF

- Strong parameters with explicit permit lists; a crafted request must
  not set `admin`, `account_id`, or balance fields. Never `permit!`.
- SQL: bind parameters / ActiveRecord query interface always; string
  interpolation into `where`/`order` is injection. Allowlist sortable/
  filterable columns.
- XSS: ERB escapes by default — treat `html_safe`/`raw` as a code-review
  alarm requiring sanitization of the exact content. Set a
  Content-Security-Policy that fits the app; sanitize rich text with an
  allowlist sanitizer.
- CSRF: keep `protect_from_forgery` on for cookie-authenticated actions;
  token-auth APIs use a different, deliberate strategy — don't disable
  protection controller-wide to fix one endpoint.

## File uploads

Validate content type by sniffing, not the client's claim; enforce size
limits; store via Active Storage with generated keys (no user-controlled
paths — traversal); serve downloads through authorized controllers or
signed, expiring URLs. Direct uploads bypass your controller, so verify
the blob (type, size, ownership) before attaching it to a record, and
authenticate the direct-upload endpoint itself. Scan/antivirus and
image-processing sandboxing where threat model requires.

## APIs and boundaries

- Authenticate every endpoint (token/session), authorize per record,
  rate-limit, paginate, and serialize explicit fields — rendering a whole
  model ships columns added later, including sensitive ones.
- Treat webhooks, imports, background-job arguments, and admin tools as
  untrusted boundaries: verify signatures, validate shapes, least-privilege
  credentials for integrations.
- SSRF: user-supplied URLs fetched server-side need host allowlists and
  private-range blocking. Redirects: allowlist destinations.

## Dependencies

`bundler-audit` / Dependabot-style scanning in CI, Rails and gem updates
applied promptly (security releases are the priority), unused gems
removed. Brakeman in CI for static checks, findings triaged not muted.

## Pitfalls

- Authorization by hiding links; `find` without scoping.
- `html_safe` on user content; CSRF disabled "temporarily".
- Mass assignment via permissive params; secrets in logs or repo.
- Uploads trusted by extension; direct-upload endpoint left public.

## Verification gate

- [ ] Denied-path tests: unauthenticated, wrong role, not-owner (IDOR).
- [ ] Params permitted explicitly; queries parameterized; output escaped.
- [ ] Uploads sniffed, limited, authorized; CSP/headers present in prod.
- [ ] Dependency + Brakeman scans clean or triaged; secrets external.

## References
- `references/controls-in-detail.md` — production config, auth/recovery, authorization, params, SQLi, XSS/CSP, CSRF, uploads, API, secrets, boundaries, scanning, checklist.
- `references/worked-examples.md` — PR review method, invoice/upload examples, decision table, gate.
