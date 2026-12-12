# Quarkus security — deep reference

Companion to SKILL.md: authentication (JWT/OIDC/basic/custom), authorization,
validation, injection prevention, password hashing, CORS, secrets, rate
limiting, headers, audit logging, dependency scanning, and test matrix.

## Authentication choices

| Mechanism | Use when | Notes |
|---|---|---|
| OIDC (Keycloak/Auth0/Entra) | user-facing apps, SSO | `quarkus-oidc`; tokens validated against IdP JWKS |
| MicroProfile / SmallRye JWT | service-to-service, self-issued tokens | `mp.jwt.verify.*`; you own key management |
| Basic auth | internal tools, simple APIs | only over HTTPS; prefer token auth |
| Custom filter | legacy schemes, API keys | implement carefully, test failure paths |

OIDC config shape (secrets from env, never committed):
```properties
quarkus.oidc.auth-server-url=${OIDC_ISSUER}
quarkus.oidc.client-id=${OIDC_CLIENT_ID}
quarkus.oidc.credentials.secret=${OIDC_CLIENT_SECRET}
quarkus.oidc.application-type=service
```
JWT verification:
```properties
mp.jwt.verify.publickey.location=publicKey.pem
mp.jwt.verify.issuer=https://issuer.example.com
mp.jwt.verify.audiences=my-api
```
Validate issuer, audience, expiry, and signature — accepting any well-formed
JWT is the classic breach. Rotate keys via JWKS/kid; clock-skew leeway small
(≤60s). Custom `ContainerRequestFilter` auth: fail closed (401) on parse
errors, use constant-time comparison for API keys, never log credentials.

Unauthenticated vs forbidden: 401 = not authenticated, 403 = authenticated
but not allowed. Do not leak which usernames exist via differing login
errors/timing.

## Authorization

Declarative first: `@RolesAllowed("admin")`, `@Authenticated`,
`@PermitAll`/`@DenyAll` on resource methods/classes; default-deny posture —
endpoints without annotations should be reviewed, and
`quarkus.http.auth.permission.*` policies can enforce path-based rules.
Programmatic when ownership matters:

```java
@Inject SecurityIdentity identity;
if (!identity.hasRole("admin") && !order.ownerId().equals(identity.getPrincipal().getName()))
    throw new ForbiddenException();
```

Role checks alone do not stop IDOR: every object access verifies the caller
may touch *that* object (owner/tenant scoping in the query itself is best —
`find("id = ?1 and ownerId = ?2", id, callerId)`). Multi-tenant: tenant id
comes from the token, never from a client-supplied header/body field.

## Input validation

Bean Validation on DTOs at the boundary, `@Valid` on parameters:
```java
public record CreateUserDto(
    @NotBlank @Size(max = 100) String name,
    @Email @NotBlank String email,
    @Size(min = 12, max = 128) String password) {}
@POST public Response create(@Valid CreateUserDto dto) { … }
```
Constraints: `@NotBlank/@NotNull`, `@Size`, `@Pattern`, `@Min/@Max`,
`@Positive`, nested `@Valid` for child objects, validation groups for
create-vs-update. Custom validators (`ConstraintValidator`) for cross-field
rules (end after start, checksum digits). Validation failures → 400 with
field errors, no stack traces, no echoing of rejected secrets. Validate
again at domain layer for invariants DTOs cannot express; never trust
client-side validation. File uploads: size caps, content-type sniffing,
store outside web root with generated names.

## Injection prevention

Panache parameterized queries are safe by default:
`User.find("email", email)`, `find("name = ?1", name)`,
`list("status = :s", Parameters.with("s", status))`. Native/JPQL strings
built by concatenation are the vulnerability — always bind parameters,
including for `ORDER BY` (allow-list sort fields; identifiers cannot be
bound). Same discipline for LDAP, XPath, shell commands (avoid shell;
`ProcessBuilder` with argument arrays), and log injection (strip CRLF from
user input before logging). Output encoding: framework templates escape by
default — audit any raw-HTML opt-outs.

## Passwords

BCrypt via `BcryptUtil.bcryptHash(plain)` / `BcryptUtil.matches(plain, hash)`
(Quarkus Elytron security utils) or Argon2 where available. Never plaintext,
never fast hashes (MD5/SHA) for passwords, never reversible encryption.
Cost factor tuned so hashing ≈250ms on production hardware; rehash on login
when parameters increase. Password policy: length ≥12, allow paste and
password managers, check against breached-password lists, no arbitrary
composition rules. Reset tokens: random, single-use, short expiry, hashed at
rest. Prefer delegating identity to OIDC entirely — no passwords to store.

