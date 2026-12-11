# Express (Node.js) Web Security Checklist

Load this file when the scope includes an Express server (Node.js).
Load it ALONGSIDE `javascript-typescript-web-security.md` (shared web
rules) and, when the app has a browser frontend,
`javascript-general-web-frontend-security.md`. Each item carries the
original rule ID so a finding can cite it.

## 1. Headers, fingerprinting, and errors

- **Look for:** the default `X-Powered-By: Express` header left enabled;
  default Express 404/error responses in production; error handlers that
  leak stack traces or internals. (`EXPRESS-HEADERS-001`,
  `EXPRESS-FINGERPRINT-001`, `EXPRESS-ERROR-001`)
- **Fix:** `app.disable('x-powered-by')`; use Helmet (or equivalent) for
  essential security headers; add a custom 404 handler and a custom error
  handler that logs server-side and returns a generic message to the client.

## 2. Sessions and CSRF

- **Look for:** the default session cookie name; session storage that is
  not production-safe (e.g. the default in-memory store); session cookies
  without `Secure` / `HttpOnly` / `SameSite` in production; state-changing
  requests with cookie auth and no CSRF protection.
  (`EXPRESS-SESS-001`, `EXPRESS-SESS-002`, `EXPRESS-COOKIE-001`,
  `EXPRESS-CSRF-001`)
- **Fix:** rename the session cookie; use a production session store with
  bounded sessions and rotation on login; `Secure` (production TLS only),
  `HttpOnly`, `SameSite=Lax` cookies; CSRF protection on every
  cookie-authenticated mutation.

## 3. Input, query parsing, and CORS

- **Look for:** user input used without validation; `req.query` values
  assumed to be strings (Express query parsing can produce arrays or
  objects — HTTP Parameter Pollution); CORS set to `*` or reflecting the
  request origin with credentials. (`EXPRESS-INPUT-001`,
  `EXPRESS-INPUT-002`, `EXPRESS-CORS-001`)
- **Fix:** validate every input server-side; enforce string-only shape for
  security-sensitive query params (`role`, `isAdmin`, `redirect`,
  `amount`, `userId`) and reject arrays/objects; CORS explicit and
  least-privilege.

## 4. Proxy trust and body limits

- **Look for:** `trust proxy` misconfigured (trusting `X-Forwarded-*`
  headers from anyone, or not trusting them when behind a real proxy, so
  IP-based limits and secure-cookie logic break); no request-body size or
  parsing limits. (`EXPRESS-PROXY-001`, `EXPRESS-BODY-001`)
- **Fix:** configure `trust proxy` to match the actual deployment (only
  the real reverse proxy); set body-size and parsing limits appropriate to
  each endpoint.

## 5. XSS, templates, files, and uploads

- **Look for:** unescaped user data in HTML responses or templates;
  untrusted template names/paths rendered (SSTI / local file inclusion);
  `res.sendFile` / `res.download` with a user-controlled path;
  `express.static` serving uploads or user-controlled directories as
  active content; uploads saved under a user-controlled name and served
  back. (`EXPRESS-XSS-001`, `EXPRESS-TEMPLATE-001`,
  `EXPRESS-FILES-001`, `EXPRESS-STATIC-001`, `EXPRESS-UPLOAD-001`)
- **Fix:** escape by default in templates; never render an untrusted
  template or template path; resolve file paths against an allowlisted
  base directory and reject traversal; serve uploads from a separate
  origin/path with `Content-Disposition: attachment` and a non-executable
  content type, under a random server-side name.

## 6. Injection — SQL, NoSQL, and command

- **Look for:** string-built SQL; Mongo-style query objects built from
  user input (`{ $gt: … }` operator injection — a user-supplied object
  where a string was expected); shell commands built from user input
  (`child_process` with a shell string). (`EXPRESS-INJECT-001`,
  `EXPRESS-INJECT-002`, `EXPRESS-CMD-001`)
- **Fix:** parameterised queries / ORM only; validate the type and shape
  of every value that enters a NoSQL query — never pass a raw user object
  into a query; `child_process` with an argument list and no shell.

## 7. SSRF, redirects, and brute force

- **Look for:** `fetch` / `axios` / `http.get` with a user-controlled URL;
  `res.redirect(req.query.next)` or any user-controlled redirect target;
  login/authorisation endpoints with no brute-force protection.
  (`EXPRESS-SSRF-001`, `EXPRESS-REDIRECT-001`, `EXPRESS-AUTH-001`)
- **Fix:** allowlist hosts/schemes for outbound requests; block
  localhost/private/link-local addresses; allowlist redirect targets;
  rate-limit and lock out auth endpoints after repeated failures.

## 8. DoS, inspector, and insecure parsing

- **Look for:** no timeouts or request limits; Node started with
  `--inspect` (especially bound to a non-loopback address) in production;
  insecure HTTP parsing flags enabled in production.
  (`EXPRESS-DOS-001`, `EXPRESS-NODE-INSPECT-001`,
  `EXPRESS-NODE-HTTP-001`)
- **Fix:** set server timeouts and size limits (or rely on a reverse
  proxy that does); never expose the Node inspector in production —
  remove `--inspect` from production start commands and `NODE_OPTIONS`;
  keep default (secure) HTTP parsing in production.

## 9. Dependencies

- **Look for:** outdated Express, Node, or security-critical middleware
  with known advisories. (`EXPRESS-DEPS-001`)
- **Fix:** update the flagged package (Express + Node + middleware
  together) or record an accepted risk with the reason.
