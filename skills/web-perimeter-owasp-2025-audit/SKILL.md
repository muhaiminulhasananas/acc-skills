---
name: web-perimeter-owasp-2025-audit
description: "Passive, non-destructive audit of a web perimeter you own or are authorized to test, mapped to OWASP Top 10:2025 surface leads: exposed artifacts (.git, manifests), cache-poisoning header handling, security headers, cookie flags, CORS, crawler boundaries (robots.txt/llms.txt), and error disclosure. Use for pre-launch checks and edge/CDN configuration review."
---

# Web Perimeter Audit (OWASP Top 10:2025 Leads)

A perimeter audit checks what the internet can see and infer about your application without logging in or attacking it. It produces *leads* — surface observations mapped to OWASP categories — not proof of exploitable vulnerabilities. Application-layer issues (authz logic, injection, business rules) need authenticated testing beyond this scope, and the report must say so.

## Authorization and safety contract

- **Authorized targets only.** Audit domains the user owns or has explicit written permission to test. If ownership/authorization is unclear, stop and ask — "it's a public website" is not authorization for anything beyond viewing it normally.
- **Passive and non-destructive.** Ordinary GET/HEAD requests to public paths, reading response headers, and reviewing the user's own edge configuration (Cloudflare/Vercel/Nginx/Next.js). No credential guessing, no payload injection, no fuzzing, no load, no bypass attempts. Checking whether `/.git/HEAD` is publicly served is a GET; downloading and reconstructing the repo from it is beyond this audit — report the exposure, don't exploit it.
- **Rate and footprint:** a handful of requests, identifiable user-agent where practical, no evasion techniques.
- **External tools** (scanners, third-party header checkers) only with explicit user approval, since they disclose the target domain to a third party and may probe more aggressively than this contract allows.

## Audit areas

### 1. Exposed artifacts, CORS, cache isolation (A01/A02 leads)

- Publicly reachable sensitive paths: `/.git/HEAD`, `/.env`, backup files, `package.json`/lockfiles, source maps in production, directory listings. Any 200 on these is a finding; the fix is denial at the edge/app layer plus rotating anything that was exposed.
- CORS: `Access-Control-Allow-Origin: *` combined with credentials, or reflection of arbitrary `Origin` values, on API responses.
- Cache behavior: responses varying on unkeyed headers (e.g. `X-Forwarded-Host` reflected into cached pages — the classic web-cache-poisoning lead). Verify by inspecting headers/config, not by poisoning a shared cache. Authenticated/personalized responses must carry `Cache-Control: private/no-store` and never be shared-cache stored.

### 2. Supply chain and integrity (A03/A08 leads)

- Exposed dependency manifests revealing exact versions of known-vulnerable packages.
- Third-party scripts without Subresource Integrity where feasible; scripts loaded over HTTP on HTTPS pages (mixed content).
- Obvious outdated server banners (`Server: nginx/1.18`) — low severity alone, useful to attackers in aggregate; recommend trimming.

### 3. Transport and browser policy (A04/A05 leads)

- HTTPS everywhere, HTTP→HTTPS redirect, HSTS with a sane max-age (includeSubDomains/preload only when the user is sure — preload is hard to undo).
- Security headers: `Content-Security-Policy` (present? `unsafe-inline`/`unsafe-eval`? report-only vs enforcing), `X-Content-Type-Options: nosniff`, frame protection (`frame-ancestors` or `X-Frame-Options`), `Referrer-Policy`, `Permissions-Policy`.
- TLS configuration as observable: protocol versions offered, certificate validity/chain. Deep TLS grading belongs to dedicated tools with user approval.

### 4. Crawler boundaries and cookies (A06/A07 leads)

- `robots.txt` / `llms.txt`: do they disclose admin/staging paths you'd rather not advertise (they're hints to crawlers, not access control — anything listed must still require auth)? AI-crawler rules present and intentional?
- Session/auth cookies: `Secure`, `HttpOnly`, `SameSite` set appropriately; cookie scope not broader than needed.

### 5. Error surface and disclosure (A09/A10 leads)

- Error pages leaking stack traces, framework versions, internal paths, or SQL details.
- Verbose API errors distinguishing "user doesn't exist" from "wrong password" (account enumeration lead).
- Logging/monitoring is mostly invisible from outside; note it as unverified rather than assuming.

