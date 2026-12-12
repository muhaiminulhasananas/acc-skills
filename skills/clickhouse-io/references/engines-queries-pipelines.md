# ClickHouse engines, queries, and pipelines in detail

Activate for: MergeTree schema design, analytical queries (aggregations,
windows, joins), optimisation (partition pruning, projections, materialised
views), high-volume ingestion (batch/Kafka), PostgreSQL/MySQL→ClickHouse
analytics migration, real-time dashboards, time-series analytics.
ClickHouse is column-oriented OLAP: compression, parallel and distributed
execution, real-time analytics — design tables for the queries, not the
entities.

## Engine choice

**MergeTree** (default): append-mostly facts.

```sql
CREATE TABLE market_daily (
    day Date, market_id String, market_name String,
    volume UInt64, trades UInt32, unique_traders UInt32,
    avg_trade_size Float64, created_at DateTime
) ENGINE = MergeTree()
PARTITION BY toYYYYMM(day)
ORDER BY (day, market_id)
SETTINGS index_granularity = 8192;
```

**ReplacingMergeTree** (dedupe): duplicates from multiple sources/retries.
Order by the dedupe key; `PRIMARY KEY` may be a prefix of `ORDER BY`.
Dedup happens at merge time, so reads before merge can still see duplicates —
use `FINAL` sparingly (expensive) or aggregate with `argMax` when correctness
can't wait.

```sql
CREATE TABLE user_events (
    event_id String, user_id String, event_type String,
    ts DateTime, properties String
) ENGINE = ReplacingMergeTree()
PARTITION BY toYYYYMM(ts)
ORDER BY (user_id, event_id, ts)
PRIMARY KEY (user_id, event_id);
```

**AggregatingMergeTree** (pre-aggregation): store `AggregateFunction` states,
read with `-Merge` combinators.

```sql
CREATE TABLE market_hourly (
    hour DateTime, market_id String,
    total_volume AggregateFunction(sum, UInt64),
    total_trades AggregateFunction(count, UInt32),
    unique_users AggregateFunction(uniq, String)
) ENGINE = AggregatingMergeTree()
PARTITION BY toYYYYMM(hour) ORDER BY (hour, market_id);

SELECT hour, market_id,
       sumMerge(total_volume) AS volume,
       countMerge(total_trades) AS trades,
       uniqMerge(unique_users) AS users
FROM market_hourly
WHERE hour >= toStartOfHour(now() - INTERVAL 24 HOUR)
GROUP BY hour, market_id ORDER BY hour DESC;
```

| Need | Engine |
|---|---|
| raw events/facts | MergeTree |
| retries/upserts, latest-wins | ReplacingMergeTree (+ version column) |
| dashboard rollups | AggregatingMergeTree + materialised view |
| sums that collapse by key | SummingMergeTree (know its semantics) |

## Keys, partitions, types

Partition by time, usually month (`toYYYYMM`) or day for very large tables;
too many partitions hurt. Use `Date` for the partition key. Ordering key:
most-filtered columns first; cardinality and compression both matter — a
low-cardinality prefix compresses and skips well. Types: smallest that fits
(`UInt32` vs `UInt64`), `LowCardinality(String)` for repeated strings,
`Enum` for closed sets, `Decimal` for money (never Float), `Date`/`DateTime`
over string timestamps, `Nullable` only when null is semantically real (it
costs). Don't store JSON blobs you'll filter on — extract hot fields.

## Query patterns

Filter on ordering/partition columns first; name columns, never `SELECT *`
in production queries. `LIKE '%x%'` on a non-key column scans — that's the
bad shape, however the predicates are ordered in the text.

```sql
SELECT toStartOfDay(created_at) AS day, market_id,
       sum(volume) AS total_volume, count() AS trades,
       uniq(trader_id) AS unique_traders, avg(trade_size) AS avg_size
FROM trades
WHERE created_at >= today() - INTERVAL 7 DAY
GROUP BY day, market_id ORDER BY day DESC, total_volume DESC;

SELECT quantile(0.50)(trade_size) AS median,
       quantile(0.95)(trade_size) AS p95,
       quantile(0.99)(trade_size) AS p99
FROM trades WHERE created_at >= now() - INTERVAL 1 HOUR;
```

