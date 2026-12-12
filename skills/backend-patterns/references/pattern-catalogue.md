# Backend Pattern Catalogue (backend-patterns reference)

Concrete shapes behind the rules in `SKILL.md`, written for a
TypeScript Node stack (Express / Next.js API routes, Supabase-style
data access) and transferable to any server framework. Activate this
material when designing REST or GraphQL endpoints, implementing
repository/service/controller layers, optimizing queries (N+1,
indexing, pooling), adding caching (Redis, in-memory, HTTP headers),
setting up background jobs, structuring error handling and
validation, or building middleware (auth, logging, rate limiting).

## REST surface

Resource-based URLs, verbs from HTTP, filtering/sorting/pagination
via query parameters:

```text
GET    /api/markets                  list
GET    /api/markets/:id              one
POST   /api/markets                  create
PUT    /api/markets/:id              replace
PATCH  /api/markets/:id              partial update
DELETE /api/markets/:id              delete
GET    /api/markets?status=active&sort=volume&limit=20&offset=0
```

Cap `limit` server-side regardless of what the client asks for, and
give every list a deterministic sort with a tiebreaker (usually the
primary key) or pagination will duplicate and skip rows under
concurrent writes. See `api-design` for the contract side: response
envelopes, error shapes, versioning.

## Repository pattern

The repository owns data access behind an interface; services depend
on the interface, so storage can change and services unit-test
against fakes.

```typescript
interface MarketRepository {
  findAll(filters?: MarketFilters): Promise<Market[]>
  findById(id: string): Promise<Market | null>
  findByIds(ids: string[]): Promise<Market[]>
  create(data: NewMarket): Promise<Market>
  update(id: string, data: MarketPatch): Promise<Market>
  delete(id: string): Promise<void>
}

class SupabaseMarketRepository implements MarketRepository {
  async findAll(filters?: MarketFilters): Promise<Market[]> {
    let query = supabase.from('markets').select('id, name, status, volume')
    if (filters?.status) query = query.eq('status', filters.status)
    if (filters?.limit)  query = query.limit(filters.limit)
    const { data, error } = await query
    if (error) throw new Error(error.message)
    return data
  }
  // findById / create / update / delete analogous
}
```

Anti-pattern: a repository that mirrors the ORM one-to-one with no
added boundary. That is indirection without value — add the layer
when it hides something real (query composition, tenant scoping,
storage migration), not by reflex.

## Service layer

Business logic and orchestration live here; services know nothing
about HTTP status codes. Example: semantic search where ranking is
business logic and fetching is data access — note the score lookup
must not degrade into an O(n²) `find` inside `sort` on large result
sets; build a `Map` first when n is more than trivial.

```typescript
class MarketService {
  constructor(private marketRepo: MarketRepository) {}

  async searchMarkets(query: string, limit = 10): Promise<Market[]> {
    const embedding = await generateEmbedding(query)
    const results = await this.vectorSearch(embedding, limit)
    const markets = await this.marketRepo.findByIds(results.map(r => r.id))
    const score = new Map(results.map(r => [r.id, r.score]))
    return markets.sort((a, b) => (score.get(b.id) ?? 0) - (score.get(a.id) ?? 0))
  }

  private async vectorSearch(embedding: number[], limit: number) { /* … */ }
}
```

## Middleware pattern

Cross-cutting concerns wrap handlers uniformly instead of being
reinvented per route. Auth middleware verifies the bearer token,
attaches the principal, and rejects with 401 before the handler runs:

```typescript
export function withAuth(handler: NextApiHandler): NextApiHandler {
  return async (req, res) => {
    const token = req.headers.authorization?.replace('Bearer ', '')
    if (!token) return res.status(401).json({ error: 'Unauthorized' })
    try {
      req.user = await verifyToken(token)
      return handler(req, res)
    } catch {
      return res.status(401).json({ error: 'Invalid token' })
    }
  }
}

export default withAuth(async (req, res) => { /* req.user available */ })
```

