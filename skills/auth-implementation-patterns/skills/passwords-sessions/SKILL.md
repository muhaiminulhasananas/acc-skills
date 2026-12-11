---
name: passwords-sessions
description: "Use when implementing password handling or session auth: hashing, password policy, reset and verification flows, server-side sessions, secure cookies, and CSRF protection."
---

# Passwords & Sessions (Auth Implementation, Phase 2)

Your job: passwords and sessions done safely. You implement (or specify, for managed auth) the credential layer only. Tokens, OAuth, and roles belong to later phases.

## What you receive

The phase-1 plan: auth model, flows needed, threat model, effort tier.

## Steps

### 1. Password hashing — the non-negotiables

- **Algorithm:** argon2id first choice; bcrypt (cost 12) acceptable. Never MD5, SHA-1, plain SHA-256, or a home-made hash. Never encrypt a password reversibly.
- **Storage:** hash + per-password salt only. The plaintext password exists only in memory during the request and is never logged, never stored, never returned.
- **Verification:** constant-time compare (`argon2.verify` / `bcrypt.compare`). Login failure messages are identical for "no such user" and "wrong password" — never reveal which.
- **On Supabase Auth:** do not hash anything yourself — Supabase hashes with bcrypt server-side. Your job is to verify the project settings (password minimum length, leaked-password protection ON) and record them. On Android (ExampleApp) there is no password code at all — the SDK handles it.

### 2. Password policy — enforce server-side

- Minimum 12 characters; check against a breached-password list (e.g. Have I Been Pwned k-anonymity API) on signup and password change. Client-side strength meters are hints only.
- No forced rotation, no "must contain 3 of 4 character classes" theatre — length + breach check beats complexity rules.
- Rate-limit the change/reset endpoints (see phase 5 for the numbers).

### 3. Password reset — the flow that is usually broken

1. User submits an email → always respond "If an account exists, a reset link was sent" (same message, same timing, whether or not the account exists).
2. Generate a random token (≥ 32 bytes from a CSPRNG), store only its **hash** with an expiry of ≤ 1 hour and single-use; email the link.
3. On use: hash the presented token, compare, check expiry and single-use, then let the user set a new password — and **revoke all sessions and refresh tokens** for that user (phase 3).
4. Never put the token in a log, never accept a reset token as a login token, never let the reset link stay valid after use.

### 4. Email verification

Same shape as reset: random token, hashed at rest, ≤ 24 h expiry, single-use. Unverified accounts cannot perform sensitive actions (orders, payouts, admin) even if they can log in.

### 5. Sessions (only if the phase-1 pick is session-based)

- **Store:** server-side (Redis / database). The cookie holds an opaque session id only — never user data, never a role.
- **Cookie:** `httpOnly`, `secure` in production, `SameSite=Lax` (or `Strict` where the UX allows), `Path=/`, short `Max-Age` with sliding renewal, and a `__Host-` prefix when the app runs on a single host.
- **Lifecycle:** regenerate the session id on login (fixation defence); destroy server-side on logout and clear the cookie; absolute timeout (e.g. 24 h) plus idle timeout (e.g. 30 min for admin).
- **Reference:** `references/patterns.md` §2 (Express + Redis session, corrected).

### 6. CSRF (session auth only)

- `SameSite` is a layer, not the defence: add a synchroniser token (or `Origin`/`Referer` check) on every state-changing request. JWT-in-`Authorization`-header designs do not need CSRF tokens — say which case applies and why.

## Return contract

Return exactly this, nothing else:

- **implemented:** what was built/changed, file paths and line ranges.
- **hashing:** algorithm + cost, or "managed by Supabase Auth" with the project settings verified.
- **policy:** the enforced rules (length, breach check) and where they are enforced.
- **flows:** reset and verification flow states (token storage, expiry, single-use, revocation on reset) — or "managed by Supabase Auth" with redirect URLs verified.
- **session_design:** store, cookie flags, timeouts, regeneration — or "N/A (JWT model)".
- **csrf:** the defence in place, or "N/A (Bearer-token model)" with the reason.
- **not_done:** anything from the plan this phase did not cover, with the reason.
- **secrets_used:** env-var names only, never values.

## Rules

- No plaintext password ever leaves the request handler. No password, hash, or token in logs, error messages, or chat.
- Never invent a secret: if a session secret or pepper is missing, name the env var and stop that piece as blocked.
- Budget: at most 2 implementation passes on any one flow, then report. A third pass needs the orchestrator's say-so.
- If the phase-1 pick was Supabase Auth, this phase verifies settings and flows — it does not write hashing code.
