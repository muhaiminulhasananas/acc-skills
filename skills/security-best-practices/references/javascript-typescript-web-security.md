# JavaScript / TypeScript Web Security Checklist

Load this file when the scope includes a JavaScript/TypeScript web app — for
the user, that is ShopExample on Next.js/React deployed to Vercel with Supabase.
Load the framework-specific file alongside it: Next.js →
`javascript-typescript-nextjs-web-server-security.md`, React frontend →
`javascript-typescript-react-web-frontend-security.md`, Express →
`javascript-express-web-server-security.md`, Vue →
`javascript-typescript-vue-web-frontend-security.md`, jQuery →
`javascript-jquery-web-frontend-security.md`, no framework named →
`javascript-general-web-frontend-security.md`.
Each item names what to look for and the concrete fix.

## 1. Authentication on every API route

- **Look for:** a route handler (`app/api/**/route.ts`, Express handler)
  that reads or writes data without checking the session/token first. The
  most common ShopExample-class bug: a route that trusts the client-sent user
  id instead of the session.
- **Fix:** verify the session server-side on every route; derive the user id
  from the session, never from the request body. Unauthenticated access
  returns 401; wrong-user access returns 403.

## 2. Supabase Row Level Security (RLS)

- **Look for:** a table with RLS disabled, or a policy like `USING (true)`
  / `auth.uid() IS NOT NULL` on a per-user table. Read the policies / the
  migration SQL itself — the app code's assumptions do not count.
- **Fix:** enable RLS on every table; per-user policies compare
  `auth.uid()` to the row owner (e.g. `USING (auth.uid() = user_id)`).
  Service-role keys are server-only and never ship to the browser; the
  anon key is safe to expose only because RLS enforces the rules.

## 3. Stripe webhooks

- **Look for:** a webhook handler that processes a payment event without
  verifying the signature (`stripe.webhooks.constructEvent` with the raw
  body and the webhook secret).
- **Fix:** verify the signature on the raw body before touching any order;
  reject unsigned or mismatched payloads with 400. Keep the webhook secret
  in Vercel env vars, never in code. Make the handler idempotent (same
  event delivered twice must not double-charge or double-create).

## 4. Injection and XSS

- **Look for:** `dangerouslySetInnerHTML` with unsanitised data, raw SQL
  string concatenation, `eval` / `new Function` on user input, unescaped
  interpolation into a query.
- **Fix:** React escapes by default — keep it that way; sanitise any HTML
  before `dangerouslySetInnerHTML` (or avoid it). Parameterised queries /
  Supabase's query builder only, never string-built SQL.

## 5. Secrets and environment variables

- **Look for:** a key, token, or password in source, in a committed `.env`,
  or in client-side code (`NEXT_PUBLIC_` prefix on anything secret).
- **Fix:** secrets live in Vercel project env vars (server-only unless the
  value is genuinely public); `.env*` is gitignored; `NEXT_PUBLIC_` is used
  only for values safe to show anyone. If a secret was committed, rotate it
  — deleting the line from the repo does not un-leak it.

## 6. Frontend: auth state and sensitive data

- **Look for:** tokens stored in `localStorage` (readable by any XSS),
  sensitive data rendered for the wrong user, client-side checks as the
  only authorisation ("hide the button" is not security).
- **Fix:** httpOnly, Secure, SameSite cookies for sessions where the
  framework supports them; every authorisation decision re-checked
  server-side; never render another user's data and rely on the UI to hide it.

## 7. Security headers and CSRF

- **Look for:** missing `Content-Security-Policy`, `X-Content-Type-Options:
  nosniff`, `Referrer-Policy`, `frame-ancestors` on a page that handles
  auth or payments; state-changing requests with no CSRF protection.
- **Fix:** set headers in `next.config.js` / middleware (start with a
  report-only CSP and tighten it); use the framework's CSRF protection for
  cookie-authenticated mutations. Do not recommend HSTS casually — see the
  main skill.

## 8. Rate limiting and abuse

- **Look for:** login, OTP, password-reset, or order-creation endpoints with
  no rate limit; no idempotency on order creation (double-submit = double
  order).
- **Fix:** per-IP / per-account rate limits on auth endpoints; idempotency
  keys on order creation; CAPTCHA only if abuse is actually observed.
