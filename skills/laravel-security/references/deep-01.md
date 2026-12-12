# laravel-security — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Laravel Security Best Practices

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Laravel Security Best Practices**, write the expected behaviour down first, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## When to Activate

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **When to Activate**, write the expected behaviour down first, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Production Configuration

_Source area: `SKILL.md`._

**Production Configuration** is where this skill earns its keep: configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Essential Production Settings

_Source area: `SKILL.md`._

Start **Essential Production Settings** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Concretely, `APP_ENV`, `APP_DEBUG`, `CRITICAL`, `APP_KEY`, `SESSION_SECURE_COOKIE`, `RuntimeException`, `http_only`, `same_site` must keep their documented meaning.

## Environment File Security

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Environment File Security**, the concrete surface is `NEVER`, `DB_PASSWORD`, `APP_KEY`, `SANCTUM_TOKEN_PREFIX`, `AppServiceProvider`, `RuntimeException`.

## HTTPS Enforcement

_Source area: `SKILL.md`._

Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce. Applied to **HTTPS Enforcement**, the concrete surface is `AppServiceProvider`, `ForceHttps`, `trusted_proxies`, `config/app.php`, `app/Http/Middleware/ForceHttps.php`.

## Authentication

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Authentication**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Sanctum (API Token Authentication)

_Source area: `SKILL.md`._

Start **Sanctum (API Token Authentication)** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `SANCTUM_STATEFUL_DOMAINS`, `APP_URL`, `PHP_URL_HOST`, `SANCTUM_TOKEN_PREFIX`, `parse_url`, `token_prefix`, `abort_unless`, `config/sanctum.php` must keep their documented meaning.

## Password Security

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Password Security**, write the expected behaviour down first in terms of `BCRYPT_ROUNDS`, `RegisterRequest`, `AuthenticatedSessionController`, `SuspiciousLoginNotification`, `config/hashing.php`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Session Management

_Source area: `SKILL.md`._

Start **Session Management** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `SESSION_DRIVER`, `SESSION_LIFETIME`, `SESSION_EXPIRE_ON_CLOSE`, `SESSION_ENCRYPT`, `CRITICAL`, `HOME`, `AuthenticatedSessionController`, `LoginRequest` must keep their documented meaning.

## Authorization

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Authorization**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Gates

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Gates**, write the expected behaviour down first in terms of `AuthServiceProvider`, `RedirectResponse`, `user_id`, `abort_unless`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Policies

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Policies**, write the expected behaviour down first in terms of `PostPolicy`, `HandlesAuthorization`, `AuthServiceProvider`, `is_published`, `user_id`, `created_at`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Middleware Authorization

_Source area: `SKILL.md`._

**Middleware Authorization** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `PostController`, `CheckRole`, `AdminController`, `app/Http/Middleware/CheckRole.php`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).
