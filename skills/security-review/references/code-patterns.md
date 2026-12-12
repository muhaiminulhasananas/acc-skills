# Code Patterns (security-review reference)

Concrete secure/insecure shapes per domain. Adapt to the stack; the
invariants transfer even when syntax does not.

## Secrets
- Insecure: literal keys/passwords in source, `.env` committed, secrets in
  client bundles or mobile apps (extractable), same secret across envs.
- Secure: environment/secret-store injection, startup failure when missing,
  per-environment scoping, rotation without deploy, `.env*` gitignored with
  a committed `.env.example` containing names only.
- Verification: secret scanner over tree and history; grep for key prefixes;
  confirm rotation actually works by rotating a non-prod secret.

## Input validation
- Schema-validate at the boundary (types, lengths, ranges, formats, unknown
  fields rejected where strictness matters). Allowlist over denylist.
- File uploads: max size/count, content sniffing, extension allowlist,
  generated storage names, storage outside web root, safe serving headers
  (`Content-Disposition`, `X-Content-Type-Options: nosniff`), malware scan
  when files are shared between users.
- Error responses: field-level validation errors are fine; internal
  exceptions become generic 500s with detail only in server logs.

## Injection family
- SQL/NoSQL: bound parameters everywhere; identifiers (sort columns, table
  names) via allowlist mapping, never interpolation. ORM raw fragments get
  the same scrutiny as hand-written SQL.
- Command: argument arrays, no shell; if a shell is unavoidable, allowlist
  the variable parts.
- Path: normalize, then verify the resolved path is under the allowed root;
  reject absolute paths and `..` after decoding (double-encoding included).
- SSRF: allowlist hosts/schemes, resolve and block private/link-local/
  metadata addresses, re-validate after redirects, timeouts, response size caps.
- Template/XXE/deserialization: sandboxed templates, external entities off,
  signed or schema-typed deserialization only.
- XSS: context-aware encoding by default (framework escaping), sanitization
  library with tag/attribute allowlist for rich text, CSP as second layer:
  `default-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors
  'none'` and script sources without `unsafe-inline`/`unsafe-eval` where
  feasible; treat exceptions as documented compatibility debt.

## AuthN/AuthZ
- Tokens in `HttpOnly; Secure; SameSite` cookies for browser apps, not
  localStorage (XSS-readable). Bearer tokens for APIs with short expiry.
- Authorization per object in the service layer; row-level security in the
  database (e.g. Postgres/Supabase RLS policies `auth.uid() = owner_id`) as
  defense in depth where the platform supports it — and test policies with
  two users, because an untested policy is a hope.
- Password reset/invite: single-use, expiring, hashed at rest, enumeration-
  resistant responses, sessions revoked on credential change.
- Wallet/blockchain features (when present): verify signatures over a
  server-issued nonce message, validate recipient/amount/balance server-side,
  never blind-sign, treat client-reported transaction success as untrusted
  until confirmed on-chain.

## CSRF, CORS, headers, rate limits
- CSRF tokens or SameSite=Strict/Lax reasoning documented per route class;
  state-changing GETs are defects.
- CORS exact-origin allowlist; credentials only with named origins.
- Headers: CSP, `X-Content-Type-Options: nosniff`, frame restrictions,
  `Referrer-Policy`, HSTS in production.
- Rate limits: per-IP and per-account on auth/reset/OTP/search/export;
  stricter on expensive operations; 429 with `Retry-After`; alert on bursts.

## Logging and errors
- Never log passwords, tokens, full payment data, session IDs. Log user ID,
  event, outcome, correlation ID.
- Generic user-facing errors; stack traces server-side only; no SQL or
  filesystem paths in responses.

## Dependencies
- Lockfiles committed; CI installs from lockfile (`npm ci` class commands);
  audit gate on high/critical; automated update PRs; new-dependency review
  includes install scripts, maintainer health, and transitive count.

## Security tests to require
```text
unauthenticated request to protected route        -> 401
wrong-role request to admin route                 -> 403
other tenant's object ID                          -> 404 (or 403 per policy)
invalid input shapes                              -> 400, no state change
upload with spoofed type / oversize               -> rejected, nothing stored
rate limit exceeded                               -> 429 after threshold
webhook with bad signature                        -> rejected, no fulfillment
```
Each maps to a finding class; a review that cannot point at these tests for
sensitive features is incomplete.

## Pre-deployment checklist
Secrets externalized and rotatable; validation on all inputs; parameterized
queries; XSS encoding + CSP; CSRF posture correct; authN/Z per object; rate
limits; HTTPS/HSTS; headers; generic errors; clean logs; dependencies
audited; RLS where applicable; CORS allowlisted; uploads constrained;
webhook signatures verified; backups restore-tested.

## Worked code shapes

