# Redis patterns — deep reference

Companion to SKILL.md: structures, caching strategies, sessions, rate
limiting, locks, messaging, key/TTL design, connections, eviction,
anti-patterns, and worked examples with verification.

## 1. How Redis behaves (design consequences)

In-memory data-structure store: strings, hashes, lists, sets, sorted sets,
streams, bitmaps, HyperLogLog, geospatial. Single commands are atomic on one
instance; multi-step workflows need Lua, MULTI/EXEC transactions, or a
single clever command to stay atomic under concurrency. Persistence is
optional: RDB snapshots (point-in-time, small, possible data loss window)
and/or AOF log (append-only, fsync policy trades durability vs speed).
Clients speak RESP over TCP — connection pools are essential; a fresh
handshake per request exhausts sockets and adds latency. The server is
effectively single-threaded for command execution: one slow command
(`KEYS *`, huge value, big Lua script) stalls everyone.

## 2. Structure cheat sheet

| Job | Structure | Example key |
|---|---|---|
| Simple cache value | String | `product:123` |
| Object, fields updated independently | Hash | `session:abc` |
| Leaderboard / ranked pagination | Sorted set | `scores:weekly` |
| Unique visitors / tags / membership | Set | `visitors:2026-01-01` |
| Activity feed (capped list) | List | `feed:user:456` |
| Durable event queue | Stream | `events:orders` |
| Counter / fixed-window limit | String `INCR` | `ratelimit:user:123` |
| Approximate unique count | HyperLogLog | `hll:pageviews` |
| Presence / daily-active bitmap | Bitmap (`SETBIT`) | `active:2026-01-01` |

Pick by access pattern, not by shape of the source object: need one field
of a big object often → hash; need rank/range → sorted set; need set algebra
(common followers) → sets with `SINTER`/`SUNION` (watch result size).

## 3. Caching strategies

**Cache-aside (default).** Read cache → miss → read source → populate with
TTL. Application owns consistency; stale until TTL or explicit delete.

```python
def get_product(pid: int):
    key = f"product:{pid}"
    hit = r.get(key)
    if hit: return json.loads(hit)
    product = db.fetch_product(pid)
    if product is None:
        r.setex(key, 30, "null")          # negative cache, short TTL
        return None
    r.setex(key, 3600 + random.randint(0, 300), json.dumps(product))  # jitter
    return product
```

**Write-through.** Write DB first, then update cache in the same code path,
so readers see fresh data immediately. Risk: cache write fails after DB
succeeds → stale until TTL; deleting the key on write (instead of updating)
is safer because the next read repopulates from source, at the cost of one
miss. **Write-behind** (cache first, async flush) risks data loss — only
for loss-tolerant counters.

**Tag invalidation.** Group related keys in a set (`tag:category:9` → member
keys), each with matching TTL; invalidating a category deletes members then
the tag. Pipeline the populate (`SETEX` + `SADD` + `EXPIRE` in one
transactional pipeline) so a crash cannot leave an untagged cached key.
Versioned keys (`product:v3:123`) are the blunt alternative: bump version,
old keys expire naturally — good for schema changes, bad for memory if
versions churn.

Stampede protection: TTL jitter (above), request coalescing, probabilistic
early refresh, or a short lock on hot-key miss with double-checked re-read
after acquiring. In-process locks only help within one process; multi-process
needs the distributed lock of §6 or a library. Negative caching stops a
missing-key hammer against the database.

Decide staleness per data type and write it down: product description
minutes, price seconds, balance/session — not cached or read-your-writes
only.

## 4. Sessions

