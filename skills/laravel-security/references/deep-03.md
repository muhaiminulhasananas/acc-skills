# laravel-security — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Input Validation

_Source area: `SKILL.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Input Validation**, write the expected behaviour down first, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Form Request Validation

_Source area: `SKILL.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. Validate on the client for speed of feedback and again on the server for truth. Applied to **Form Request Validation**, the concrete surface is `2MB`, `StorePostRequest`, `FormRequest`, `strip_tags`.

## Custom Validation Rules

_Source area: `SKILL.md`._

**Custom Validation Rules** is where this skill earns its keep: forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. The identifiers that pin it down are `StrongPassword`, `NotBlacklistedDomain`, `preg_match`, `in_array`, `app/Rules/StrongPassword.php`, `app/Rules/NotBlacklistedDomain.php`. Validate on the client for speed of feedback and again on the server for truth.

## API Security

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **API Security**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Rate Limiting

_Source area: `SKILL.md`._

Start **Rate Limiting** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `1 minute`, `RouteServiceProvider`, `RateLimiter`, `PostController`, `AuthController` must keep their documented meaning.

## API Authentication — Sanctum vs Passport

_Source area: `SKILL.md`._

Start **API Authentication — Sanctum vs Passport** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `24 hours`, `PostController`, `config/sanctum.php`, `composer require` must keep their documented meaning.

## CORS Configuration

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **CORS Configuration**, write the expected behaviour down first in terms of `CORS_ALLOWED_ORIGINS`, `NEVER`, `allowed_methods`, `allowed_origins`, `allowed_origins_patterns`, `allowed_headers`, `exposed_headers`, `max_age`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## File Upload Security

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **File Upload Security**, write the expected behaviour down first, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Validation

_Source area: `SKILL.md`._

Forms are a state machine, not a bag of fields: pristine/dirty, touched, valid/invalid, submitting, and server-rejected states all need deliberate handling. For **Validation**, write the expected behaviour down first in terms of `MIME`, `10MB`, `min_width`, `min_height`, `max_width`, `max_height`, then implement to that note. Validate on the client for speed of feedback and again on the server for truth.

## Secure Storage

_Source area: `SKILL.md`._

**Secure Storage** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION`, `AWS_BUCKET`, `AWS_URL`, `AWS_ENDPOINT`, `AWS_USE_PATH_STYLE_ENDPOINT`, `AES256`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Dependencies and Secrets

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Dependencies and Secrets**, write the expected behaviour down first, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Composer Security

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Composer Security**, the concrete surface is `composer update`, `composer audit`, `composer why-not`.

## Secret Management

_Source area: `SKILL.md`._

**Secret Management** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `NEVER`, `APP_KEY`, `DB_PASSWORD`, `STRIPE_KEY`, `SANCTUM_TOKEN_PREFIX`, `--secret-id`, `AppServiceProvider`, `secure_password`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Queue Security

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Queue Security**, write the expected behaviour down first in terms of `AppServiceProvider`, `RateLimiter`, `ProcessPaymentJob`, `ShouldQueue`, `ShouldBeEncrypted`, `InteractsWithQueue`, `SerializesModels`, `RateLimited`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).
