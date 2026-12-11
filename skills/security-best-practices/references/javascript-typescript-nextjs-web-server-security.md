# Next.js Web Security Checklist

Load this file when the scope includes a Next.js app (TypeScript/JavaScript)
— for the user, that is ShopExample on Vercel. Load it ALONGSIDE
`javascript-typescript-web-security.md` (shared web rules) and, when the app
has a React frontend surface, `javascript-typescript-react-web-frontend-security.md`.
Each item carries the original rule ID so a finding can cite it.

## 1. Production mode and deployment

- **Look for:** `next dev` or `NODE_ENV=development` in a production start
  command, a dev-only server exposed to the internet. (`NEXT-DEPLOY-001`)
- **Fix:** production runs `next build` + `next start` (or the managed
  platform equivalent, e.g. Vercel). Dev mode has different error/reporting
  behaviour and is not designed for production exposure.

## 2. Server-only / client boundary — secrets must not reach the browser

- **Look for:** `process.env` used in a `"use client"` module; a secret or
  privileged value passed into client code; `NEXT_PUBLIC_` on anything
  secret. (`NEXT-SECRETS-001`, `NEXT-SECRETS-002`)
- **Fix:** secrets are read server-side only, inside Route Handlers / Server
  Actions / server components. `NEXT_PUBLIC_*` values are public — inlined
  into the browser bundle at build time. If a secret reached the client,
  rotate it.

## 3. Authentication on every protected action — including middleware gaps

- **Look for:** a Route Handler (`app/**/route.ts`, `pages/api/**`) or a
  Server Action (`"use server"`) that reads/writes data with no auth check;
  a `proxy.ts` / `middleware.ts` `matcher` that does not cover `/api/*` or
  some route groups; a denylist-style matcher. (`NEXT-AUTH-001`, `NEXT-AUTH-002`)
- **Fix:** enforce auth server-side for every protected action; derive the
  user from the session, never from the request. Prefer running Proxy
  globally with internal allow/deny logic, or allowlist protected route
  prefixes. Proxy/middleware is an optimistic check, not a complete
  authorisation system — authorisation is still checked in the handler.
- **Verify:** request a protected route without auth and assert denial
  (401/403), including the API routes the matcher might miss.

## 4. Server Actions are public endpoints

- **Look for:** a Server Action that writes to the database or performs a
  privileged action without auth/authorisation; action arguments used
  without validation; secrets passed via `.bind(null, secret)` — bound
  values are NOT encrypted, only closed-over values are signed.
  (`NEXT-ACTION-001`, `NEXT-ACTION-002`)
- **Fix:** treat every Server Action like a public API endpoint: auth,
  authorisation, and runtime validation inside the action. Never bind a
  secret into an action — fetch secrets server-side inside the action.
  Keep action arguments minimal and validated.

## 5. Runtime input validation — TypeScript is not validation

- **Look for:** request data trusted because a type says so; no schema
  validation on Route Handler / Server Action input. (`NEXT-INPUT-001`)
- **Fix:** validate at runtime with a schema (e.g. Zod) on every input.
  TypeScript types disappear at runtime and validate nothing.

## 6. Caching must not leak one user's data to another

- **Look for:** `export const dynamic = 'force-static'` on a route that
  returns user-specific data; `use cache`, `cacheLife`, or `unstable_cache`
  around per-user database reads; GET handlers returning auth/session data
  with caching enabled. (`NEXT-CACHE-001`)
- **Fix:** sensitive routes are dynamic with `Cache-Control: no-store` /
  `private`. Never cache per-user data in a shared cache; if caching is
  truly needed, the cache key includes the user identity.

## 7. Sessions

- **Look for:** session cookies without `Secure` / `HttpOnly` / `SameSite`
  in production; sessions with no expiry or no invalidation on logout /
  password change; session fixation (same session id accepted after login).
  (`NEXT-SESS-001`, `NEXT-SESS-002`)
- **Fix:** `Secure` (production TLS only), `HttpOnly`, `SameSite=Lax`
  cookies; bounded sessions with expiry; rotate the session id on login;
  invalidate on logout and on credential change.

## 8. CSRF

- **Look for:** cookie-authenticated POST/PUT/PATCH/DELETE with no token
  or origin check; `serverActions.allowedOrigins` set too broadly.
  (`NEXT-CSRF-001`)