Hash per session (`user_id`, `created_at`, device), random opaque id
(UUID4+), TTL refreshed on activity if sliding expiry is wanted (refresh
only when remaining TTL is low, to avoid a write per request). Delete on
logout/password change; keep a per-user session index set if "log out
everywhere" is required. Cookie holds only the id, `HttpOnly; Secure;
SameSite`. Session store must not be evictable cache — see §9.

## 5. Rate limiting

Fixed window: key includes the window bucket
(`ratelimit:{user}:{epoch//window}`), `INCR` + `EXPIRE` atomically
(pipeline/Lua) — but a burst straddling the boundary can pass 2× limit.
Fine for coarse protection.

Sliding-window log: sorted set of timestamps; Lua script atomically removes
entries older than `now-window`, counts, and adds a unique member
(timestamp + sequence, since same-millisecond requests would collide) with
expiry, returning allow/deny. Accurate, memory ∝ requests per window.
Sliding counter (weighted previous+current window) is the memory-cheap
approximation. Token bucket (Lua, refill by elapsed time) suits bursty APIs
with a sustained rate.

Return `RateLimit-Limit/Remaining/Reset` or `Retry-After` so clients back
off politely. Key by account/API-key first, IP second — shared NATs punish
IP-only limits, and IP-only is trivially rotated by abusers. Test behaviour
exactly at the window boundary.

## 6. Distributed locks — with humility

Single node: `SET lock:{resource} {random-token} NX PX {ttl_ms}`; release
only via Lua compare-token-then-delete, so an expired holder can never
delete the new owner's lock. TTL must exceed worst-case critical section;
renew (watchdog) for long work, always release in `finally`. Multi-node:
Redlock-style quorum (e.g. redlock-py) reduces but does not eliminate risk.

Know the limit: a process paused (GC, VM stall) past its TTL can wake and
act as if it still holds the lock. For correctness-critical exclusion, pass
a monotonically increasing fencing token to the resource and have the
resource reject stale tokens, or use a consensus system. A Redis lock is an
optimization against duplicate work, not a proof of safety. Prefer
idempotency keys + unique constraints where the resource supports them —
often the lock becomes unnecessary.

Verification: two contenders → one winner; holder expires → second acquires
→ first's release attempt fails and does not delete second's lock.

## 7. Pub/Sub vs Streams

Pub/Sub: fire-and-forget broadcast; disconnected subscribers lose messages.
Right for cache-invalidation hints, live presence, fan-out where loss is
acceptable. Subscriber runs in its own thread/process (blocking listen).

Streams: durable log. `XADD stream MAXLEN ~ 10000 * field value` (approximate
trimming keeps it bounded — untrimmed streams grow forever). Consumer
groups (`XGROUP CREATE … MKSTREAM`, tolerate BUSYGROUP) give at-least-once
delivery: `XREADGROUP … >` with `COUNT`/`BLOCK`, process, then `XACK`.
Unacked entries sit in the pending list; reclaim stalled consumers' entries
with `XAUTOCLAIM` after an idle threshold, and dead-letter entries that fail
repeatedly. Consumers must be idempotent — at-least-once means duplicates.
Prefer Streams whenever delivery, replay, or consumer groups matter.

Lists as queues (`LPUSH`/`BRPOP`) are simpler but lack acks/replay; use only
when loss on consumer crash is acceptable, or use the reliable-queue pattern
(`LMOVE` to a processing list + ack removal).

## 8. Key design and TTLs

Namespaced, versioned, predictable: `app:v2:order:123:summary`,
`myapp:session:{id}`, time-bound `stats:pageviews:2026-01-01`. No unbounded
key creation from raw user input without TTL (memory DoS). Keep values small
(< ~100 KB; store a reference to object storage for blobs).

| Data | Suggested TTL |
|---|---|
| Session | 24 h (86400), sliding if needed |
| API response cache | 5–15 min |
| Rate-limit window | = window size |
| Short-lived token / OTP | 5–10 min |
| Leaderboard | 1–24 h |
| Static/reference data | 1 h – 1 week |
| Negative cache | 10–60 s |

Every key gets a TTL unless deliberately permanent and documented.

## 9. Connections, HA, eviction

Pool per process, sized to concurrency (e.g. `max_connections=20`),
`decode_responses=True` if you want str, `socket_connect_timeout` and
`socket_timeout` ~2 s so a sick Redis fails fast into the degraded path
(cache miss → source) instead of cascading. Cluster mode: keys hash to
slots — multi-key operations/Lua need hash tags (`{user:123}:profile`) to
co-locate. Sentinel: `master_for`/`slave_for` with short socket timeout;
expect brief unavailability and possible loss of unreplicated writes on
failover. Managed Redis: same rules, plus TLS + AUTH/ACL users per app.

Eviction (`maxmemory-policy`): `noeviction` (writes error when full —
queues/critical data), `allkeys-lru` (general cache), `allkeys-lfu` (skewed
access), `volatile-lru`/`volatile-ttl` (only TTL'd keys evictable — mixed
store). The policy must match the job: a work queue under `allkeys-lru`
silently loses jobs; a pure cache under `noeviction` turns memory pressure
into request errors. Separate instances/DBs for cache vs queue vs sessions
when their policies or blast radii differ.

## 10. Anti-patterns

| Anti-pattern | Fix |
|---|---|
| Keys without TTL | always set TTL (§8) |
| `KEYS *` in production (O(N), blocks) | `SCAN` cursor, bounded `COUNT` |
| Large blobs >100 KB | reference + object store |
| One Redis for everything | separate DBs/instances by role |
| Unbounded pool / connection per request | sized pool, timeouts |
| No stampede protection | jitter, coalescing, lock (§3) |
| `FLUSHALL` casually | scoped deletes by pattern via `SCAN` |
| Pub/Sub as reliable queue | Streams (§7) |
| Lock release without token check | Lua compare-and-delete (§6) |
| Caching without invalidation story | delete-on-write in same path |

## 11. Worked choices

- API endpoint cache: cache-aside, key on normalized params, 5-min TTL +
  jitter, negative-cache 404s briefly.
- Per-user throttle: fixed window for coarse limits; sliding-window Lua for
  accurate fairness; headers returned.
- Job coordination across workers: lock with TTL > job duration, release in
  `finally`, job itself idempotent.
- Notifications fan-out: Pub/Sub if loss OK; Streams if late consumers need
  replay.
- Leaderboard: sorted set, `ZINCRBY`, `ZREVRANGE … WITHSCORES` for top-N,
  `ZREVRANK` for a user's position; expire weekly keys.

## 12. Verification gate

- Kill Redis in staging: app degrades (slower, still correct), never corrupts.
- Memory math written down: expected keys × avg size vs `maxmemory` + policy.
- Lock and rate-limiter boundary tests pass (§5–6).
- `INFO stats` evicted_keys / keyspace_hits reviewed after load test;
  hit ratio and evictions match expectations.
- No `KEYS`, no unbounded values, every key family has a TTL in code review.
