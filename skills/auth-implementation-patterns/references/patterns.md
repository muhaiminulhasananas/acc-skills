# Auth Patterns — Corrected Reference

Condensed pattern library for the auth-implementation-patterns skill. Every
snippet is written for this skill: it fixes the unsafe shapes in the GitHub
original (wshobson/agents, `plugins/developer-essentials/skills/
auth-implementation-patterns/`), which stored refresh tokens without rotation,
returned tokens in JSON bodies, never pinned the JWT algorithm, and had no
password-reset flow. Secrets appear only as `process.env.*` names — never
values. Adapt the store calls (`db.*`) to the real data layer; on the user's
stack prefer Supabase Auth + RLS over hand-rolling any of this.
`hashToken` = SHA-256 of the presented token, `randomToken` =
`crypto.randomBytes(32)`, `daysFromNow(n)` = date arithmetic, `DUMMY_HASH`
= a constant valid bcrypt/argon2 hash used so the login timing is the
same whether or not the user exists — define all four in the
implementation, they are not library functions.

## §1 JWT with rotation (fixes the original)

```typescript
import jwt from "jsonwebtoken";

// FIX 1 — pin the algorithm. The original called jwt.verify with no
// `algorithms` option, so a token could smuggle in `alg: none`.
const ACCESS_OPTS = { expiresIn: "15m" } as const;

function signAccess(user: { id: string; email: string }) {
  return jwt.sign(
    { sub: user.id, email: user.email },
    process.env.JWT_SECRET!,
    { ...ACCESS_OPTS, algorithm: "HS256", issuer: "shop-example", audience: "shop-example-api" },
  );
}

function verifyAccess(token: string) {
  // FIX 2 — verify signature AND alg AND iss/aud AND exp, every time.
  return jwt.verify(token, process.env.JWT_SECRET!, {
    algorithms: ["HS256"],
    issuer: "shop-example",
    audience: "shop-example-api",
  });
}

// FIX 3 — refresh tokens are opaque, hashed at rest, and ROTATE.
// The original stored them and reused them forever: a stolen refresh
// token worked until its 7-day expiry.
interface RefreshTokenRow { tokenHash: string; userId: string; familyId: string; expiresAt: Date; }

async function rotateRefresh(oldToken: string) {
  const oldHash = hashToken(oldToken); // SHA-256 of the presented token
  const stored = await db.refreshTokens.findOne({ tokenHash: oldHash });
  if (!stored || stored.expiresAt < new Date()) {
    // FIX 4 — reuse detection: this token was already rotated, so it was
    // stolen. Revoke the whole family, log a security event.
    if (stored) await db.refreshTokens.deleteMany({ familyId: stored.familyId });
    throw new Error("Invalid refresh token");
  }
  await db.refreshTokens.deleteOne({ tokenHash: oldHash });
  const next = randomToken(); // CSPRNG, >= 32 bytes
  await db.refreshTokens.create({
    tokenHash: hashToken(next), userId: stored.userId,
    familyId: stored.familyId, expiresAt: daysFromNow(7),
  });
  // Re-read the user so the new access token carries current data —
  // never sign a token from stale or placeholder values.
  const user = await db.users.findById(stored.userId);
  if (!user) throw new Error("User not found");
  return { accessToken: signAccess({ id: user.id, email: user.email }), refreshToken: next };
}
```

Transport: access token in the `Authorization: Bearer` header or an
httpOnly cookie; refresh token **only** in an httpOnly, `Secure`,
`SameSite=Lax` cookie — never in a JSON body, never in a URL (the original
returned both tokens in the register/login JSON response and accepted the
refresh token from the request body).

## §2 Sessions (Express + Redis)

```typescript
import session from "express-session";
import RedisStore from "connect-redis";

app.use(session({
  store: new RedisStore({ client: redisClient }),
  secret: process.env.SESSION_SECRET!, // env var only, never in code
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: process.env.NODE_ENV === "production",
    httpOnly: true,
    maxAge: 24 * 60 * 60 * 1000,
    sameSite: "lax",
  },
}));

// Regenerate the session id on login (fixation defence); destroy on logout.
app.post("/api/auth/login", async (req, res) => {
  const user = await db.users.findOne({ email: req.body.email });
  // Same message + same timing whether the user exists or not; always run
  // the hash compare (against a dummy hash when there is no user).
  const hash = user?.passwordHash ?? DUMMY_HASH;
  if (!(await verifyPassword(req.body.password, hash)) || !user) {
    return res.status(401).json({ error: "Invalid credentials" });
  }
  req.session.regenerate(() => {
    req.session.userId = user.id;
    res.json({ user: { id: user.id, email: user.email } });
  });
});
```

