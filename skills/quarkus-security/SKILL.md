---
name: quarkus-security
description: Hardening Quarkus services — OIDC/JWT authentication, @RolesAllowed and programmatic authorization, Bean Validation, parameterized Panache queries, password hashing, CORS and security headers, rate limiting, audit logging, secrets via env/vault, and dependency CVE scanning. Use when adding auth, validating input, managing secrets, or security-reviewing a Quarkus app.
---

# Quarkus Security

Authenticate at the edge, authorize at the resource *and* the data,
validate everything crossing a boundary, and keep secrets out of the repo.
Verify extension names/config keys against your Quarkus version's docs —
security config is exactly where stale snippets hurt.

## Authentication

- Prefer OIDC (quarkus-oidc) with a real identity provider over hand-rolled
  JWT parsing. If JWTs are verified locally (SmallRye JWT), pin issuer,
  audience, and algorithms; reject `alg=none` and unexpected key sources;
  keep clock-skew tolerance small.
- Custom filters (`ContainerRequestFilter` / reactive equivalents) only
  for genuinely custom schemes; set the `SecurityIdentity` properly
  rather than passing principals through thread-locals that break on
  reactive threads.
- Tokens: short-lived access tokens, refresh handled by the IdP, no
  tokens in URLs or logs.

## Authorization

- `@RolesAllowed` / `@Authenticated` / `@PermitAll` on resources —
  default deny: an endpoint with no annotation should be a deliberate,
  reviewed choice, ideally enforced by config (deny-unannotated where
  supported).
- Role checks are not ownership checks: verify the caller may access
  *this* record (tenant/owner scoping in the query itself), or you have
  IDOR with extra steps.
- Programmatic checks via `SecurityIdentity` for contextual rules; test
  denied paths, not just allowed ones.

## Input handling

- Bean Validation on DTOs (`@Valid`, constraints, custom validators for
  domain rules) at the resource boundary; validate again at trust
  boundaries deeper in (messages, files, callbacks).
- Panache/JPQL/native queries parameterized always; sort/filter fields
  allowlisted. Uploads: size limits, content-type sniffing, storage
  outside web root, generated filenames.
- Output encoding handled by the framework for JSON; be careful with any
  HTML rendering, redirects (open-redirect allowlists), and SSRF-prone
  URL fetching (allowlist hosts, block private ranges).

## Passwords and secrets

- If you must store passwords: BCrypt/Argon2 via a maintained library,
  per-user salt (built in), sane cost, constant-time verification path,
  breached-password screening where feasible. Prefer delegating to an IdP.
- Secrets from environment or vault (e.g. HashiCorp Vault extension),
  never in `application.properties` committed to git; rotate on exposure;
  separate credentials per environment with least privilege.

## HTTP hardening

- CORS: explicit origin allowlist (no `*` with credentials), minimal
  methods/headers.
- Security headers: HSTS, `X-Content-Type-Options: nosniff`, frame
  protection, a Content-Security-Policy that fits the app.
- Rate limiting / throttling on auth and expensive endpoints; account
  lockout or progressive delays against credential stuffing, designed so
  attackers can't lock out victims trivially.
- TLS everywhere; secure/HttpOnly/SameSite cookies if cookies are used;
  CSRF protection for cookie-authenticated state changes.

## Audit and dependencies

- Audit log security events (auth success/failure, permission changes,
  sensitive reads/writes) with actor, action, target, outcome, correlation
  id — without logging secrets, tokens, or passwords. Ship logs somewhere
  tamper-evident.
- Scan dependencies and extensions for CVEs in CI (OWASP dependency-check
  or equivalent) and actually triage findings; keep Quarkus platform
  updates flowing — security fixes ride the platform BOM.

## Pitfalls

- `@PermitAll` by omission; role check without ownership check.
- Hand-rolled crypto/JWT; secrets in properties files or Docker layers.
- Verbose errors leaking stack traces, SQL, or user existence.
- CORS wildcard copied from a tutorial into production.

## Verification gate

- [ ] Unauthenticated and wrong-role requests tested and denied.
- [ ] Ownership/tenant scoping proven with another user's record id.
- [ ] Validation, parameterized queries, upload limits in place.
- [ ] Headers/CORS/rate limits verified on a running instance; CVE scan
      clean or triaged; no secrets in repo or logs.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
