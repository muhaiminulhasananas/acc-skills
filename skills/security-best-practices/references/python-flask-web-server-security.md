# Flask Web Security Checklist

Load this file when the scope includes a Flask app. Load it ALONGSIDE
`python-web-security.md` (shared Python rules — injection, auth,
authorisation, secrets, deserialisation, dependencies). Each item carries
the original rule ID so a finding can cite it.

## 1. Deployment and config

- **Look for:** Flask's development server in production; debug mode
  enabled in production; a weak, committed, or never-rotated `SECRET_KEY`.
  (`FLASK-DEPLOY-001`, `FLASK-DEPLOY-002`, `FLASK-CONFIG-001`)
- **Fix:** a production WSGI server; debug off in production; a strong
  `SECRET_KEY` from the environment only, rotated if it was ever committed.

## 2. Sessions and CSRF

- **Look for:** session cookies without secure attributes in production;
  unbounded sessions or no protection against fixation/replay;
  state-changing requests with cookie auth and no CSRF protection.
  (`FLASK-SESS-001`, `FLASK-SESS-002`, `FLASK-CSRF-001`)
- **Fix:** `Secure` (production TLS only), `HttpOnly`, `SameSite` cookies;
  bounded sessions, rotate the session id on login, invalidate on logout;
  CSRF-protect every cookie-authenticated mutation.

## 3. XSS and templates

- **Look for:** unescaped user data in templates or HTML generation;
  untrusted template strings rendered. (`FLASK-XSS-001`, `FLASK-SSTI-001`)
- **Fix:** rely on Jinja2 auto-escaping and never mark untrusted data safe;
  never render an untrusted template string (SSTI).

## 4. Headers, limits, host, proxy

- **Look for:** missing security headers; no request-size or form-parsing
  limits; Host header trusted without validation; reverse-proxy trust
  misconfigured. (`FLASK-HEADERS-001`, `FLASK-LIMITS-001`,
  `FLASK-HOST-001`, `FLASK-PROXY-001`)
- **Fix:** set essential headers in the app or at the edge; set request
  and form limits; validate the Host header in production; configure proxy
  trust to match the real deployment.

## 5. Paths, uploads, injection, SSRF, redirects

- **Look for:** `send_file` / `send_from_directory` with a
  user-controlled path; uploads saved under a user-controlled name;
  string-built SQL; shell commands from user input; outbound HTTP calls
  with a user-controlled URL; user-controlled redirect targets.
  (`FLASK-PATH-001`, `FLASK-UPLOAD-001`, `FLASK-INJECT-001`,
  `FLASK-INJECT-002`, `FLASK-SSRF-001`, `FLASK-REDIRECT-001`)
- **Fix:** resolve file paths against an allowlisted base directory;
  validate uploads server-side and store under a random server-side name;
  parameterised queries only; argument-list subprocess calls; allowlist
  hosts/schemes for outbound requests and block localhost/private
  addresses; allowlist redirect targets.

## 6. HTTP methods, URLs, CORS, supply chain

- **Look for:** state changed via GET; secrets in URLs; CORS `*` or
  reflected origins with credentials; outdated Flask or
  security-critical dependencies with known advisories.
  (`FLASK-HTTP-001`, `FLASK-CORS-001`, `FLASK-SUPPLY-001`)
- **Fix:** state-changing actions only on POST/PUT/PATCH/DELETE; never put
  a secret in a URL; CORS explicit and least-privilege; update flagged
  dependencies or record an accepted risk with the reason.