CSRF: `SameSite` is a layer, not the defence — add a synchroniser token
(or an `Origin` check) on every state-changing request.

## §3 OAuth2 / OIDC callback (code + PKCE)

```typescript
// Authorization request: state (CSRF) + PKCE code_challenge are mandatory.
// Callback: verify state, exchange the code server-side, verify the
// id_token (signature, iss, aud = your client id, exp, nonce), then
// find-or-create the local user and issue YOUR OWN session/token.
app.get("/api/auth/google/callback",
  passport.authenticate("google", { session: false }),
  (req, res) => {
    const tokens = issueOwnTokens(req.user);
    // FIX — the original redirected with the token in the URL query string.
    // Query strings land in browser history, server logs, Referer headers.
    res.cookie("refresh_token", tokens.refreshToken, {
      httpOnly: true,
      secure: process.env.NODE_ENV === "production",
      sameSite: "lax",
      maxAge: 7 * 24 * 60 * 60 * 1000,
    });
    res.redirect(`${process.env.FRONTEND_URL}/auth/callback`);
  });
```

## §4 RBAC, permissions, ownership

```typescript
enum Role { CUSTOMER = "customer", RIDER = "rider", SHOP_OWNER = "shop_owner", ADMIN = "admin" }
const roleHierarchy: Record<Role, Role[]> = {
  [Role.ADMIN]: [Role.ADMIN, Role.SHOP_OWNER, Role.RIDER, Role.CUSTOMER],
  [Role.SHOP_OWNER]: [Role.SHOP_OWNER, Role.CUSTOMER],
  [Role.RIDER]: [Role.RIDER, Role.CUSTOMER],
  [Role.CUSTOMER]: [Role.CUSTOMER],
};

// Middleware order: authenticate -> authorize -> load resource -> ownership -> handler.
function requireRole(...roles: Role[]) {
  return (req, res, next) => {
    if (!req.user) return res.status(401).json({ error: "Not authenticated" });
    // FIX — re-check the role server-side on every request. The original
    // trusted the role claim carried in the JWT and never re-checked it.
    if (!roles.some((r) => roleHierarchy[req.user.role].includes(r))) {
      return res.status(403).json({ error: "Insufficient permissions" });
    }
    next();
  };
}

// Ownership: the tenant/owner id comes from the VERIFIED identity, never
// from req.body / req.query / a client header.
async function requireOwnership(req, res, next) {
  const order = await db.orders.findById(req.params.id);
  if (!order) return res.status(404).json({ error: "Resource not found" });
  if (req.user.role !== Role.ADMIN && order.riderId !== req.user.id) {
    return res.status(403).json({ error: "Not authorized" });
  }
  next();
}
```

Field whitelist: a user may update their own profile but never their own
`role` — accept an explicit allow-list of fields, never the raw body.

## §5 Passwords

- Hash with argon2id (first choice) or bcrypt cost 12. Never MD5/SHA-1/
  plain SHA-256, never reversible encryption.
- Policy: ≥ 12 characters + breached-password check on signup/change.
  Enforced server-side; client meters are hints only.
- Reset (missing entirely from the original): generic "if an account
  exists, a link was sent" reply; random ≥ 32-byte token, stored **hashed**,
  ≤ 1 h expiry, single-use; on use, revoke all sessions + refresh tokens.
- Email verification: same shape, ≤ 24 h expiry, single-use; unverified
  accounts cannot do sensitive actions.

## §6 Supabase Auth mapping (the user's stack — prefer this)

- Email + OAuth providers are dashboard config, not code. The SDK holds
  the session and rotates refresh tokens for you.
- Server: read the JWT from the `Authorization` header, verify against the
  project's JWKS; map `sub` → user, `app_metadata` → role.
- Authorization lives in RLS policies (`auth.uid()`-based) — one policy
  per table per operation; test each with a cross-tenant read attempt.
- Android (ExampleApp): tokens in `EncryptedSharedPreferences` via
  the SDK only. Never plain `SharedPreferences`, never logs, never URLs.
