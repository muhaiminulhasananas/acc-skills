---
name: hardening-verification
description: "Use last on any auth task: rate limiting, lockout, MFA, security headers, logging, and the verification gate that proves the implementation works before it is called done."
---

# Hardening & Verification (Auth Implementation, Phase 5)

Your job: make auth survive real attackers, then prove it works by running the checks — never by asserting it. No auth task is "done" until this phase's gate passes or its failures are listed as open.

## What you receive

The phase-1 plan and the outputs of phases 2–4 (what was built, where, and the claims each phase makes).

## Steps

### 1. Rate limiting and lockout

- **Login:** max 5 attempts per 15 minutes per account **and** per IP (per-IP alone lets an attacker rotate accounts; per-account alone lets them rotate IPs). After the limit, return 429 with a generic message and the same response time.
- **Reset / verify / OTP endpoints:** same limits, stricter (3–5 per hour per email).
- **General API:** 100 requests/minute per authenticated user as a baseline; tune from real traffic, not from a guess.
- **Lockout:** temporary (15–30 min) with exponential back-off; never permanent lockout (that is a denial-of-service on the user). Use a shared store (Redis) so limits survive restarts and scale across instances.
- **Timing:** login responses take the same time for valid and invalid users — always run the hash compare even when the user does not exist (compare against a dummy hash).

### 2. MFA

- **TOTP (authenticator app)** as the baseline second factor for admin and sensitive accounts; backup codes (single-use, hashed at rest) for recovery.
- Enrolment requires the user to prove the factor works before it is marked active. Disabling MFA requires the current password + a fresh MFA code.
- On Supabase Auth: enable MFA in the dashboard and verify the enrolment flow; on Android use the SDK's MFA APIs. Never SMS as the only factor.

### 3. Security headers and transport

- HTTPS everywhere (HSTS on the API domain); cookies `Secure` in production.
- `Content-Security-Policy` (no inline scripts where avoidable), `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (or `strict-origin-when-cross-origin`), `Permissions-Policy` minimal.
- CORS: explicit allow-list of origins, credentials only for those origins. `Access-Control-Allow-Origin: *` with credentials is a bug.

### 4. Logging and alerts — without leaking secrets

- Log security events: successful/failed logins, password changes, MFA enrolment, token-reuse detection, role changes, log-out-everywhere. Log user id, IP, timestamp, outcome — never passwords, tokens, hashes, or OTP codes.
- Alert (to the user, by email) on: login from a new device/location, password change, MFA change. The alert itself needs no approval to describe — sending it needs the app's normal notification path, and any new outward message needs the user's approval first.

### 5. The verification gate — run it, don't assert it

Run every check below against the **running** code (local dev server, preview deployment, or the Android app — whichever the task targets). Record PASS / FAIL / NOT RUN for each. A check that was not run is NOT RUN, never "passed".

| # | Check | Expected |
|---|---|---|
| 1 | Login with correct credentials | 200 + session/token issued |
| 2 | Login with wrong password | 401, identical message and timing to unknown-user login |
| 3 | Access a protected route with no credentials | 401 |
| 4 | Access with an expired access token | 401, refresh flow recovers |
| 5 | Reuse an already-rotated refresh token | 401 + whole token family revoked + security event logged |
| 6 | Access an admin route as a normal user | 403 |
| 7 | Access another user's resource (ownership) | 403 |
| 8 | Access another tenant's data (ShopExample: rider A reads rider B's orders) | 403 / empty result, never the data |
| 9 | Login 6 times with a wrong password in 15 min | 429 on the 6th |
| 10 | Password reset for a non-existent email | Same message as for a real email |
| 11 | Use a reset token twice / after expiry | Rejected |
| 12 | Change password | Old sessions + refresh tokens revoked |
| 13 | Tampered JWT (changed payload, `alg: none`) | 401 |
| 14 | CSRF: state-changing request without a CSRF token (session model) | Rejected |
| 15 | OAuth callback with a wrong `state` | Rejected |

- **Deep tier adds:** an adversarial re-read of the middleware order, a review of the RLS policies (Supabase) with a cross-tenant test per policy, and a migration/rollback plan if this task replaced a legacy auth system.
- If a check cannot run (no running server, no test user), record it as NOT RUN with the reason and what is needed to run it. Never fake a PASS.

## Return contract

Return exactly this, nothing else:

- **hardening_applied:** rate limits, lockout, MFA state, headers, logging — file paths and line ranges, or "managed by Supabase Auth" with the dashboard settings verified.
- **gate_results:** the table above with PASS / FAIL / NOT RUN per check, plus the evidence (command run, response observed) for each PASS.
- **failures:** every FAIL and NOT RUN, with the cause and the fix or the missing input.
- **verdict:** DONE (all checks PASS) / DONE WITH GAPS (list them) / NOT DONE (list blockers). Never just "done".
- **not_checked:** anything the task's scope left unverified.

## Rules

- Never claim what wasn't run. A report that says "auth works" without the gate table is incomplete — send it back.
- No secrets in logs, evidence, or the report. Env-var names only.
- Budget: the gate runs once per fix round, max 3 rounds, then report the verdict with the remaining failures. Endless re-runs are not a strategy.
- Any outward action (sending a test email, deploying, rotating a secret) needs the user's explicit approval for that action first.
