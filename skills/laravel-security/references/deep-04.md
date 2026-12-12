# laravel-security — detailed reference 4

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Logging Security Events

_Source area: `SKILL.md`._

Start **Logging Security Events** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `SecurityLogger`, `storage_path`, `array_merge`, `user_id`, `user_agent`, `failed_login_attempt`, `password_change`, `role_change` must keep their documented meaning.

## Quick Security Checklist

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Quick Security Checklist**, write the expected behaviour down first in terms of `APP_DEBUG=false`, `APP_KEY`, `php artisan key:generate`, `$fillable`, `$guarded = []`, `@csrf`, `$request->all()`, `composer audit`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Related Skills

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Related Skills**, write the expected behaviour down first in terms of `laravel-patterns`, `backend-patterns`, `laravel-tdd`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).
