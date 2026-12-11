# Vibe-Coding Failure Patterns

The checklists the scan phase works from. Each family states the pattern to grep for, the check that confirms it, the fix, and the bypass cases that catch a half-fix. All fix snippets are patterns — adapt names to the code in front of you, never paste them verbatim when the names don't match.

Principles underneath every family: defense in depth (never one control), fail closed (deny when unsure), least privilege, validate server-side, encode output for its context.

## 1. Hardcoded secrets & env leakage

**Grep:** `sk_live`, `sk_test`, `service_role`, `AKIA`, `xoxb-`, `-----BEGIN`, `api_key\s*=\s*["'][^"']`, `NEXT_PUBLIC_.*(KEY|SECRET|TOKEN)`, `REACT_APP_.*(KEY|SECRET)`, `BuildConfig.*KEY`, `local.properties` values committed in `build.gradle`.

**Check:** open each hit; a real credential is a finding, a public key (`pk_live`, Supabase anon key) is not — but an anon key in client code is fine only when RLS actually restricts it (see family 10). Check the built bundle too: keys hide in JavaScript bundles, source maps, HTML comments, hidden form fields, `localStorage`, and SSR hydration data.

**Fix:** move the value to an env var / secret store, load it server-side only, and rotate it — a secret that was ever committed stays live until rotated. In Next.js, only `NEXT_PUBLIC_` variables reach the browser; a secret behind that prefix is exposed by design. In Vercel, set the value in the project dashboard, never in the repo.

**Bypass cases:** the key is split across strings; the key lives in a committed `.env` (not only in source); the key is in git history after being "removed" from the current file.

## 2. Missing or broken auth

**Grep:** API routes / server actions with no `getUser()` / `getSession()` / auth middleware call; `if (isLoggedIn)` checks that read a client-set flag, cookie, or `localStorage` value; login that compares against a value from the client.

**Check:** trace from the route entry to the first auth call. A check that runs after the data is fetched is not a check. A route that returns data before any auth call is a finding even if the frontend never links to it — routes are callable directly.

**Fix:** verify the session server-side at the top of every handler (Supabase: `supabase.auth.getUser()`; Android: verify the Firebase ID token server-side, never trust a local boolean). Fail closed: no session means no data, no partial response.

## 3. Broken access control / IDOR

**Grep:** `findUnique`, `select().eq('id', ...)`, `doc(db, ...)` / `collection(...).doc(id)` where the id comes from the request and no ownership check follows; `req.body.role`, `isAdmin` read from the request.

**Check:** after the fetch, is there a check that `resource.ownerId === currentUser.id` (or the org equivalent)? Is a parent resource's ownership checked (a comment's post, an order's customer)? Sequential numeric ids make enumeration trivial — prefer UUIDs; a UUID alone is not authorization, only unguessability.

**Fix (pseudocode):**

```
resource = db.find(id)
if resource is null: return 404
if resource.ownerId != currentUser.id: return 404  # 404, not 403 — don't leak existence
return resource
```

Mass assignment: whitelist updatable fields (`pick(req.body, ['name', 'email'])`); never pass `req.body` straight into an update — a user who adds `role: "admin"` must not become one. Re-validate permissions after any privilege change; revoke sessions and tokens when a user leaves an org or an account is deleted.

## 4. Injection

**Grep:** string concatenation into SQL / Supabase `.rpc()` calls / raw queries; `orderBy(` / `ORDER BY` built from user input; `eval(`, shell execution with interpolated input; template literals inside queries.

**Check:** is the value parameterized? Parameterized queries are the fix; escaping is not. `ORDER BY`, `LIMIT`, table and column names cannot be parameterized — whitelist them. Watch `IN (...)` lists, `LIKE` patterns (escape `%` and `_`), and ORM raw-query methods.

**Fix:** prepared statements / parameterized queries everywhere; least-privilege database user; never expose SQL errors to the client.

## 5. No input validation

**Grep:** `dangerouslySetInnerHTML`, `innerHTML`, `v-html`, unescaped template insertion of user text; request-body fields used without type/range checks (price, quantity, role, email); rich-text or Markdown rendered with HTML allowed.

**Check:** is there server-side validation of type, range, and allowed values? Client-side validation alone is not a control. XSS sources include form fields, search queries, file names, URL parameters and fragments, headers that get displayed, WebSocket messages, `postMessage` data, and `localStorage` values rendered into the page. SVG uploads can carry JavaScript; Markdown renderers can pass HTML through.

**Fix:** validate server-side (type, range, allowlist); encode output for its context (HTML, JS, URL, CSS each differ); use the framework's built-in escaping (React JSX, Vue `{{ }}`); sanitize rich HTML with an established library (DOMPurify) on an allowlist; serve user content under a Content Security Policy:

```
Content-Security-Policy: default-src 'self'; script-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'
```

Avoid `unsafe-inline` and `unsafe-eval` for scripts; use nonces or hashes for inline scripts. Add `X-Content-Type-Options: nosniff` and `X-Frame-Options: DENY`.

## 6. Open endpoints, SSRF & open redirect

**Grep:** `fetch(userUrl)`, `axios.get(url)`, webhook / URL-preview / import-from-URL features; `redirect(req.query.redirect)`, `res.redirect(next)`.