### Validation boundary (TypeScript/zod shape)
```ts
const CreateUser = z.object({
  email: z.string().email(),
  name: z.string().min(1).max(100),
  age: z.number().int().min(0).max(150),
});
export async function createUser(input: unknown) {
  const parsed = CreateUser.safeParse(input);
  if (!parsed.success) return { ok: false, errors: parsed.error.issues };
  return db.users.create(parsed.data);   // only validated data flows onward
}
```
Invariant: downstream code receives parsed types, never raw `unknown` cast
to a type. Casts (`as CreateUser`) without parsing are a review finding.

### Upload validation shape
```ts
function checkUpload(file: { size: number; type: string; name: string }) {
  if (file.size > 5 * 1024 * 1024) throw new Error("too large");
  const okTypes = ["image/jpeg", "image/png", "image/gif"];
  if (!okTypes.includes(file.type)) throw new Error("bad type");
  const ext = file.name.toLowerCase().match(/\.[^.]+$/)?.[0];
  if (!ext || ![".jpg", ".jpeg", ".png", ".gif"].includes(ext))
    throw new Error("bad extension");
}
```
Plus server-side content sniffing and generated storage names; client checks
are UX, server checks are security. Note: never embed a literal positional
placeholder token in docs/code samples for query parameters — use `?` and
name the driver's placeholder syntax in prose, so sample code cannot be
mangled by templating into string-concatenated SQL.

### Parameterized query shape
```ts
// Insecure: string interpolation into SQL
db.query(`SELECT * FROM users WHERE email = '${email}'`);
// Secure: value in the params array, placeholder in the string
db.query("SELECT * FROM users WHERE email = ?", [email]);
// ORM/query-builder equivalent with bound parameters is equally fine;
// raw fragments inside ORMs get the same review as hand-written SQL.
```

### Session cookie shape
```text
Set-Cookie: session=<opaque>; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=3600
```
`SameSite=Lax` when cross-site top-level navigation must carry the session;
`Strict` otherwise. Token in localStorage is XSS-readable — finding.

### Authorization shape
```ts
export async function deleteUser(targetId: string, requester: Session) {
  if (requester.role !== "admin") return forbidden();
  await db.users.delete({ where: { id: targetId } });
}
// Object-level variant: scope the query itself
const invoice = await db.invoices.findFirst({
  where: { id, workspaceId: session.workspaceId },
});
if (!invoice) return notFound();   // 404, existence not leaked
```

### Row-level security shape (Postgres/Supabase)
```sql
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
CREATE POLICY "own workspace read" ON invoices FOR SELECT
  USING (workspace_id = (auth.jwt() ->> 'workspace_id')::uuid);
CREATE POLICY "own workspace write" ON invoices FOR UPDATE
  USING (workspace_id = (auth.jwt() ->> 'workspace_id')::uuid)
  WITH CHECK (workspace_id = (auth.jwt() ->> 'workspace_id')::uuid);
```
Test with two tenants; check INSERT/DELETE policies exist, not only SELECT.

### Rich-text sanitization shape
```ts
const clean = DOMPurify.sanitize(html, {
  ALLOWED_TAGS: ["b", "i", "em", "strong", "p", "a"],
  ALLOWED_ATTR: ["href"],   // plus href scheme validation
});
```
Allowlist tags/attributes; validate URL schemes (`javascript:` rejected);
CSP remains the second layer, not the only one.

### CSP shape (start strict, loosen with a removal plan)
```text
default-src 'self'; base-uri 'self'; object-src 'none';
frame-ancestors 'none'; script-src 'self'; style-src 'self';
img-src 'self' data: https:; font-src 'self';
connect-src 'self' https://api.example.com
```
`unsafe-inline`/`unsafe-eval` neutralize much of CSP; treat as temporary
debt with an owner and date.

### CSRF shape
Token verified server-side on every state-changing cookie-authenticated
request (header token compared to session-bound value), SameSite cookies as
defense in depth, double-submit pattern where server sessions are absent.

### Rate-limit shape
General API limit (e.g. 100 requests / 15 min / IP as a starting point),
stricter on expensive/search/auth endpoints (e.g. 10 / min), per-account
limits for authenticated abuse, 429 + `Retry-After`, alerting on bursts.
Tune from traffic data; the numbers above are starting points, not doctrine.

### Logging/error shape
```ts
log.info("login", { userId, outcome });          // never password/token
log.info("payment", { userId, last4 });          // never card number/cvv
catch (e) { log.error("internal", e); return json({ error: "An error occurred" }, 500); }
```

### Dependency hygiene commands
```bash
npm audit            # known vulnerabilities
npm audit fix        # only reviewed, tested fixes — not blind
npm outdated
npm ci               # lockfile-exact install in CI (not npm install)
```
Commit lockfiles; enable automated update PRs; review install scripts of
new dependencies.

### Blockchain/wallet checks (when present)
Verify wallet ownership by signature over a server-issued message/nonce;
validate transaction recipient, amount cap, and balance server-side before
acting; confirm on-chain before fulfilling; never blind-sign user payloads.
