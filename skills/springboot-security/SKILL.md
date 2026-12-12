---
name: springboot-security
description: Secure Spring Boot services with Spring Security — filter-chain design, authentication, object-level authorization, CSRF and CORS decisions, security headers, secrets, rate limiting, and dependency scanning. Use when adding auth, exposing endpoints, or reviewing a Spring service's security posture.
---

# Spring Boot Security

Spring Security is powerful and unforgiving: a misordered filter or a
permissive matcher quietly opens the application while everything looks
configured. Design deny-by-default, verify with tests that attempt the
forbidden request, and treat every endpoint as public until proven guarded.

## Filter chain design

```java
@Bean
SecurityFilterChain api(HttpSecurity http) throws Exception {
  return http
      .csrf(csrf -> csrf.disable()) // stateless bearer-token API; see CSRF below
      .sessionManagement(s -> s.sessionCreationPolicy(STATELESS))
      .authorizeHttpRequests(auth -> auth
          .requestMatchers("/actuator/health", "/api/public/**").permitAll()
          .requestMatchers("/api/admin/**").hasRole("ADMIN")
          .anyRequest().authenticated())
      .oauth2ResourceServer(oauth -> oauth.jwt(Customizer.withDefaults()))
      .build();
}
```

- Matchers are evaluated in order; put specific rules before broad ones and
  end with `anyRequest().authenticated()` (or `denyAll()` for internal APIs).
- Prefer the framework's OAuth2 resource-server support over hand-rolled JWT
  parsing. If you must write a filter, validate signature, issuer, audience,
  and expiry, and fail closed on any parsing surprise.
- Actuator endpoints are an attack surface: expose only health/info publicly,
  lock the rest behind admin auth or a separate management port.

## Authorization: roles are not enough

Role checks answer "is an admin"; most breaches are "is *this* user allowed
to touch *this* record". Enforce object-level checks in the service layer
(ownership, tenant, membership) so every entry point inherits them, and use
method security (`@EnableMethodSecurity`, `@PreAuthorize`) as a second layer:

```java
@PreAuthorize("@access.canEditOrder(#orderId, authentication)")
public OrderSummary update(long orderId, UpdateOrder req) { ... }
```

Return 404 rather than 403 for other tenants' resources where existence
itself is sensitive. Test the negative cases explicitly with
`@WithMockUser` and real tokens in integration tests.

## Authentication details

- Passwords: BCrypt or Argon2 via `PasswordEncoder`; never reversible or
  fast-hash storage. Login and reset endpoints get rate limiting, lockout or
  backoff, and enumeration-resistant responses.
- Sessions (browser apps): `HttpOnly`, `Secure`, `SameSite` cookies; rotate
  session id on login; invalidate on logout and password change.
- Tokens: short-lived access tokens, refresh rotation with reuse detection,
  revocation path for compromise. Clock skew and expiry are validated, not assumed.

## CSRF and CORS — decide from the auth model

- Cookie-authenticated browser app: keep CSRF protection on (the default);
  SPAs use the cookie-token repository pattern deliberately.
- Pure bearer-token API with no cookie auth: CSRF can be disabled because
  browsers do not attach the header automatically. The moment cookie auth is
  also accepted on those routes, that reasoning collapses.
- CORS: exact origin allowlist, credentials only with named origins, minimal
  methods/headers, configured in the security chain — never `*` with
  credentials, never reflected origins.

## Input, output, and data

- Bean Validation on every request DTO; size limits on bodies and uploads;
  upload content sniffed, stored outside the web root, served safely.
- Parameterized queries only (derived methods, bound `@Query` parameters).
  Sort fields and column names from user input go through an allowlist —
  they cannot be bound as parameters.
- Security headers via the framework defaults plus a CSP fitted to the app;
  frame options and referrer policy set explicitly.
- Logs and error responses carry no passwords, tokens, or personal data;
  `ProblemDetail` bodies stay generic for 5xx.

## Secrets and dependencies

Secrets from environment or a vault integration; `application.yml` holds
placeholders only. Rotate database and signing credentials on a schedule and
on suspicion. Scan dependencies in CI (OWASP Dependency-Check, Snyk, or
equivalent), fail on known exploitable CVEs, and keep Spring Boot/Security
on supported versions — security fixes do not backport forever.

## Rate limiting and abuse

Limit by IP and by account on auth, reset, OTP, search, and export endpoints;
return `429` with `Retry-After`. If behind a proxy, only trust forwarded
headers when the proxy is configured to overwrite them and Spring's
forwarded-headers strategy is set accordingly — otherwise clients spoof
their IP and the limiter is decorative.

## Pitfalls

- `permitAll` on a broad pattern added for one public endpoint, opening siblings.
- Authorization only in the controller while a second path (batch job, admin
  API, GraphQL resolver) reaches the same service unchecked.
- Hand-rolled JWT verification missing audience/issuer checks.
- CSRF disabled "because the frontend complained" in a cookie-auth app.
- Tests that only prove the happy path; no test attempts the forbidden call.

## Verification gate

- [ ] Deny-by-default chain; matcher order reviewed; actuator locked down
- [ ] Object-level authorization in services, negative tests passing
- [ ] Password hashing, token lifecycle, session flags correct for the model
- [ ] CSRF/CORS decisions match the actual auth mechanisms accepted
- [ ] Validation, parameterized queries, upload and header rules in place
- [ ] Secrets externalized; dependency scan in CI; rate limits on abuse paths

## Reference

Detailed material: `references/security-config-details.md` — read it when implementing or reviewing in depth.