**Check (SSRF):** can the server be made to request an internal address? Block the bypass forms: decimal (`http://2130706433`), octal (`http://0177.0.0.1`), hex (`http://0x7f.0.0.1`), IPv6 loopback (`http://[::1]`), IPv4-mapped IPv6, shortened IP (`http://127.1`), DNS rebinding, CNAME to internal, redirect chains to internal, cloud metadata (`169.254.169.254`, `metadata.google.internal`). Resolve DNS first, validate the resolved IP is not private, pin that IP for the request, allowlist the scheme to HTTP/HTTPS, limit redirects (validate each hop), set a timeout, cap response size.

**Check (open redirect):** allowlist the destination host, or accept relative paths only (`/dashboard`, never `//evil.com`). Block the bypasses: `https://user@example.com`, `https://legit.com.evil.com`, `javascript:` and `data:` schemes, double URL encoding (`%252f%252fevil.com`), backslashes, null bytes, tab/newline, IDN homographs (convert to Punycode first), protocol-relative `//evil.com`, fragment tricks. Prefer an indirect mapping (`?redirect=dashboard` → lookup) over a raw URL.

## 7. Insecure file upload

**Grep:** upload handlers that check only the extension or the client-sent MIME type; files stored under their original name inside the webroot; no size limit.

**Check:** is the type validated by magic bytes *and* by parsing the file as its claimed type? Extension alone is bypassed by `shell.php.jpg`, double extensions, null bytes, and MIME spoofing. SVG can carry JavaScript; DOCX/XLSX are ZIPs of XML (XXE risk — disable external entities in the parser); archives can carry ZIP-slip paths (`../../../etc/passwd`).

**Magic bytes:** JPEG `FF D8 FF`, PNG `89 50 4E 47 0D 0A 1A 0A`, GIF `47 49 46 38`, PDF `25 50 44 46`, ZIP `50 4B 03 04`.

**Fix:** allowlist extensions, validate magic bytes, parse the file as its type, rename to a random UUID, store outside the webroot (or a separate domain / Supabase Storage bucket with its own policy), serve with `Content-Disposition: attachment` and `X-Content-Type-Options: nosniff`, never executable.

## 8. Session & JWT mistakes

**Grep:** `jwt.verify` without an `algorithms` allowlist; `alg: "none"`; a secret that is a short word or phrase; tokens stored in `localStorage` / `sessionStorage`; no `exp` claim; refresh tokens that never rotate.

**Check:** is the algorithm pinned server-side (never taken from the token header)? Is the HMAC secret 256+ bits of random data from the environment? Is `exp` always set and validated? Are tokens in `httpOnly`, `Secure`, `SameSite=Strict` cookies instead of storage XSS can read?

**Fix:**

```javascript
const token = jwt.sign(
  { sub: userId, iat: now, exp: now + 15 * 60, jti: crypto.randomUUID() },
  process.env.JWT_SECRET, { algorithm: 'HS256' }
);
res.cookie('token', token, { httpOnly: true, secure: true, sameSite: 'strict' });
jwt.verify(token, process.env.JWT_SECRET, { algorithms: ['HS256'] });
```

Rotate refresh tokens on use (invalidate the old one); regenerate the session on login; regenerate CSRF tokens on auth-state change.

**CSRF (same family):** every state-changing endpoint (POST/PUT/PATCH/DELETE, plus login, signup, password reset, OAuth callback) needs a token tied to the session, validated server-side, missing token = rejected. `SameSite` cookies are defense in depth, not a replacement. JSON APIs still need tokens — check `Origin`/`Referer` too. Never put a CSRF token in a URL, and never do state changes on GET.

## 9. Payment & webhook trust

**Grep:** `total`, `price`, or `amount` read from `req.body` in a checkout route; a Stripe webhook handler that never calls `stripe.webhooks.constructEvent`; a payment-success flag set from the client.

**Check:** is the amount looked up server-side from the products/orders table before the Stripe call? Is the webhook signature verified against the raw (unparsed) body with the endpoint secret? A handler that parses JSON first and then "verifies" is not verifying.

**Fix:** server-side price lookup; `stripe.webhooks.constructEvent(rawBody, signature, endpointSecret)`; idempotency on webhook handling (a retried event must not double-fulfil); never trust a client-sent "payment succeeded" flag.

## 10. Data-layer exposure

**Grep (Supabase):** `USING (true)`, `WITH CHECK (true)`, tables with RLS disabled, `service_role` key used from client code, Storage buckets with public policies that should be private.

**Grep (Firestore):** `allow read, write: if true`, rules that grant on `request.auth != null` alone for documents that hold another user's data, `allow read: if true` on user collections.

**Check:** read the policy/rule file in full. RLS enabled with a permissive policy is open. A filter in app code without a policy is not a control — anyone with the anon key can call the API directly. Check Storage rules the same way as table rules.

**Fix:** per-user policies (`USING (auth.uid() = owner_id)`), separate policies per operation (select/insert/update/delete), least privilege on the database role, and an error handler that returns a generic message while the detail goes to the server log only.

## Security headers (gate item, all apps)

```
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
Content-Security-Policy: [see family 5]
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Referrer-Policy: strict-origin-when-cross-origin
Cache-Control: no-store   # sensitive pages only
```

## Passwords (when the app has them)

Minimum 8 characters (12+ recommended), no maximum or a high one (128), all characters allowed, no forced character classes. Store with Argon2id, bcrypt, or scrypt — never MD5, SHA1, or plain SHA256.
