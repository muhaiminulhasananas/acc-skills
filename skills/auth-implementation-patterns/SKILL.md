---
name: auth-implementation-patterns
description: "Implement authentication and authorization correctly — sessions, JWT with rotation, OAuth2/OIDC, RBAC roles and permissions, password handling — with a threat model, a decision step, and a verification gate. Use when building or fixing login, signup, sessions, tokens, social login, roles/permissions, password reset, MFA, or securing an API. Do NOT use for auditing an existing system for vulnerabilities (use security-audit) or for a single quick fact about auth."
---

# Auth Implementation Patterns (Muse)

Build auth that is correct by construction: pick the right model first, implement it in the safe shape, then prove it works before calling it done. The GitHub original this replaces was a flat list of code snippets — no decision step, no threat model, no verification, and several unsafe shapes (refresh tokens never rotated, tokens returned in JSON bodies, no algorithm pinning, no password-reset flow). This version fixes all of that.

## When to use

- Building login, signup, logout, password reset, or email verification.
- Choosing between sessions, JWT, OAuth2/OIDC, or managed auth (Supabase Auth).
- Adding social login (Google, GitHub) or enterprise SSO.
- Adding roles (RBAC), fine-grained permissions, resource ownership, or multi-tenancy.
- Securing a REST or GraphQL API, a Vercel serverless backend, or an Android app (ExampleApp).
- Debugging an auth failure (401/403, expired tokens, CSRF errors, redirect loops).

## When NOT to use

- Auditing a live system for vulnerabilities — use security-audit instead.
- A single quick fact ("what does httpOnly mean?") — answer directly.
- Choosing a password manager or recovering a lost password — never ask for, accept, or retrieve passwords or tokens in chat. Ever.

## The decision table — read before any code

| Situation | Use | Why |
|---|---|---|
| Server-rendered app or first-party web app, one backend | Server-side sessions (Redis/store-backed, httpOnly cookie) | Revocable instantly, no token-in-JS risk, simplest correct shape |
| API consumed by web + mobile, stateless scaling needed | Short-lived JWT access (15 min) + rotating refresh token in httpOnly cookie | Stateless reads, revocation via refresh-token store |
| Users sign in with Google/GitHub, or SSO | OAuth2 + OIDC, then issue your own session/JWT | Never store their password; verify `id_token` server-side |
| the user's stack: Vercel + Supabase | **Supabase Auth first** (GoTrue): email, OAuth, MFA, RLS policies | Managed hashing, rotation, and email flows; RLS is the authorization layer |
| Android app (ExampleApp) | Supabase Auth / Google Sign-In via the SDK; tokens in EncryptedSharedPreferences, never in plain SharedPreferences or logs | No hand-rolled token storage on device |
| Internal admin / a few roles | RBAC (role hierarchy) | Simple, auditable |
| Per-resource rules (ShopExample: a rider sees only their own orders; a shop sees only its own shop) | RBAC + ownership check + tenant scoping on every query | Roles alone leak across tenants |

**Never:** roll your own crypto, store a plain or reversibly-encrypted password, put a JWT in `localStorage`, trust a role claim from the client without a server check, or accept a token without pinning the algorithm and checking `exp`/`iss`/`aud`.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Threat model, pick the auth model from the table above, requirements, effort tier |
| 2. Passwords & sessions | `skills/passwords-sessions/SKILL.md` | Hashing (argon2id/bcrypt), policy, reset + verify flows, session design, cookies, CSRF |
| 3. Tokens & OAuth | `skills/tokens-oauth/SKILL.md` | JWT issue/verify (pinned alg, short life), refresh rotation + revocation, OAuth2/OIDC, Supabase Auth mapping |
| 4. Authorization | `skills/authorization/SKILL.md` | RBAC, permissions, ownership, tenant scoping, middleware order, deny-by-default |
| 5. Hardening & verification | `skills/hardening-verification/SKILL.md` | Rate limiting, lockout, MFA, headers, logging, test checklist, verification gate |

**Routing:** a task that only touches one area runs that phase alone (e.g. "add password reset" → phase 2; "add an admin-only route" → phase 4). A full "build login for ShopExample" runs all five in order. A debugging task starts at phase 1 (scope the symptom) then jumps to the phase that owns the failing piece.

## Effort tiers — scale to the task

| Tier | When | Phases |
|---|---|---|
| quick | One small fix: a cookie flag, a 401 cause, a single middleware | The owning phase only, no verification round beyond its checklist |
| standard | Default: a real feature (login, roles, social login) | All relevant phases, verification gate in phase 5 |
| deep | High-stakes: payment-adjacent auth, multi-tenant data, migration off a legacy auth system | All five phases + phase 5 runs the full adversarial checklist and a migration/rollback plan |

Never run a deep tier on a quick fix. Never present a quick fix as a verified implementation.

## Rules that never bend

- **Secrets stay secrets.** Passwords, tokens, JWT secrets, OAuth client secrets, and Supabase service-role keys never appear in chat, in skill files, in code, in logs, or in a URL. They live in environment variables / the platform secret store (Vercel env vars, Supabase dashboard). If a snippet needs a secret, it reads `process.env.*` and nothing else. Never ask the user to paste one.
- **Server-side is the truth.** Every authorization check runs on the server (or in a Supabase RLS policy). Client-side checks are UX only.
- **Deny by default.** A route with no auth middleware is a bug. New routes start closed; access is granted explicitly.
- **Short-lived access, rotating refresh.** Access tokens ≤ 15 minutes. Refresh tokens rotate on every use, are stored hashed server-side, and are revoked on logout, password change, and "log out everywhere".
- **Never claim what wasn't run.** No "auth works" without the phase-5 checklist actually executed against the running code: login, wrong password, expired token, reused refresh token, wrong-role access, cross-tenant access. Untested items are listed as untested, not passed.
- **Approval before any outward action.** No email/message sent, no account created, no deployment, no secret rotated without the user's explicit approval for that action.
- **Token discipline.** Fixed budgets, explicit stop conditions, no endless retries. If a provider (Supabase, Google OAuth) rate-limits or rejects, stop, report the exact error, and wait for direction.
- **the user's context.** His stack is Vercel + Supabase; prefer Supabase Auth + RLS over hand-rolled auth. ExampleApp is Kotlin/Android — auth guidance there uses the SDK, never a hand-rolled token store. ShopExample is multi-tenant (customers, riders, shops, admins) — tenant scoping is mandatory, not optional. Exam/study explanations go in Bengali when the work is for his HSC preparation; auth code and checklists stay in English.

## Reference

- `references/patterns.md` — the corrected pattern library (JWT with rotation, sessions, OAuth callback, RBAC, permissions, ownership, password handling). Every phase reads the section it implements; the original's unsafe shapes are called out inline with the fix.

## Worked example

**Task:** "Add login + rider role to ShopExample." Scoping picks Supabase Auth (email + Google), RLS policies per tenant, roles `customer / rider / shop_owner / admin`. Passwords-sessions defines the reset/verify email flows (Supabase handles them; the phase verifies the redirect URLs and templates). Tokens-oauth maps the Supabase JWT claims (`sub`, `app_metadata.role`) to server checks and the Android SDK session. Authorization writes the RLS policies and the `requireRole` / `requireOwnership` middleware with tenant scoping (the tenant id is looked up server-side from the verified user id, never taken from the request body). Hardening-verification runs the checklist: wrong password, expired session, rider reading another rider's orders (must 403), refresh reuse (must revoke the whole family), and reports exactly what passed and what was not run.
