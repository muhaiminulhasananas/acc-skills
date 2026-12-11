# Go Web Security Checklist

Load this file when the scope includes a Go web service. Each item names what
to look for and the concrete fix. Each item carries the original rule ID so
a finding can cite it.

## 1. Injection

- **Look for:** SQL built with `fmt.Sprintf` / string concatenation,
  `database/sql` queries without placeholders, templates executed with
  untrusted data, shell commands built from user input.
  (`GO-INJECT-001`, `GO-INJECT-002`, `GO-SSTI-001`)
- **Fix:** parameterised queries (`?` / `$1` placeholders) only;
  `html/template` (auto-escaping) for HTML, never `text/template` for web
  output; never parse/execute a template from untrusted input;
  `exec.Command` with an argument list, never a shell string.

## 2. Authentication and sessions

- **Look for:** passwords hashed with MD5/SHA-1 or stored plaintext;
  session tokens that are predictable (`math/rand`, timestamps, incrementing
  ids); cookies without `HttpOnly` / `SameSite`; JWTs accepted without
  signature or expiry verification.
  (`GO-AUTH-001`, `GO-HTTP-005`, `GO-CRYPTO-001`)
- **Fix:** `golang.org/x/crypto/bcrypt` (or argon2) with safe comparisons;
  session tokens from `crypto/rand` (32+ bytes) — never `math/rand` for
  anything security-relevant; `HttpOnly`, `Secure` (production TLS only),
  `SameSite=Lax` cookies; verify JWT signature, issuer, and expiry.

## 3. Authorisation (IDOR)

- **Look for:** a handler that takes an id from the URL/body and returns or
  mutates the object without checking the authenticated user owns it.
- **Fix:** check ownership against the session user after loading the
  object, before any read or write.

## 4. Secrets and configuration

- **Look for:** keys, tokens, or passwords hardcoded or committed;
  secrets read from a file that ships with the binary; secrets logged;
  TLS disabled in production. (`GO-CONFIG-001`)
- **Fix:** secrets from environment variables or a secret manager only,
  never logged or committed; TLS in production (or behind a terminating
  proxy — say which); a committed secret must be rotated — deleting the
  line does not un-leak it.

## 5. Concurrency and resource exhaustion

- **Look for:** handlers with no timeouts (`http.Server` without
  `ReadTimeout`/`WriteTimeout`), unbounded request bodies
  (`io.ReadAll` on a request with no limit), unbounded multipart parsing,
  goroutines spawned per request with no bound, data races on shared state.
  (`GO-HTTP-001`, `GO-HTTP-002`, `GO-CONC-001`)
- **Fix:** set server timeouts and `MaxHeaderBytes`;
  `http.MaxBytesReader` on request bodies and multipart parsing; bound any
  per-request work; treat a data race as security-relevant — fix it, do not
  paper over it.

## 6. HTTP surface — proxy trust, headers, CORS, CSRF, redirects

- **Look for:** forwarded headers (`X-Forwarded-For`, `X-Forwarded-Proto`)
  trusted from anyone; no security headers; CORS `*` or reflected origins
  with credentials; cookie-authenticated state-changing endpoints with no
  CSRF protection; user-controlled redirect targets.
  (`GO-HTTP-003`, `GO-HTTP-004`, `GO-HTTP-006`, `GO-HTTP-007`,
  `GO-REDIRECT-001`)
- **Fix:** make reverse-proxy / forwarded-header trust explicit and match
  the real deployment; set security headers in the app or at the edge;
  CORS explicit and least-privilege; CSRF-protect cookie-authenticated
  mutations; allowlist redirect targets.

## 7. Paths, uploads, SSRF, outbound clients

- **Look for:** file paths built from request input; uploads saved under a
  user-controlled name and served back as active content; outbound HTTP
  calls (`http.Get`, `client.Do`) with a user-provided URL; outbound
  clients with no timeout that never close response bodies.
  (`GO-PATH-001`, `GO-UPLOAD-001`, `GO-SSRF-001`, `GO-HTTPCLIENT-001`)
- **Fix:** resolve paths against an allowlisted base directory; validate
  uploads server-side, store under a random server-side name, never serve
  an upload as active content; allowlist hosts/schemes for outbound
  requests, block localhost/private/link-local and cloud-metadata
  addresses, restrict schemes to `http`/`https`, cap response sizes;
  outbound clients always set timeouts and close bodies.

## 8. Diagnostics, unsafe code, and deployment

- **Look for:** `net/http/pprof` (including the blank side-effect import),
  `/debug/pprof/*`, or `/debug/vars` (expvar) reachable on a public
  listener; `unsafe` / `cgo` used in parsing, serialisation, auth, or
  network code; diagnostic or debug endpoints in a production build.
  (`GO-DEPLOY-002`, `GO-UNSAFE-001`)
- **Fix:** diagnostics on a separate internal-only listener (loopback /
  VPC-only) with auth, or removed from production builds entirely —
  pprof reveals stack traces, memory, command lines, and environment.
  Minimise `unsafe`/`cgo`; treat any use as memory-unsafe code that needs
  careful review, isolation, and fuzz/race tests.

## 9. Dependencies

- **Look for:** outdated modules with known advisories (`go list -m all`,
  `govulncheck` output); module authenticity disabled (`GOSUMDB=off`,
  `GONOSUMDB=*`, `GOINSECURE=*`) for public modules; a missing or
  unreviewed `go.sum`. (`GO-SUPPLY-001`, `GO-DEPLOY-001`)
- **Fix:** keep the toolchain and standard library on security releases;
  keep checksum verification enabled for public modules and commit
  `go.sum` (treat changes as security-sensitive); narrow `GOPRIVATE` /
  `GONOSUMDB` to private repos only. Update the flagged module or record
  an accepted risk with the reason; run `govulncheck` when dependencies
  change.

## 10. XSS

- **Look for:** HTML built with `text/template` or string concatenation
  from untrusted data; auto-escaping bypassed (`template.HTML` on
  untrusted input). (`GO-XSS-001`)
- **Fix:** `html/template` with auto-escaping for all web output; never
  mark untrusted data as safe HTML.
