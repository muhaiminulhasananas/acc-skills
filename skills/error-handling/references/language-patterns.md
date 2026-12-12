# Error Handling — Language Patterns and Resilience Reference

Depth reference: typed errors in TypeScript/Python/Go, result types, API
envelopes, React boundaries, retry/backoff, circuit breaking, and the
user-message layer. Examples are illustrative — adapt names to your domain,
keep the structure.

## 1. Principles that decide everything else

1. **Fail fast and loudly** at the boundary where the error occurs.
2. **Typed errors over strings** — errors are values code can branch on.
3. **User message ≠ developer message** — friendly text out, full context in logs.
4. **Never swallow silently** — every catch handles, re-throws, or logs.
5. **Errors are API contract** — document every code a client may receive;
   changing a code is a breaking change.

Classify before handling: *expected* failures (not found, validation, conflict)
belong in types/results; *unexpected* failures (bugs, infra) belong in logs
and generic 500s; *transient* failures (timeouts, 502/503, rate limits) are
the only retry candidates.

## 2. TypeScript: typed hierarchy

```ts
export class AppError extends Error {
  constructor(
    message: string,
    public readonly code: string,
    public readonly statusCode = 500,
    public readonly details?: unknown,
  ) {
    super(message);
    this.name = this.constructor.name;
    // Repair the prototype chain broken by transpiling class-extends-Error,
    // so `instanceof` keeps working in ES5 output.
    Object.setPrototypeOf(this, new.target.prototype);
  }
}
export class NotFoundError extends AppError {
  constructor(resource: string, id: string) {
    super(`${resource} not found: ${id}`, 'NOT_FOUND', 404);
  }
}
export class ValidationError extends AppError {
  constructor(message: string, details: { field: string; message: string }[]) {
    super(message, 'VALIDATION_ERROR', 422, details);
  }
}
export class UnauthorizedError extends AppError {
  constructor(reason = 'Authentication required') { super(reason, 'UNAUTHORIZED', 401); }
}
export class RateLimitError extends AppError {
  constructor(public readonly retryAfterMs: number) {
    super('Rate limit exceeded', 'RATE_LIMITED', 429);
  }
}
```

Stable `code` strings are the contract; messages may be reworded, codes may not.

## 3. Result pattern for expected failure

Where failure is common (parsing, lookups, external calls), return it instead
of throwing — callers cannot forget a branch the type system forces:

```ts
type Result<T, E = AppError> = { ok: true; value: T } | { ok: false; error: E };
const ok = <T>(value: T): Result<T> => ({ ok: true, value });
const err = <E>(error: E): Result<never, E> => ({ ok: false, error });

async function fetchUser(id: string): Promise<Result<User>> {
  try {
    const user = await db.users.findUnique({ where: { id } });
    return user ? ok(user) : err(new NotFoundError('User', id));
  } catch {
    return err(new AppError('Database error', 'DB_ERROR'));
  }
}
const r = await fetchUser(id);
if (!r.ok) { logger.error('fetch failed', { error: r.error }); return; }
use(r.value); // narrowed by the discriminant
```

Don't Result-ify everything: programmer errors should still throw loudly.

## 4. API error handler (one envelope everywhere)

```ts
function handleApiError(error: unknown): NextResponse {
  if (error instanceof AppError) {
    return NextResponse.json(
      { error: { code: error.code, message: error.message,
                 ...(error.details ? { details: error.details } : {}) } },
      { status: error.statusCode });
  }
  if (error instanceof z.ZodError) {
    return NextResponse.json(
      { error: { code: 'VALIDATION_ERROR', message: 'Request validation failed',
                 details: error.issues.map(i =>
                   ({ field: i.path.join('.'), message: i.message })) } },
      { status: 422 });
  }
  console.error('Unexpected error:', error); // full context server-side only
  return NextResponse.json(
    { error: { code: 'INTERNAL_ERROR', message: 'An unexpected error occurred' } },
    { status: 500 });
}
```

Envelope invariant: `{ error: { code, message, details? } }` on every failure
path, including framework-generated ones — clients write one parser.

## 5. React error boundary

Class component (hooks cannot catch render errors): `getDerivedStateFromError`
flips to fallback state; `componentDidCatch(error, info)` reports to telemetry.
Wrap at route/feature granularity, not one boundary for the whole app — a
crashed widget should not blank the page. Fallback UI offers recovery
(retry/reload), never a stack trace.

## 6. Python: hierarchy + FastAPI handlers