Ordering matters: request-id/logging outermost, then rate limiting,
then auth, then the handler, with the error handler wrapping all of
it. A rate limiter placed after expensive auth work protects nothing.

## Database discipline

Select only needed columns — smaller payloads, stable contracts when
schemas grow, index-friendly queries:

```typescript
const { data } = await supabase
  .from('markets')
  .select('id, name, status, volume')   // not select('*')
  .eq('status', 'active')
  .order('volume', { ascending: false })
  .limit(10)
```

Kill N+1s by batching. Any `await` inside a loop over rows is a
suspect: collect IDs, one query, join in memory with a map.

```typescript
// Bad: one query per market
for (const market of markets) {
  market.creator = await getUser(market.creator_id)
}
// Good: one query total
const creators = await getUsers(markets.map(m => m.creator_id))
const byId = new Map(creators.map(c => [c.id, c]))
markets.forEach(m => { m.creator = byId.get(m.creator_id) })
```

Transactions for multi-write invariants: if two writes must succeed
or fail together they are one transaction — or one RPC/stored
function where the platform requires it (e.g. a Supabase
`create_market_with_position(market_data jsonb, position_data jsonb)`
plpgsql function whose exception handler rolls back automatically).
Never simulate atomicity with try/catch and compensating deletes;
the compensating delete is exactly what fails during the outage that
caused the first failure. Index for your actual query shapes
(filters + sort together) and check with `EXPLAIN` before/after on
realistic volume. Pool connections with sane limits: a serverless
function opening unbounded connections exhausts the database before
it exhausts itself.

## Caching: cache-aside and its rules

Check cache → miss → load → store with TTL → return. Invalidate on
write by deleting the key; do not update it in place from multiple
paths.

```typescript
class CachedMarketRepository implements MarketRepository {
  constructor(private base: MarketRepository, private redis: RedisClient) {}

  async findById(id: string): Promise<Market | null> {
    const cached = await this.redis.get(`market:${id}`)
    if (cached) return JSON.parse(cached)
    const market = await this.base.findById(id)
    if (market) await this.redis.setex(`market:${id}`, 300, JSON.stringify(market))
    return market
  }

  async invalidateCache(id: string): Promise<void> {
    await this.redis.del(`market:${id}`)
  }
}
```

The same shape as a free function (`getMarketWithCache`) is fine when
there is no repository to decorate. Rules that keep caches honest:

- Cache only what is measurably hot or expensive; every cache is a
  consistency liability with a TTL-shaped apology. TTLs (300s above)
  are chosen by staleness tolerance and stated in code.
- Keys include every dimension the value depends on — tenant, locale,
  version. A key missing the tenant is a data leak with good hit
  rates. Never cache per-user authorized data under a shared key.
- Hot keys expiring under load stampede the database; add jitter to
  TTLs or a lock/early-refresh for genuinely hot entries.
- Decide the failure mode when Redis is down: fall through to the
  database (availability) or fail closed (correctness for auth-ish
  data). "Whatever the code happens to do" is not a decision.
- Negative caching (caching "not found") needs a much shorter TTL,
  or newly created resources stay invisible.

## Errors: one handler, two error classes

Domain errors carry status/code; one centralized handler maps them
to the standard error body. Validation errors (e.g. Zod) become 400
with issue details; unexpected errors log with context and return a
generic 500 — internals never leak to clients.

```typescript
class ApiError extends Error {
  constructor(public statusCode: number, public message: string,
              public isOperational = true) {
    super(message)
    Object.setPrototypeOf(this, ApiError.prototype)
  }
}

export function errorHandler(error: unknown, req: Request): Response {
  if (error instanceof ApiError) {
    return NextResponse.json({ success: false, error: error.message },
                             { status: error.statusCode })
  }
  if (error instanceof z.ZodError) {
    return NextResponse.json(
      { success: false, error: 'Validation failed', details: error.issues },
      { status: 400 })
  }
  console.error('Unexpected error:', error)
  return NextResponse.json({ success: false, error: 'Internal server error' },
                           { status: 500 })
}

export async function GET(request: Request) {
  try {
    const data = await fetchData()
    return NextResponse.json({ success: true, data })
  } catch (error) {
    return errorHandler(error, request)
  }
}
```