## CORS

```properties
quarkus.http.cors=true
quarkus.http.cors.origins=https://app.example.com
quarkus.http.cors.methods=GET,POST,PUT,DELETE
quarkus.http.cors.headers=Content-Type,Authorization
quarkus.http.cors.exposed-headers=Content-Disposition
quarkus.http.cors.access-control-allow-credentials=true
quarkus.http.cors.access-control-max-age=24H
```
Explicit origins only; `*` with credentials is invalid/dangerous, and
reflecting arbitrary `Origin` defeats the control. CORS is a browser
control, not authorization — non-browser clients ignore it.

## Secrets

No secrets in `application.properties` or git. Environment variables
(`${DB_PASSWORD}`) as the floor; Vault (`quarkus-vault`) or cloud secret
manager for rotation/audit: `quarkus.vault.url`, Kubernetes auth role
(`quarkus.vault.authentication.kubernetes.role`), dynamic DB credentials
where supported. Config sources order and `%prod.` profiles keep dev values
out of production. Rotate on personnel change and on any suspected exposure;
scan repos/history for committed secrets (gitleaks) in CI. Datasource
username/password, OIDC secret, JWT private key, and API keys all count.

## Rate limiting & brute force

Limit public/auth endpoints per account + IP (token bucket, e.g. Guava
`RateLimiter.create(100.0)` as a starting shape; distributed limits need
Redis/gateway). Login: progressive delay/lockout + CAPTCHA after failures,
alerting on credential-stuffing patterns. Never trust `X-Forwarded-For`
directly — clients spoof it; use the actual remote address, or forwarded
headers only behind a trusted proxy with
`quarkus.http.proxy.proxy-address-forwarding=true` and a known proxy chain.
Return 429 with `Retry-After`. Also cap request body size and timeouts
(slow-loris), and paginate list endpoints (max page size enforced server-side).

## Security headers & transport

HTTPS everywhere in production (HSTS once certain), TLS at the edge or in
Quarkus with modern protocols. Response filter setting:
`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` (or CSP
`frame-ancestors`), `Content-Security-Policy` as strict as the app allows,
`Strict-Transport-Security: max-age=31536000; includeSubDomains`,
`Referrer-Policy`, `X-XSS-Protection: 1; mode=block` (legacy),
`Content-Disposition` for downloads. Cookies: `Secure; HttpOnly;
SameSite=Lax/Strict`; CSRF tokens for cookie-authenticated state-changing
endpoints (bearer-token APIs are not CSRF-exposed the same way, but
SameSite still helps).

## Audit logging

Log security events, not secrets: authentication success/failure, permission
denials, sensitive reads/writes (`auditService.logAccess("sensitive-data",
"READ")` with actor, resource, outcome, timestamp, correlation id). Structured
JSON logs shipped off-box; audit trail tamper-evident/append-only where
regulated. Alert on anomalies (failure spikes, privilege changes). PII in
logs minimized and retention defined.

## Dependency & extension scanning

```bash
mvn org.owasp:dependency-check-maven:check     # or Gradle dependencyCheckAnalyze
mvn quarkus:dependency-tree                    # inspect what is actually pulled in
./mvnw quarkus:list-extensions                 # audit installed extensions
```
Fail CI on known-exploited/high CVEs with a documented suppression process
(expiry-dated, justified) rather than blanket ignores. Keep Quarkus and JDK
on supported versions; subscribe to security advisories; rebuild images for
base-image CVEs even when app code is unchanged.

## Best-practice checklist

HTTPS; JWT/OIDC stateless auth; `@RolesAllowed` + ownership checks; Bean
Validation everywhere; BCrypt; Vault/env secrets; parameterized queries;
headers; rate limits; audit; CVE scanning; least-privilege DB user; CORS
allow-list; error responses without internals.

## Test matrix (verification)

- No token → 401; expired/wrong-issuer/wrong-audience token → 401.
- Valid token, wrong role → 403; right role, someone else's object → 403/404.
- Invalid DTOs (blank, oversized, bad email, nested invalid) → 400 field errors.
- Injection probes in search/sort params return data or 400, never rows leaked.
- Login throttling triggers; `X-Forwarded-For` spoof does not reset limits.
- Headers present on success *and* error responses; CORS preflight only for
  allow-listed origins.
- Secrets absent from repo/image (`gitleaks`, image history); dependency
  scan gate passes or suppressions are current.