Mirror the same shape: `AppError(Exception)` carrying `message`, `code`,
`status_code`; subclasses `NotFoundError` (404), `ValidationError` (422, with
`details` list). Register two FastAPI handlers: one for `AppError` returning
`{"error": {"code": ..., "message": ...}}` at its status; one catch-all
`Exception` handler that `logger.exception(...)`s the traceback and returns a
generic 500 `INTERNAL_ERROR`. Never let the catch-all echo `str(exc)` to
clients — exception text leaks paths, SQL, and secrets.

## 7. Go: sentinel errors and wrapping

```go
var (
    ErrNotFound     = errors.New("not found")
    ErrUnauthorized = errors.New("unauthorized")
    ErrConflict     = errors.New("conflict")
)
func (r *UserRepository) FindByID(ctx context.Context, id string) (*User, error) {
    user, err := r.db.QueryRow(ctx, "SELECT * FROM users WHERE id = $1", id)
    if errors.Is(err, sql.ErrNoRows) {
        return nil, fmt.Errorf("user %s: %w", id, ErrNotFound) // wrap, don't replace
    }
    if err != nil {
        return nil, fmt.Errorf("querying user %s: %w", id, err)
    }
    return user, nil
}
```

Handlers branch with `errors.Is` (not string matching): not-found → 404,
unauthorized → 403 with a bland message, default → log + 500 generic. `%w`
preserves the chain; `%v` destroys it. Add context at each layer ("querying
user X"), never duplicate the same phrase at every layer.

## 8. Retry with exponential backoff + jitter

```ts
interface RetryOptions {
  maxAttempts?: number;   // default 3
  baseDelayMs?: number;   // default 500
  maxDelayMs?: number;    // default 10_000
  retryIf?: (e: unknown) => boolean;
}
async function withRetry<T>(fn: () => Promise<T>, o: RetryOptions = {}): Promise<T> {
  const { maxAttempts = 3, baseDelayMs = 500, maxDelayMs = 10_000,
          retryIf = () => true } = o;
  let last: unknown;
  for (let attempt = 1; attempt <= maxAttempts; attempt++) {
    try { return await fn(); }
    catch (e) {
      last = e;
      if (attempt === maxAttempts || !retryIf(e)) throw e;
      const delay = Math.min(baseDelayMs * 2 ** (attempt - 1)
                             + Math.random() * baseDelayMs, maxDelayMs);
      await new Promise(r => setTimeout(r, delay));
    }
  }
  throw last;
}
// Retry transient failures only — never 4xx client errors:
await withRetry(fetchData, {
  retryIf: e => !(e instanceof AppError && e.statusCode < 500),
});
```

Rules: honour `Retry-After` on 429 instead of your own schedule; retry only
idempotent operations (or attach idempotency keys); cap total elapsed time,
not just attempts; jitter is mandatory — synchronised retries are a
self-inflicted thundering herd.

## 9. Circuit breaker (when retries make it worse)

Retries help a blip; against a dead dependency they multiply load. A breaker
tracks failures in a window: closed → (threshold crossed) open, fail fast for
a cooldown → half-open, allow one probe → success closes, failure re-opens.
Tune: failure threshold (e.g. 50% over ≥20 calls), cooldown (30–60 s),
probe count (1). Pair with a fallback (cached/stale data, degraded feature)
and an alert — an open breaker nobody hears about is a silent outage. Timeout
every outbound call; an unbounded wait defeats both retry and breaker.

## 10. User-facing messages

Map codes to human text; keep internals out: NOT_FOUND → "The requested item
could not be found." UNAUTHORIZED → "Please sign in to continue." FORBIDDEN →
"You don't have permission to do that." VALIDATION_ERROR → "Please check your
input and try again." RATE_LIMITED → "Too many requests. Please wait a moment
and try again." INTERNAL_ERROR → "Something went wrong on our end. Please try
again later." Unknown codes fall back to INTERNAL_ERROR text. Include a
correlation/request id in the UI ("quote this id") so support can find the log
line without exposing it.

## 11. Edge cases

Fire-and-forget promises without `.catch` (unhandled rejection, lost error) ·
catching and re-throwing a *new* error without `cause` (chain lost) · logging
at every layer (one error, five log lines, alert fatigue) — log once at the
boundary that handles it · retrying inside a transaction · treating 409
conflict as retryable without re-reading state · error details echoing user
input into HTML (XSS via error message).

## 12. Pre-merge checklist

Every catch handles/re-throws/logs · envelope shape uniform · no stack traces
or internals user-visible · full context logged server-side with correlation
id · custom errors extend the base with a stable code · async errors surface
to callers, no unhandled fire-and-forget · retries only on transient,
idempotent operations with backoff+jitter+cap · breaker + timeout on
unreliable dependencies · React features wrapped in boundaries · new codes
documented in the API contract.
