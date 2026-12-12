# laravel-security — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Eloquent Security

_Source area: `SKILL.md`._

**Eloquent Security** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Mass Assignment Protection

_Source area: `SKILL.md`._

**Mass Assignment Protection** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `NEVER`, `GOOD`, `VULNERABLE`, `BETTER`, `StoreUserRequest`, `RedirectResponse`, `is_admin`, `is_verified`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## SQL Injection Prevention

_Source area: `SKILL.md`._

**SQL Injection Prevention** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `GOOD`, `SELECT`, `FROM`, `WHERE`, `VULNERABLE`, `INSERT`, `INTO`, `VALUES`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Attribute Casting

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Attribute Casting**, write the expected behaviour down first in terms of `email_verified_at`, `is_admin`, `json_encode`, `json_decode`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Model Security

_Source area: `SKILL.md`._

**Model Security** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `NEVER`, `SoftDeletes`, `AppServiceProvider`, `remember_token`, `two_factor_secret`, `two_factor_recovery_codes`, `full_name`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## CSRF Protection

_Source area: `SKILL.md`._

**CSRF Protection** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Default Protection

_Source area: `SKILL.md`._

**Default Protection** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `CSRF`, `POST`, `PATCH`, `DELETE`, `VerifyCsrfToken`, `app/Http/Kernel.php`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Excluding Routes (Carefully)

_Source area: `SKILL.md`._

Routing decisions are product decisions: URL shape, loading cost, guard behaviour and error states should be chosen deliberately. For **Excluding Routes (Carefully)**, write the expected behaviour down first in terms of `CSRF`, `VerifyCsrfToken`, `app/Http/Middleware/VerifyCsrfToken.php`, then implement to that note. Keep guards cheap and side-effect free; heavy data belongs in resolvers or component-level loading with a visible pending state.

## CSRF with JavaScript

_Source area: `SKILL.md`._

**CSRF with JavaScript** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `CSRF`, `TOKEN`, `POST`, `csrf_token`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## XSS Prevention

_Source area: `SKILL.md`._

Start **XSS Prevention** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Blade Templating Security

_Source area: `SKILL.md`._

**Blade Templating Security** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `SAFE`, `DANGEROUS`, `NEVER`, `GOOD`, `VULNERABLE`, `JavaScript`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Safe HTML Handling

_Source area: `SKILL.md`._

**Safe HTML Handling** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `AllowedSchemes`, `composer require`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## JavaScript Context Escaping

_Source area: `SKILL.md`._

Treat the API contract as versioned and observable: stable field names, explicit error shapes, timeouts, and provenance (source, retrieval time, freshness) on every response you consume or produce.. For **JavaScript Context Escaping**, write the expected behaviour down first in terms of `SAFE`, `DANGEROUS`, `JavaScript`, `json_encode`, then implement to that note. 

## HTTP Headers for XSS Protection

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **HTTP Headers for XSS Protection**, write the expected behaviour down first in terms of `DENY`, `SecurityHeaders`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).