## Method

For each area: observe (headers, status codes, config the user provides), record evidence (URL, status, relevant header values — redacting any actual secrets encountered; if you find a live secret, report its existence and location, never reproduce its value), map to the OWASP lead, rate severity conservatively, and give a concrete remediation (edge rule, header value, config snippet for the user's stack, e.g. Next.js `headers()` + middleware path denial, Nginx `location` deny, Cloudflare rules).

## Report shape

```text
TARGET / AUTHORIZATION   domain, basis of permission, date, method (passive)
FINDINGS                 each: title · OWASP lead · severity · evidence · remediation
CLEAN CHECKS             areas verified with no issue (so absence is meaningful)
NOT COVERED              authenticated/app-layer testing, anything needing active probing
```

## Verification gate

- Every finding has observed evidence, not inference from the tech stack.
- No active exploitation was performed; the report states the passive method.
- Remediations are specific to the user's stack and safe to apply (no preload/HSTS surprises without warning).
- Secrets encountered are reported by location only, values never reproduced.

## Pitfalls

- Presenting surface leads as confirmed vulnerabilities ("you are vulnerable to cache poisoning" from one header). Language: "lead consistent with…; confirm by…".
- Auditing a domain because the user mentioned it, without establishing authorization.
- Recommending header values copy-pasted from a scanner without checking they won't break the app (CSP especially — suggest report-only first).
- Forgetting the clean checks; a report of only findings can't distinguish "checked, fine" from "never looked."

## Deep reference: checks, evidence, remediation

### OWASP Top 10:2025 mapping used here

Perimeter-observable leads map roughly: A01 Broken Access Control (exposed paths, CORS), A02 Security Misconfiguration (headers, artifacts, cache), A03 Software Supply Chain Failures (manifests, SRI, outdated banners), A04 Cryptographic Failures (TLS, HSTS, cookie flags), A05 Injection (only error-surface hints — not testable passively), A06 Insecure Design (crawler/AI boundaries as design signals), A07 Authentication Failures (cookie attributes, enumeration hints), A08 Software/Data Integrity (SRI, mixed content), A09 Logging & Monitoring Failures (mostly unverifiable externally — say so), A10 Mishandling of Exceptional Conditions (verbose errors, stack traces). State clearly which categories this audit cannot assess; a perimeter pass is not an OWASP pass.

### Exposed artifact checklist (GET, observe status only)

`/.git/HEAD`, `/.git/config`, `/.env`, `/.env.local`, `/.svn/entries`, `/.DS_Store`, `/backup.zip`, `/db.sql`, `/phpinfo.php`, `/server-status`, `/actuator/env` (Spring), `/swagger-ui` & `/openapi.json` (may be intentional — ask), `/graphql` introspection surface (note presence only), `/package.json`, `/composer.json`, lockfiles, `/*.map` source maps referenced by bundles, `/wp-config.php.bak` style backups, directory listing on `/assets/` etc. Interpretation: 200 with real content = finding; 403/404 = clean; soft-404 (200 with SPA shell) = verify body before claiming exposure — SPAs return index.html for everything, the most common false positive in this audit. For each real exposure: deny at edge, remove from deploy artifact, rotate any secret that was reachable, check access logs for prior retrieval if available.

### Cache poisoning / cache isolation leads

Observe: does the response reflect `X-Forwarded-Host`/`X-Forwarded-For`/`X-Original-URL` into body, redirects, or absolute URLs? Is that response cacheable (`Cache-Control: public`, CDN `cf-cache-status: HIT`, `Age` header)? Reflection + shared caching + unkeyed header = poisoning lead. Also check: personalized pages (account, cart) served with public cache headers; `Vary` header correctness (`Vary: Origin, Accept-Encoding` where relevant); CDN caching error pages or redirects in ways that stick. Verification beyond passive observation (actually attempting to poison) requires explicit authorization and a cache-busting unique URL so no real user receives poisoned content — default is to report the lead with config evidence. Remediation: ignore/strip untrusted forwarded headers at edge unless from known proxies, include reflected headers in cache key or mark responses private, normalize Host handling in app (allowlist of hostnames).

### CORS checks

Send `Origin: https://example.invalid` on a normal GET to API endpoints and observe `Access-Control-Allow-Origin` echo + `Access-Control-Allow-Credentials`. Wildcard `*` without credentials on public data: acceptable. Reflected arbitrary origin with credentials: finding (any site can read authenticated responses). `null` origin allowed with credentials: finding. Preflight behavior noted from config where possible. Remediation: explicit origin allowlist, credentials only for trusted origins, `Vary: Origin`.

### Security headers: values and trade-offs

- `Strict-Transport-Security: max-age=31536000; includeSubDomains` (+`preload` only with full subdomain readiness — preload removal is slow).
- `Content-Security-Policy`: strongest lever, easiest to break. Audit for presence, `default-src`, script sources, `unsafe-inline`/`unsafe-eval`, `object-src 'none'`, `base-uri`, `frame-ancestors`. Recommend report-only rollout with `report-to` before enforcing.
- `X-Content-Type-Options: nosniff` — no downside.
- Frame protection via CSP `frame-ancestors 'self'` (modern) or `X-Frame-Options: SAMEORIGIN` (legacy).
- `Referrer-Policy: strict-origin-when-cross-origin` (or stricter for sensitive apps).
- `Permissions-Policy`: disable unused powerful features (`camera=(), microphone=(), geolocation=()` as appropriate).
- `Cross-Origin-Opener-Policy`/`Cross-Origin-Embedder-Policy` where isolation needed (SharedArrayBuffer, Spectre mitigation) — can break embeds/popups; recommend with testing.
- Remove/trim `Server`, `X-Powered-By` banners (defense in depth, low severity).

### Cookie audit

For each Set-Cookie observed: `Secure` (HTTPS only), `HttpOnly` (session/auth cookies), `SameSite=Lax` default or `Strict` for sensitive, `Path` scoping, `Domain` not overly broad (parent domain shares with all subdomains — a compromised subdomain then matters), expiry sanity, `__Host-`/`__Secure-` prefixes for session cookies. Session cookie without HttpOnly + any XSS = session theft; rate accordingly.

### TLS observation

Certificate valid, chain complete, hostname match, expiry not imminent; HTTP→HTTPS redirect (301/308, no content served over HTTP); HSTS present (above); protocol floor TLS 1.2+ as observable via config/tooling the user approves. Mixed content: HTTPS pages loading HTTP scripts/images. Deep cipher grading requires external tooling — opt-in only.

### Crawler and AI boundaries

`robots.txt`: disallowed paths are public hints — admin/staging paths listed there must still be authenticated; consider whether listing them helps attackers more than crawlers. `llms.txt`: intentional AI-crawler guidance present/absent; consistency with robots rules for AI agents (GPTBot, ClaudeBot, etc. user-agents) per the user's policy. Sitemap exposure of staging/draft URLs. `X-Robots-Tag: noindex` on staging environments — and staging itself: publicly reachable staging with prod data or weak auth is a top perimeter finding; check for `staging.`/`dev.`/`test.` subdomains only within authorized scope, recommend access control (IP allowlist, basic auth, SSO) + noindex.

### Error and disclosure surface

Trigger benign errors only: nonexistent path (404 page content), malformed query on public page. Observe stack traces, framework/version strings, internal paths, SQL fragments, debug modes (Django DEBUG, Rails detailed errors, Next.js dev overlay in prod). API errors: enumeration-distinguishing messages, verbose validation leaking schema. Health/status endpoints exposing versions/uptime/dependencies. Remediation: generic error pages, debug off in prod, structured errors without internals, log details server-side (A09) instead of returning them.

### Remediation snippets by stack

Next.js: `headers()` in `next.config` for security headers; middleware to deny sensitive paths and set CSP with nonce. Nginx: `location ~ /\.(git|env) { deny all; }`, `add_header` set (remember add_header inheritance quirks — repeat in location blocks). Cloudflare: WAF custom rules / Transform Rules for headers, Cache Rules for private paths, Bot/AI-crawler controls. Vercel: `vercel.json` headers + rewrites; deployment protection for previews. Apache: `.htaccess`/vhost `Header set`, `FilesMatch` deny. Always: test headers after change, CSP report-only first.

### Severity guidance

Critical/High: live secrets or source/.git exposed, reflected CORS with credentials, staging with prod data public, session cookie missing Secure+HttpOnly on auth app. Medium: missing CSP/HSTS, cache-poisoning lead with evidence, verbose errors, manifest exposure. Low: banner disclosure, missing Permissions-Policy, robots hints. Informational: clean checks and hardening opportunities. Justify each rating with exploitability + impact in one sentence; don't inflate.

### Optional external verification (explicit opt-in only)

Third-party header/TLS scanners and package-execution tools disclose the target and may probe beyond passive. Only with user approval naming the tool; record what was sent where. Prefer the user's own edge config + direct observation as primary evidence.

### Report evidence standards

Each finding: URL/path, method, status, the specific header/value observed (secrets redacted to existence+location), timestamp, OWASP lead, severity + rationale, remediation for their stack, and retest instruction ("after fix, GET /.git/HEAD should return 403/404"). Clean checks listed with same specificity. Not-covered section mandatory.

## Worked examples

### Example finding: exposed .git

Evidence: `GET /.git/HEAD` → 200, body `ref: refs/heads/main` (real content, not SPA shell). OWASP lead A02/A01. Severity High: repository history, potentially secrets in past commits, downloadable. Remediation: deny dotfile paths at edge (`location ~ /\.(git|env|svn) { deny all; }` / CDN WAF rule / framework middleware), remove `.git` from deploy artifact, audit history for secrets and rotate any found, check access logs for prior fetches. Retest: `/.git/HEAD` returns 403/404 with generic body.

### Example finding: cache-poisoning lead

Evidence: `GET /` with `X-Forwarded-Host: example.invalid` → canonical/OG URLs in HTML reflect the injected host; response `Cache-Control: public, s-maxage=3600`, CDN cache HIT on second request. Lead A02. Severity Medium-High depending on traffic. Remediation: strip/ignore X-Forwarded-Host at edge unless from trusted proxy, host allowlist in app for absolute URL generation, or include Host in cache key + mark HTML private. Confirm exploitability only with authorization + unique cache-busting URL. Retest: injected host no longer reflected, or response uncacheable.

### Example finding: CORS reflection with credentials

Evidence: `GET /api/me` with `Origin: https://example.invalid` → `Access-Control-Allow-Origin: https://example.invalid` + `Access-Control-Allow-Credentials: true`. Lead A01. Severity High: any website can read authenticated API responses in victim browsers. Remediation: explicit origin allowlist, credentials only for listed origins, `Vary: Origin`. Retest with foreign origin: no ACAO echo.

### Example clean-check entry

"Cookies: session cookie observed with `Secure; HttpOnly; SameSite=Lax; Path=/; __Host-` prefix — clean. HSTS present max-age=31536000 includeSubDomains; HTTP redirects 308 to HTTPS — clean. `/.env`, `/.git/HEAD`, `/package.json` → 404 generic — clean (SPA fallback verified not masking: body checked)."

### Audit execution order

1. Confirm authorization + scope (domains, subdomains in/out, staging included?).
2. Baseline: homepage headers, TLS, redirects, cookies, robots/llms/sitemap.
3. Artifact paths checklist (status + body verification).
4. CORS probe on API-ish endpoints; cache header review + forwarded-header reflection check.
5. Error surface: bogus path, malformed query.
6. Config review if provided (edge/framework) against observations.
7. Report with findings/clean/not-covered; remediation per stack; retest instructions.

Request count stays small (dozens, not thousands); identifiable UA; no authentication attempts; stop and report immediately if a live secret is encountered (location only).

### Subdomain and staging checks (in scope only)

Within authorized scope: staging/dev/preview subdomains publicly reachable? Basic-auth/SSO/IP allowlist present? `noindex` set? Prod data present? Preview deployments (per-PR URLs) protected? Dangling DNS records pointing at deprovisioned services (subdomain takeover lead) — report record + target, never claim the target. Certificate transparency logs reveal subdomain inventory — review what's public by design vs accident.

### Reporting cadence and retest

Perimeter audit at pre-launch, after edge/CDN changes, after framework major upgrades, and quarterly for public prod. Retest findings after remediation with the exact retest instruction from the report; close only on observed fix. Track findings like bugs: owner, severity, due date, verification evidence.

### API surface notes

Public API docs (OpenAPI/Swagger) intentionally published vs accidentally exposed — confirm intent, ensure examples contain no real keys/data, and that try-it consoles don't bypass auth assumptions. GraphQL introspection in prod: confirm intentional. Versioned endpoints: old versions still reachable with weaker controls is a perimeter finding.