Distinguish operational errors (expected: not found, conflict,
validation — the `isOperational` flag) from programmer errors (bugs:
log loudly, alert, fix). A handler that treats both the same either
pages you for user typos or hides real defects as 400s.

## Retries with exponential backoff

Retry only what is retryable: transient network/5xx/timeout failures
on idempotent operations, backoff 1s → 2s → 4s with jitter and a cap.
Never blindly retry non-idempotent writes — use idempotency keys so
the retry is safe by construction. Timeouts on every outbound call;
a dependency without a timeout is a queue of hung requests waiting
for traffic.

```typescript
async function fetchWithRetry<T>(fn: () => Promise<T>, maxRetries = 3): Promise<T> {
  let lastError: Error
  for (let i = 0; i < maxRetries; i++) {
    try { return await fn() }
    catch (error) {
      lastError = error as Error
      if (i < maxRetries - 1) {
        const delay = Math.pow(2, i) * 1000   // 1s, 2s, 4s (+ jitter in prod)
        await new Promise(r => setTimeout(r, delay))
      }
    }
  }
  throw lastError!
}
const data = await fetchWithRetry(() => fetchFromAPI())
```

## Authentication and authorization

Verify JWTs in middleware, attach the principal, then authorize
per-resource in the service/handler: ownership and role checks on
*this* resource, every request. Route-level "logged in" checks do
not stop user A reading user B's data by ID.

```typescript
import jwt from 'jsonwebtoken'

interface JWTPayload { userId: string; email: string; role: 'admin' | 'user' }

export function verifyToken(token: string): JWTPayload {
  try {
    return jwt.verify(token, process.env.JWT_SECRET!) as JWTPayload
  } catch {
    throw new ApiError(401, 'Invalid token')
  }
}

export async function requireAuth(request: Request) {
  const token = request.headers.get('authorization')?.replace('Bearer ', '')
  if (!token) throw new ApiError(401, 'Missing authorization token')
  return verifyToken(token)
}

export async function GET(request: Request) {
  const user = await requireAuth(request)
  const data = await getDataForUser(user.userId)
  return NextResponse.json({ success: true, data })
}
```

Role-based access as named permissions, not scattered role-string
comparisons:

```typescript
type Permission = 'read' | 'write' | 'delete' | 'admin'
interface User { id: string; role: 'admin' | 'moderator' | 'user' }

const rolePermissions: Record<User['role'], Permission[]> = {
  admin:     ['read', 'write', 'delete', 'admin'],
  moderator: ['read', 'write', 'delete'],
  user:      ['read', 'write'],
}

export function hasPermission(user: User, permission: Permission): boolean {
  return rolePermissions[user.role].includes(permission)
}

export function requirePermission(permission: Permission) {
  return (handler: (request: Request, user: User) => Promise<Response>) =>
    async (request: Request) => {
      const user = await requireAuth(request)
      if (!hasPermission(user, permission)) {
        throw new ApiError(403, 'Insufficient permissions')
      }
      return handler(request, user)
    }
}

export const DELETE = requirePermission('delete')(
  async (request: Request, user: User) => new Response('Deleted', { status: 200 })
)
```

Passwords hashed with a real KDF (argon2/bcrypt); tokens short-lived
with refresh rotation; secrets from env/secret store, never code.
Pin the JWT algorithm allowlist explicitly — accepting whatever
`alg` the token header claims is the classic verification bypass.

## Rate limiting