`uniq` is approximate, `uniqExact` exact — know which you're claiming.
`countIf`/`sumIf` for conditional aggregates; `argMax(value, ts)` for
latest-per-key. Window functions for running totals:

```sql
SELECT day, market_id, volume,
       sum(volume) OVER (PARTITION BY market_id ORDER BY day
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS cumulative
FROM market_daily WHERE day >= today() - INTERVAL 30 DAY
ORDER BY market_id, day;
```

Joins: prefer dictionaries for dimension lookups, `IN` subqueries, or
denormalising at ingest; if joining, mind which side is smaller and read
`EXPLAIN`. Funnels: aggregate per user first, then `countIf` the steps —
counting events instead of users is the classic funnel bug. Retention:
first-seen date per user joined back to activity, `countIf(days = 0/1/7/30)`.
Cohorts: `toStartOfMonth(signup)` vs activity month, `dateDiff('month', …)`.
Daily actives: `uniq(user_id)` grouped by `toDate(ts)` over a bounded window.

## Ingestion

Batch: thousands to hundreds of thousands of rows per insert, or async
inserts / a buffer (Kafka engine, queue) so parts stay large. Row-at-a-time
inserts cause part explosion and merge debt ("too many parts").

```ts
import { createClient } from '@clickhouse/client';
const ch = createClient({
  url: process.env.CLICKHOUSE_URL ?? 'http://localhost:8123',
  username: process.env.CLICKHOUSE_USER,
  password: process.env.CLICKHOUSE_PASSWORD,
});
await ch.insert({ table: 'trades', format: 'JSONEachRow',
  values: trades.map(t => ({ id: t.id, market_id: t.market_id,
    user_id: t.user_id, amount: t.amount,
    timestamp: t.timestamp.toISOString() })) });
// streaming variant: values: Readable.from(asyncIterable, { objectMode: true })
```

Idempotency where retries exist: deterministic event IDs +
ReplacingMergeTree, or dedupe tokens. CDC: land changes as events with
version/tombstone handling; mutations (`ALTER … UPDATE/DELETE`) are
heavyweight rewrites, not row operations. ETL shape: extract (e.g. Postgres)
→ transform (date strings, numeric parsing, slug→id) → bulk load, on a
schedule (hourly is typical); log row counts in/out so silent drops surface.
A `LISTEN`/`NOTIFY`-style CDC feed must still batch before inserting —
forwarding each notification as its own insert recreates the part problem.

## Materialised views

```sql
CREATE MATERIALIZED VIEW market_hourly_mv TO market_hourly AS
SELECT toStartOfHour(ts) AS hour, market_id,
       sumState(amount) AS total_volume, countState() AS total_trades,
       uniqState(user_id) AS unique_users
FROM trades GROUP BY hour, market_id;
```

MVs process *inserted blocks*: backfills and updates need an explicit plan,
they don't retroactively fix history. Verify by inserting a known block and
checking the rollup delta.

## Diagnosis via system tables

```sql
-- slow queries, last hour
SELECT query_id, user, query, query_duration_ms, read_rows, read_bytes,
       memory_usage
FROM system.query_log
WHERE type = 'QueryFinish' AND query_duration_ms > 1000
  AND event_time >= now() - INTERVAL 1 HOUR
ORDER BY query_duration_ms DESC LIMIT 10;

-- table sizes / part health
SELECT database, table, formatReadableSize(sum(bytes)) AS size,
       sum(rows) AS rows, max(modification_time) AS latest
FROM system.parts WHERE active
GROUP BY database, table ORDER BY sum(bytes) DESC;
```

Monitor query performance, disk usage, merge operations, slow-query log.
Avoid list: `SELECT *`, routine `FINAL`, join-heavy schemas, small frequent
inserts. Verification: `EXPLAIN` shows partition pruning; read_rows drops
after key/type changes; rollup totals reconcile against raw-table aggregates
for a sampled window.
