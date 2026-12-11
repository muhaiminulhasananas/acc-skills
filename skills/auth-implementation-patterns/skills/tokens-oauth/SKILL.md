---
name: tokens-oauth
description: "Use when implementing JWT access/refresh tokens, token rotation and revocation, OAuth2/OIDC social login, or Supabase Auth token handling."
---

# Tokens & OAuth (Auth Implementation, Phase 3)

Your job: tokens that expire, rotate, and can be killed — and OAuth that never trusts the client. You own JWT issue/verify, refresh rotation, and the OAuth2/OIDC flows.

## What you receive

The phase-1 plan (auth model, clients, flows) and the phase-2 output (session design if any, revocation hooks).

## Steps

### 1. JWT — issue correctly

- **Access token:** ≤ 15 minutes, minimal claims only (`sub`, `iat`, `exp`, plus `iss`/`aud` when there is more than one consumer). Never put a password, a secret, or sensitive personal data in a claim. Never put the role in the token and trust it alone — phase 4 re-checks the role server-side on sensitive routes.
- **Signing:** pin the algorithm (`algorithms: ["HS256"]` for HMAC, `RS256` with a key pair for multi-service). Never accept `alg: none`, never let the token choose its own algorithm, never use the same secret for access and refresh tokens.
- **Verify:** signature + `exp` + `iss`/`aud` + algorithm, every time, on the server. A failed verify is a 401 with a generic message — never leak why (expired vs invalid) to the client beyond what the client needs to trigger a refresh.
- **Transport:** `Authorization: Bearer` header, or an httpOnly cookie. **Never `localStorage` / `sessionStorage`** — that is an XSS away from account takeover.
- **Reference:** `references/patterns.md` §1 (corrected: rotation, pinned algorithm, httpOnly refresh cookie).

### 2. Refresh tokens — rotation is mandatory

The original this skill replaces stored refresh tokens without rotating them — a stolen refresh token then worked forever. The correct shape:

1. Refresh token: random opaque string (CSPRNG, ≥ 32 bytes), stored **hashed** server-side with `userId`, `expiresAt` (≤ 7–30 days), and a **family id**.
2. On use: verify, then **rotate** — issue a new access token AND a new refresh token, invalidate the old one, keep the same family id.
3. **Reuse detection:** if an already-rotated refresh token is presented again, the token was stolen — revoke the **entire family** immediately and log a security event.
4. Refresh token travels in an httpOnly, `Secure`, `SameSite=Lax` cookie — never in a JSON body, never in a URL (URLs land in logs, history, and `Referer` headers).
5. Logout revokes the token; "log out everywhere" and password change revoke the whole family set.

### 3. OAuth2 / OIDC — delegate, then verify

- **Flow:** Authorization Code + PKCE for web and mobile. Never the Implicit flow; never store the provider's access token as your session.
- **Callback:** exchange the code server-side, verify the `id_token` (signature, `iss`, `aud` = your client id, `exp`, `nonce`), then find-or-create the local user and issue **your own** session/token. Set the token in an httpOnly cookie on redirect — never in the redirect URL.
- **State + PKCE:** `state` (CSRF) and `code_verifier` are mandatory on every authorization request; verify both on callback.
- **Scopes:** request the minimum (`openid profile email` for Google). Do not request scopes the app does not use.
- **Provider failure:** if the provider is down or the user denies consent, the login fails cleanly with a message — the app never falls back to an unverified identity.

### 4. Supabase Auth mapping (the user's stack)

- Email + OAuth providers are configured in the Supabase dashboard, never in code. The client SDK holds the session; the server reads the JWT from the `Authorization` header and verifies it against the project's JWKS.
- **Do not** hand-roll JWT issue/verify when Supabase Auth is the pick — phase 1 decides this; if it picked Supabase, this phase maps claims (`sub`, `app_metadata`, `user_metadata`) to the app's user/role model and documents the refresh behaviour the SDK already provides.
- **Android (ExampleApp):** tokens live in `EncryptedSharedPreferences` via the SDK; never in plain `SharedPreferences`, never in logs, never in a WebView URL.

## Return contract

Return exactly this, nothing else:

- **implemented:** what was built/changed, file paths and line ranges.
- **access_token:** lifetime, claims, algorithm (pinned), transport.
- **refresh_token:** storage (hashed), lifetime, rotation rule, reuse-detection rule, transport (httpOnly cookie).
- **revocation:** what revokes what (logout, password change, log-out-everywhere, reuse detection).
- **oauth:** providers, flow (code + PKCE), state/nonce handling, scopes, callback behaviour.
- **supabase_mapping:** if applicable — provider config location, claim mapping, SDK session handling; else "N/A".
- **not_done:** anything from the plan this phase did not cover, with the reason.
- **secrets_used:** env-var names only, never values.

## Rules

- No token, secret, or code verifier in logs, error messages, URLs, or chat. Env-var names only.
- Never weaken the shape to make a demo work (no `alg: none`, no refresh-in-body, no token-in-URL "just for now") — a shortcut that ships is a vulnerability.
- Budget: at most 2 implementation passes on any one flow, then report.
- If OAuth client credentials do not exist yet, name what the user must create (provider, redirect URI) and stop that piece as blocked — never ask him to paste a client secret.
