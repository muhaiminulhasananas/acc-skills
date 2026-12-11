---
name: auth-security
description: "Use when adding or fixing Node.js authentication and security: JWT access and refresh tokens, bcrypt passwords, role checks, security headers, CORS, and secret handling."
---

# Auth & Security (Node.js Backend Patterns, Phase 4)

Your job: make sure only the right person reaches the right data, and that secrets never leak. You write auth middleware, the auth service, role checks, and the security configuration. You write no routes and no business logic.

## What you receive

The scaffolding, routing, and errors-data returns (framework, routes, error classes, repository surface for users).

## Steps

### 1. Passwords — bcrypt, nothing else

- Hash with `bcrypt.hash(password, 10)` at registration; compare with `bcrypt.compare` at login. Never store a plaintext password, never log one, never return one — services strip `password` from every user object before it leaves the service layer.
- Reject passwords shorter than 8 characters at the Zod schema level. Login failures return the same generic message ("Invalid credentials") whether the email or the password was wrong — the response must not reveal which one failed.

### 2. JWT — short access token, rotating refresh token

- Access token: 15 minutes, signed with `JWT_SECRET`. Refresh token: 7 days, signed with `REFRESH_TOKEN_SECRET` — a different secret, never the same value.
- Payload carries `userId`, `email`, and `roles: string[]`. The original wshobson code checked `req.user?.roles` in its `authorize` middleware while its `JWTPayload` type had no `roles` field — the check could never pass under TypeScript strict mode. Fix it: `roles` is part of the payload type and part of the token issued at login. See `references/patterns.md`.
- Refresh flow: verify the refresh token, look the user up, issue a new access token. A refresh token that fails verification returns `401 Unauthorized` with no detail about why.
- Never put a JWT secret, a password, or a token into source code, logs, or chat. Secrets come from env only.

### 3. Middleware — `authenticate`, then `authorize`

- `authenticate` reads `Authorization: Bearer <token>`, verifies it, attaches `req.user`, calls `next()`. Missing token → `UnauthorizedError("No token provided")`. Bad token → `UnauthorizedError("Invalid token")`. It never sends a response directly.
- `authorize(...roles)` runs after `authenticate` and checks `req.user.roles` against the required roles. Not authenticated → 401. Wrong role → `ForbiddenError` (403), never 401 — 401 means "who are you", 403 means "you are not allowed".
- Apply `authenticate` per route group (for example all `/orders` routes), and `authorize("admin")` only where an admin is genuinely required. A route with no auth middleware is a deliberate, recorded decision — name it in the return.

### 4. Security headers and CORS — explicit, never permissive

- `helmet()` on, with defaults, in every environment.
- CORS origin is an explicit list from `ALLOWED_ORIGINS` in env. The original's Fastify example used `origin: true` (reflect any origin) — that is a defect in production and must not be copied. `origin: "*"` is forbidden in production.
- Rate limiting on auth routes comes from phase 2 — verify it is wired to login and refresh before returning.

### 5. Security checklist — run it and report each line pass/fail

1. No secret in source, logs, or committed files (grep for `JWT_SECRET`, `password = "`, `apiKey` literals).
2. All request input validated by schema (phase 2 schemas cover every route).
3. CORS explicit, helmet on.
4. Auth middleware on every route except the named public ones.
5. Errors leak no internals in production (phase 3 gate re-checked here).
6. Dependencies: `npm audit` run, and any critical finding named with its fix or its accepted-risk reason.

## Verification gate

Before returning, confirm: (a) `npx tsc --noEmit` passes; (b) login with a wrong password returns 401 with the generic message; (c) a request with no token returns 401; (d) a request with a valid token but the wrong role returns 403; (e) the security checklist above is reported line by line. Any line that fails is named, not skipped.

## Return contract

Return to the orchestrator:

- `auth_flow:` register → login → access token → refresh, with lifetimes and secrets used (names only, never values).
- `middleware:` which routes carry `authenticate`, which carry `authorize(...)`, and which public routes were deliberately left open.
- `checks:` the five verification results (wrong password, no token, wrong role, checklist, typecheck), quoted.
- `audit:` `npm audit` result and any critical finding.
- `gaps:` security work still open, with the reason.