Shared store (Redis, gateway, or platform limiter) so limits hold
across instances. Per-process in-memory counters reset on deploy,
split across replicas, and fail open in serverless/multi-instance
deployments — decoration, not protection. Key by identity for
authenticated traffic, IP for anonymous; return `429` with
`Retry-After` and standard headers; stricter limits on auth and
expensive endpoints. The backend layer owns the integration point
and error shape; `api-design` owns the HTTP contract and
`security-review` the abuse-case review.

## Background jobs

Slow, retryable, or bursty work leaves the request path. Enqueue a
payload of IDs (not whole objects, which go stale), process
idempotently (jobs *will* run twice), bounded retries with backoff,
and a dead-letter path someone monitors. The request returns after
enqueue — `202` where the client polls, or a status resource/webhook
for completion.

A minimal in-process queue shows the shape — and its limits: it loses
jobs on restart and does not scale past one process, so production
use needs a real queue (Redis-backed, SQS, pg-boss, …) with depth,
failure, and age visibility. A queue without visibility is a place
work goes to be forgotten.

```typescript
class JobQueue<T> {
  private queue: T[] = []
  private processing = false

  async add(job: T): Promise<void> {
    this.queue.push(job)
    if (!this.processing) this.process()
  }

  private async process(): Promise<void> {
    this.processing = true
    while (this.queue.length > 0) {
      const job = this.queue.shift()!
      try { await this.execute(job) }
      catch (error) { console.error('Job failed:', error) }
    }
    this.processing = false
  }

  private async execute(job: T): Promise<void> { /* job logic */ }
}

// POST handler: enqueue indexing instead of blocking the response
const indexQueue = new JobQueue<{ marketId: string }>()
export async function POST(request: Request) {
  const { marketId } = await request.json()
  await indexQueue.add({ marketId })
  return NextResponse.json({ success: true, message: 'Job queued' })
}
```

## Structured logging and monitoring

JSON logs with request ID, principal, route, status, latency — and
no secrets, tokens, or personal data. Log at boundaries (request
in/out, external calls, job outcomes), not inside loops.

```typescript
interface LogContext {
  userId?: string; requestId?: string; method?: string; path?: string
  [key: string]: unknown
}

class Logger {
  log(level: 'info' | 'warn' | 'error', message: string, context?: LogContext) {
    console.log(JSON.stringify(
      { timestamp: new Date().toISOString(), level, message, ...context }))
  }
  info(message: string, context?: LogContext) { this.log('info', message, context) }
  warn(message: string, context?: LogContext) { this.log('warn', message, context) }
  error(message: string, error: Error, context?: LogContext) {
    this.log('error', message, { ...context, error: error.message, stack: error.stack })
  }
}

const logger = new Logger()

export async function GET(request: Request) {
  const requestId = crypto.randomUUID()
  logger.info('Fetching markets', { requestId, method: 'GET', path: '/api/markets' })
  try {
    const markets = await fetchMarkets()
    return NextResponse.json({ success: true, data: markets })
  } catch (error) {
    logger.error('Failed to fetch markets', error as Error, { requestId })
    return NextResponse.json({ error: 'Internal error' }, { status: 500 })
  }
}
```

Metrics for rate/errors/duration per route; alerts on error-rate and
latency shifts, not individual errors. If you cannot answer "what
happened to request X?" from logs, observability is not done.

## Decision summary

| Problem | First move | Escalate when |
|---|---|---|
| Slow list endpoint | Explicit columns, pagination cap, index check | N+1 batching, then caching |
| Repeated expensive read | Cache-aside with TTL + invalidation | Stampede protection, HTTP cache headers |
| Flaky dependency | Timeout + bounded retry with jitter | Circuit breaker, queue the work |
| Multi-write inconsistency | One transaction / RPC | Outbox pattern for cross-service |
| Authz bugs | Per-resource checks in service | Named permissions, policy tests |
| Request path too slow | Enqueue job, return 202 | Dedicated workers, priority queues |

Choose patterns that fit your complexity level; every layer above
must hide something real or it is ceremony.
