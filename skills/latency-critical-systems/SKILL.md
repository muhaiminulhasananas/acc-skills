---
name: latency-critical-systems
description: Measure and optimize latency-sensitive systems — realtime dashboards, streaming feeds, queues, caches, execution-adjacent gateways — using p50/p95/p99, freshness age, and queue depth, with hot-path mapping and live readbacks. Use when tail latency, throughput, or data freshness is the problem.
---

# Latency-Critical Systems

"Fast" is not a metric. Separate the quantities, measure each segment, and
optimize the segment that actually dominates the tail.

## Metrics to split
p50/p95/p99 latency (tail, not average), throughput, freshness age (now minus
source timestamp), queue depth and wait time, cache hit rate *and* staleness
of hits, upstream/provider response time, client render time, error/retry
rate under load. Averages hide exactly the users who suffer.

## Map the hot path
Draw event → ingest → queue → compute → cache/edge → stream → client render,
with a measured time budget per hop. Instrument with timestamps at boundaries
(correlation id, source time, ingest time, publish time) so freshness can be
computed end to end, not guessed.

## Optimization order
1. Remove round trips (batch, co-locate, keep connections warm).
2. Cache stable reads with explicit TTL + freshness metadata; serve stale
   only when labeled and acceptable.
3. Batch small writes/calls; use async where the user need not wait.
4. Move compute near data or user (edge, region placement).
5. Split hot and cold paths so batch work cannot starve realtime work.
6. Backpressure: bounded queues, load shedding with clear signals, retries
   with jitter and caps — retry storms are self-inflicted DDoS.
7. Streaming (SSE/WebSocket) only where it beats polling on freshness or
   cost; measure both.
8. Canaries/alerts on stale data, provider degradation, queue age — silence
   is the worst failure mode.

## Verification
Load-test at realistic concurrency and payload sizes; compare p95/p99 and
freshness before/after on the same workload. On deployed systems use live
readbacks: HTTP timing + headers, provider timestamps, queue/job state,
cache status, and actual client-side freshness. For market-data or
execution-adjacent paths also verify data age, ordering guarantees, and
kill-switch behavior. This skill is engineering guidance, not authorization
for live trading or financial advice.

## Example finding
"p50 80 ms but p99 2.4 s: queue wait dominates — single consumer, batch job
shares the queue. Split queues + 4 consumers → p99 310 ms, freshness age
from 6 s to 0.8 s, same hardware."

## Pitfalls
- Optimizing the mean while p99 worsens.
- Caching to hide staleness; fast wrong answers.
- Dropping validation/auth checks for speed.
- Benchmarking on an idle dev box and claiming production numbers.
- Secrets or private payloads in benchmark logs/artifacts.

## Verification gate
Before/after tail metrics on identical workload; freshness measured from
source timestamps; queue bounds and retry caps in place; degradation alerts
fire in a drill; no correctness checks removed without explicit approval.
