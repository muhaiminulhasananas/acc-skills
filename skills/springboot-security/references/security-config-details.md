# Security Config Details (springboot-security reference)

## Authentication options compared
| Model | Fits | Key risks |
| --- | --- | --- |
| OAuth2 resource server (JWT) | APIs, microservices | audience/issuer validation, key rotation, revocation lag |
| Opaque tokens + introspection | APIs needing instant revocation | introspection latency/availability |
| Session cookies | browser apps | CSRF, session fixation, cookie flags |
| OAuth2 login (authorization code) | browser SSO | redirect URI validation, state/PKCE |
Prefer framework support (`oauth2ResourceServer`, `oauth2Login`) over
hand-rolled filters. Hand-rolled JWT filter checklist: signature algorithm
pinned (no `none`, no alg confusion), issuer, audience, expiry with small
clock skew, key source trusted and rotatable, fail closed, no auth on
parse errors, authentication cleared appropriately per request.

## Authorization layering
1. URL rules in the filter chain (coarse: public/authenticated/admin).
2. Method security `@PreAuthorize`/`@PostAuthorize` (role + SpEL checks).
3. Service-layer object checks (ownership/tenant) — the layer that cannot
   be bypassed by adding a new controller.
4. Database row-level security where supported (defense in depth).
Deny by default at every layer; new endpoints start authenticated.

## Password and credential storage
`BCryptPasswordEncoder(12)` class cost tuning, or Argon2id via Spring's
encoder factories; `DelegatingPasswordEncoder` for algorithm migration.
Never log credentials; breach-password screening on registration/reset
where feasible; lockout/backoff plus CAPTCHA after thresholds on login.

## Headers configuration shape
```java
http.headers(h -> h
    .contentSecurityPolicy(csp -> csp.policyDirectives("default-src 'self'"))
    .frameOptions(f -> f.sameOrigin())        // or deny, per embedding needs
    .referrerPolicy(r -> r.policy(NO_REFERRER))
    .httpStrictTransportSecurity(hsts -> hsts.includeSubDomains(true)));
```
Spring defaults cover several headers; set CSP and referrer policy
explicitly, test header presence in integration tests.

## CORS configuration shape
```java
@Bean CorsConfigurationSource cors() {
  var cfg = new CorsConfiguration();
  cfg.setAllowedOrigins(List.of("https://app.example.com"));
  cfg.setAllowedMethods(List.of("GET","POST","PUT","DELETE"));
  cfg.setAllowedHeaders(List.of("Authorization","Content-Type"));
  cfg.setAllowCredentials(true);
  cfg.setMaxAge(3600L);
  var source = new UrlBasedCorsConfigurationSource();
  source.registerCorsConfiguration("/api/**", cfg);
  return source;
}
```
Exact origins only; `allowedOriginPatterns` with credentials deserves the
same scrutiny as reflection. Configure in the security chain so preflight
and error responses behave consistently.

## CSRF decision table
| Auth accepted on route | CSRF needed? |
| --- | --- |
| Session cookie | Yes — default token repository; SPA cookie pattern deliberate |
| Bearer header only | No — browsers do not attach it automatically |
| Both cookie and bearer | Yes for the cookie path; do not disable globally |
State-changing GET endpoints are defects under every row.

## Secrets configuration
```yaml
spring:
  datasource:
    url: ${DB_URL}
    username: ${DB_USER}
    password: ${DB_PASSWORD}   # placeholder only; value from env/vault
```
Vault/secret-manager integration for rotation and audit; no credentials in
git history (scan; rotate on exposure). Signing keys managed with rotation
and kid-based selection.

## Rate limiting details
Bucket4j-style token bucket per IP/account/endpoint class; 429 +
`Retry-After`; log and alert on bursts; limits stricter on auth/reset/OTP.
Client IP only from `getRemoteAddr()` with forwarded-header handling
configured behind a trusted proxy; raw `X-Forwarded-For` is spoofable.
Distributed deployments need shared limiter state (gateway or Redis-backed)
or per-instance limits multiplied by instance count — know which you have.

## Dependency and platform hygiene
OWASP Dependency-Check / Snyk / Dependabot in CI; fail builds on exploitable
high/critical CVEs with documented, expiring exceptions; Spring Boot and
Security on supported versions; base images patched; actuator endpoints
secured or on a management port; error responses generic; logs free of
secrets/PII; file uploads size/type/sniffing constrained, stored outside
web root, scanned where shared.

## Security test matrix
Anonymous→protected 401; user→admin 403; other-tenant object 404/403;
expired/tampered token 401; CSRF-less cookie POST 403; CORS preflight from
evil origin rejected; headers present; rate limit 429; upload spoof rejected.

## Worked shapes

### Method security
```java
@Configuration
@EnableMethodSecurity
class MethodSecurityConfig {}

@RestController
@RequestMapping("/api/admin")
class AdminController {
  @PreAuthorize("hasRole('ADMIN')")
  @GetMapping("/users")
  List<UserDto> listUsers() { return users.findAll(); }

  @PreAuthorize("@authz.isOwner(#id, authentication)")
  @DeleteMapping("/users/{id}")
  ResponseEntity<Void> deleteUser(@PathVariable Long id) {
    users.delete(id);
    return ResponseEntity.noContent().build();
  }
}
```

### Validated DTO vs unvalidated
```java
// Insecure: no validation, entity returned directly
@PostMapping("/users") User create(@RequestBody UserDto dto) { ... }

// Secure: constrained record, validated, DTO response, 201
public record CreateUser(
    @NotBlank @Size(max = 100) String name,
    @NotBlank @Email String email,
    @NotNull @Min(0) @Max(150) Integer age) {}

@PostMapping("/users")
ResponseEntity<UserDto> create(@Valid @RequestBody CreateUser req) {
  return ResponseEntity.status(HttpStatus.CREATED).body(users.create(req));
}
```

### Query parameterization
```java
// Insecure: concatenated native query
@Query(value = "SELECT * FROM users WHERE name = '" + name + "'", nativeQuery = true)
// Secure: bound parameter
@Query(value = "SELECT * FROM users WHERE name = :name", nativeQuery = true)
List<User> findByName(@Param("name") String name);
// Secure: derived query (auto-parameterized)
List<User> findByEmailAndActiveTrue(String email);
```
Sort properties from user input cannot be bound: allowlist-map them.

### Password encoding
```java
@Bean PasswordEncoder passwordEncoder() { return new BCryptPasswordEncoder(12); }
// register: userRepository.save(new User(email, encoder.encode(rawPassword)));
// login: encoder.matches(raw, storedHash) — never compare hashes manually
```

### Stateless API chain fragment
```java
http.csrf(csrf -> csrf.disable())  // only when no cookie auth is accepted
    .sessionManagement(s -> s.sessionCreationPolicy(STATELESS))
    .authorizeHttpRequests(a -> a
        .requestMatchers("/api/public/**").permitAll()
        .requestMatchers("/api/admin/**").hasRole("ADMIN")
        .anyRequest().authenticated());
```

### File upload checks
Size cap at framework and service level; content-type sniffing; extension
allowlist; generated storage names outside web root; virus scan when files
are shared; download via controller with safe headers, never direct path
from user input.

### Logging/PII rules
Structured JSON logs; redact tokens/passwords/PAN; user IDs over emails in
logs where feasible; security events (login failure, role change, token
revocation) logged with outcome and source.
