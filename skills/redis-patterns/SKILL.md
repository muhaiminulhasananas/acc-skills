---
name: redis-patterns
description: Use Redis correctly in production — choosing data structures, cache-aside and write strategies, invalidation, sessions, rate limiting, distributed locks, pub/sub vs streams, key design, TTLs, and connection management. Use when adding caching, locks, rate limits, queues, or pub/sub with Redis, or reviewing key design.
---

# Redis Patterns

## Start with the job, then the structure
| Job | Structure | Why |
|---|---|---|
| Cache a value | String (+TTL) | simplest, atomic set-with-expiry |
| Object fields updated independently | Hash | avoid rewriting whole blobs |
| Counters, rate limits | String `INCR` / sorted set for sliding window | atomic increments |
| Leaderboard, time-ordered set | Sorted set | score-ordered range queries |
| Queue with acknowledgements | Stream + consumer group | at-least-once, pending tracking |
| Fire-and-forget fan-out | Pub/Sub | no persistence — accept loss |
| Unique members, tags | Set | membership, unions, intersections |
| Presence / dedupe at scale | HyperLogLog / bitmap | tiny memory, approximate |

## Caching discipline
- Cache-aside is the default: read cache → miss → read source → populate with TTL. Add jitter to TTLs so keys do not expire in a thundering herd; consider request coalescing or a short lock on hot-key misses.
- Every cached key needs an invalidation story: TTL expiry, explicit delete on write, or versioned keys. "We will remember to delete it" is not a story — put deletion in the same code path as the write.
- Cache stampede and negative caching: cache "not found" briefly, or a missing key becomes a database hammer.
- Decide staleness tolerance per data type and write it down; sessions and balances are not product descriptions.

## Rate limiting
Fixed window (`INCR` + `EXPIRE` on first hit, done atomically via Lua or `SET NX EX` then increment) is fine for coarse limits; sliding-window log (sorted set of timestamps) or sliding counter for fairness at boundaries. Return limit, remaining, and retry-after to clients. Key by the right identity (account > IP; shared NATs punish IP-only limits).

## Distributed locks — with humility
Single-node `SET key token NX PX ttl`, release only if the token still matches (Lua compare-and-delete), token random per acquisition. Set TTL above worst-case critical-section time and renew for long work. Know the limits: a paused process can outlive its lock — for correctness-critical mutual exclusion use fencing tokens checked by the resource, or a consensus system. A Redis lock is an optimization against duplicate work, not a proof of safety.

## Pub/Sub vs Streams
Pub/Sub loses messages for disconnected consumers — fine for cache invalidation hints and live presence. Streams persist, support consumer groups, pending-entry reclaim, and trimming (`MAXLEN ~`) — use them for work queues. Trim streams or they grow forever.

## Key design and operations
- Namespaced, versioned keys: `app:v2:order:123:summary`. No unbounded key creation from user input without TTL.
- Every key gets a TTL unless it is deliberately permanent and documented; memory is finite and eviction policy (`allkeys-lru` vs `noeviction`) must match the use — a queue under `allkeys-lru` silently loses jobs.
- Reuse connections via the client's pool; one connection per request exhausts the server. Set timeouts; handle Redis being down with a degraded path (cache miss → source) rather than cascading failure.
- Large values and `KEYS *` in production block the single thread — use `SCAN`, pipelines, and keep values small.

## Pitfalls
- Caching without TTL "temporarily."
- Lock release deleting someone else's lock (no token check).
- Treating pub/sub as a reliable queue.
- Serializing whole objects when one field changes; hash or split keys.

## Verification gate
- Load/chaos check: kill Redis in staging — app degrades, does not die or corrupt.
- Memory math: expected keys × size vs `maxmemory` and eviction policy, written down.
- Lock test: two contenders, one winner; expired-lock holder cannot delete the new owner's lock.
- Rate limiter test at the window boundary behaves as documented.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
