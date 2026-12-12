---
name: clickhouse-io
description: Design and optimise ClickHouse analytics — MergeTree family engine choice, partition and ordering keys, data types, batch ingestion, materialised views, query patterns, and performance diagnosis via system tables. Use for ClickHouse schemas, slow analytical queries, real-time dashboards, or migrating OLAP workloads from row stores.
---

# ClickHouse Analytics

ClickHouse rewards designing tables around the queries you'll actually run, and punishes row-store habits: tiny inserts, `SELECT *`, joins as a lifestyle, and ordering keys chosen by habit. Think columnar, append-mostly, batch-fed.

## Engine choice

- **MergeTree** — default for append-only events/facts.
- **ReplacingMergeTree** — duplicates collapse on merge by ordering key, optionally keeping the row with the highest version column. Deduplication is eventual (at merge time), so queries needing exact current state may need `FINAL` or `argMax` patterns — both cost; design so you rarely need them.
- **AggregatingMergeTree** — stores aggregate *states* (`AggregateFunction` columns) fed by materialised views; read with `-Merge` combinators.
- **SummingMergeTree** — simple numeric rollups by key.
- Distributed/Replicated variants layer on top for clusters; get the single-node design right first.

## Keys: partition for pruning, order for skipping

`PARTITION BY` (usually `toYYYYMM(date)` or daily for very high volume) prunes whole part sets and enables retention by partition drop. Too many partitions (hourly for years, high-cardinality keys) destroys merge performance. `ORDER BY` is the primary index: put columns you filter on most, in an order that serves common query shapes — typically low-cardinality dimensions before high-cardinality IDs, or time first for time-range scans. The ordering also drives compression: similar values adjacent compress well.

```sql
CREATE TABLE events (
    event_date Date,
    tenant_id  LowCardinality(String),
    event_type LowCardinality(String),
    user_id    String,
    amount     Decimal(18, 2),
    ts         DateTime64(3)
) ENGINE = MergeTree
PARTITION BY toYYYYMM(event_date)
ORDER BY (tenant_id, event_date, event_type, user_id);
```

Types: smallest integer that fits, `LowCardinality(String)` for repeated strings, `Enum` for closed sets, `Decimal` for money (not Float), `Date`/`DateTime` over string timestamps, `Nullable` only when null is semantically real (it costs). Avoid storing JSON blobs you'll filter on — extract hot fields into columns.

## Query patterns

- Filter on ordering/partition columns; select named columns only.
- Aggregations: `countIf`, `sumIf`, `uniq` (approx) vs `uniqExact` (know which you're claiming), `quantile`/`quantiles` for percentiles, `argMax(value, ts)` for latest-per-key.
- Funnels/cohorts: aggregate per user first, then count conditions with `countIf`; retention via first-seen date joined back — or window functions where clearer.
- Joins: prefer dictionaries for dimension lookups, `IN` subqueries, or denormalising at ingest. If you must join, put the smaller side appropriately and check `EXPLAIN`.
- Pre-aggregate hot dashboards with materialised views into AggregatingMergeTree; remember MVs process *inserted blocks*, so backfills and updates need a plan (they don't retroactively fix history).

## Ingestion

Batch inserts — thousands to hundreds of thousands of rows per insert, or use async inserts / a buffer (Kafka engine, queue) so parts stay large. Row-at-a-time inserts create part explosions and merge debt ("too many parts" errors). Make ingestion idempotent where retries exist: deterministic event IDs + ReplacingMergeTree, or dedupe tokens. CDC streams: land changes as events with version/tombstone handling rather than expecting OLTP-style updates; mutations (`ALTER ... UPDATE/DELETE`) are heavyweight rewrites, not row operations.

## Diagnosing slowness

```sql
-- slowest recent queries
SELECT query_duration_ms, read_rows, read_bytes, memory_usage, query
FROM system.query_log
WHERE type = 'QueryFinish' AND event_time >= now() - INTERVAL 1 HOUR
ORDER BY query_duration_ms DESC LIMIT 10;

-- part health / table size
SELECT table, count() AS parts, sum(rows) AS rows,
       formatReadableSize(sum(bytes_on_disk)) AS size
FROM system.parts WHERE active GROUP BY table ORDER BY parts DESC;
```

Use `EXPLAIN indexes = 1` to confirm partition pruning and granule skipping; check `system.merges` for merge backlog. Common culprits: filtering on non-key columns, `FINAL` everywhere, string functions over huge scans, too many small parts, wrong partition granularity.

## Verification gate

- [ ] Engine matches dedupe/aggregation semantics; eventual-consistency points named
- [ ] Partition count bounded over retention; ordering key justified by top queries
- [ ] Insert path batches; retry/idempotency behaviour defined
- [ ] Key queries checked with EXPLAIN; read_rows sane vs table size
- [ ] Retention/TTL and backup/restore considered, not assumed

## Pitfalls

Treating ClickHouse as a transactional store; updates/deletes as routine operations; `SELECT *` in production queries; Float for money; materialised views without a backfill story; migrating a Postgres schema 1:1 and expecting speed.

## Reference

Detailed patterns, worked examples, and edge cases: [references/engines-queries-pipelines.md](references/engines-queries-pipelines.md).