- **Fix:** use the framework's CSRF protection for cookie-authenticated
  mutations; keep `allowedOrigins` to the app's real origins only.

## 9. Webhooks — verify the raw body

- **Look for:** a webhook handler that reads the parsed JSON body instead
  of the raw body, or processes the event without verifying the signature.
  (`NEXT-WEBHOOK-001`)
- **Fix:** verify the signature against the raw body before touching any
  order (Stripe: `stripe.webhooks.constructEvent` with the raw body and
  the webhook secret); reject unsigned payloads with 400. Make the handler
  idempotent. See also §3 of `javascript-typescript-web-security.md`.

## 10. XSS, headers, and CSP

- **Look for:** `dangerouslySetInnerHTML` with unsanitised data; missing
  CSP or an overly permissive one; missing `X-Content-Type-Options:
  nosniff` / `frame-ancestors` on auth or payment pages.
  (`NEXT-XSS-001`, `NEXT-HEADERS-001`, `NEXT-CSP-001`)
- **Fix:** React escapes by default — keep it that way; sanitise any HTML
  before `dangerouslySetInnerHTML`. Set security headers in
  `next.config.js` / middleware; prefer a CSP with nonces for scripts.

## 11. Files, paths, SSRF, redirects, CORS

- **Look for:** uploads written under `public/`; `fs.readFile` /
  `path.join` with request input; `fetch(userProvidedUrl)` from a Route
  Handler / Server Action; `redirect(searchParams.get('next'))` or
  `NextResponse.redirect` with a user-controlled target; wildcard CORS
  origins, origin reflection, or credentials with broad origins.
  (`NEXT-FILES-001`, `NEXT-PATH-001`, `NEXT-SSRF-001`, `NEXT-REDIRECT-001`, `NEXT-CORS-001`)
- **Fix:** validate uploads server-side, store under a random server-side
  name outside `public/`; never build a filesystem path from untrusted
  input; allowlist hosts/schemes for outbound fetches and block
  localhost/private/link-local addresses; allowlist redirect targets;
  CORS explicit and least-privilege.

## 12. Injection, logging, errors, proxy, host

- **Look for:** string-built SQL; `eval` / `new Function` / unsafe
  deserialisation on user input; `child_process` with user input; logs
  that include secrets or sensitive headers; production errors that leak
  stack traces or internals; middleware that forwards headers unsafely
  (header smuggling); URLs built from `Host` / `Origin` without an
  allowlist. (`NEXT-INJECT-001`, `NEXT-INJECT-002`, `NEXT-INJECT-003`,
  `NEXT-LOG-001`, `NEXT-ERROR-001`, `NEXT-PROXY-001`, `NEXT-HOST-001`)
- **Fix:** parameterised queries / ORM only; argument-list subprocess
  calls; never log a secret, token, or password; generic error messages
  to the user, detail server-side only; allowlist any Host/Origin-derived
  URL construction.

## 13. Abuse controls

- **Look for:** login, OTP, password-reset, or order-creation endpoints
  with no rate limit; `serverActions.bodySizeLimit` raised without
  justification; API routes with `bodyParser: false` and no raw-body
  verification for webhooks. (`NEXT-DOS-001`)
- **Fix:** per-IP / per-account rate limits on auth and abuse-prone
  endpoints; keep body-size limits at their defaults unless there is a
  documented reason.

## 14. Hunting patterns (high-signal greps — leads, not findings)

- `next dev`, `NODE_ENV=development` in start commands
- `process.env` in `"use client"` modules; `NEXT_PUBLIC_` on secrets
- `app/**/route.ts`, `pages/api/**` with no auth check; `"use server"`
  actions with DB writes and no authorisation
- `proxy.ts` / `middleware.ts` matchers that exclude sensitive routes
- `.bind(` on Server Action functions
- `dynamic = 'force-static'`, `use cache`, `cacheLife`, `unstable_cache`
  around user-specific data
- `dangerouslySetInnerHTML`, raw HTML markdown rendering
- `fetch(userProvidedUrl)`, `redirect(searchParams.get('next'))`
- `bodyParser: false` without raw-body verification

Confirm every lead the same way: data origin (untrusted vs trusted), sink
type (HTML/DOM, SQL, subprocess, files, redirect, outbound HTTP), and the
protective controls present (schema validation, allowlists, middleware
checks, authorisation helpers, edge protections).
