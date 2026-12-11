# T-SQL Cheatsheet (SQL Server / Azure SQL)

Quick reference for the syntax that differs from other dialects. Read this
in the write phase before producing a query.

## Limiting rows

```sql
SELECT TOP 10 id, total_amount FROM orders ORDER BY total_amount DESC;

-- Paging (SQL Server 2012+): ORDER BY is required
SELECT id, total_amount FROM orders
ORDER BY created_at DESC
OFFSET 20 ROWS FETCH NEXT 10 ROWS ONLY;
```

There is no `LIMIT`. A query with `LIMIT` is invalid T-SQL.

## Dates

```sql
SELECT GETDATE(), SYSDATETIME(), DATEADD(day, -30, GETDATE());
SELECT DATEDIFF(day, created_at, GETDATE()) AS age_days FROM orders;
-- Half-open range: catches every row of the day, misses none
SELECT * FROM orders
WHERE created_at >= '2026-10-01' AND created_at < '2026-11-01';
```

Avoid `BETWEEN` on `datetime`/`datetime2` columns (the end value misses
rows with a time component) and avoid wrapping the column in a function
(`YEAR(created_at) = 2026` blocks an index seek — use a range instead).

## Nulls and conversions

```sql
SELECT COALESCE(nickname, 'unknown'), ISNULL(phone, 'n/a') FROM users;
SELECT TRY_CAST(code AS int), TRY_CONVERT(date, raw_date, 23) FROM imports;
-- TRY_CAST returns NULL on failure instead of raising an error.
```

## Aggregation and windows

```sql
SELECT status, COUNT(*) AS n, SUM(total_amount) AS revenue
FROM orders GROUP BY status;

SELECT id, total_amount,
       RANK() OVER (ORDER BY total_amount DESC) AS rnk,
       SUM(total_amount) OVER (PARTITION BY status) AS status_total
FROM orders;

SELECT STRING_AGG(product_name, ', ') FROM order_items;
```

## CTEs and APPLY

```sql
WITH recent AS (
  SELECT * FROM orders WHERE created_at >= DATEADD(month, -1, GETDATE())
)
SELECT * FROM recent WHERE total_amount > 1000;

-- CROSS APPLY runs the subquery per outer row (a lateral join)
SELECT o.id, t.total
FROM orders o
CROSS APPLY (SELECT SUM(amount) AS total FROM order_items i
             WHERE i.order_id = o.id) t;
```

## Plans and statistics

```sql
SET STATISTICS IO, TIME ON;   -- logical reads + elapsed/CPU per statement
SET STATISTICS IO, TIME OFF;
SET SHOWPLAN_XML ON;           -- estimated plan as XML (run query, then OFF)
SELECT @@VERSION;              -- edition + version (Azure SQL vs on-prem)
```

Plan operators to know: Index Seek (good), Index Scan / Clustered Index
Scan (reads the whole index — fine under 1,000 rows, a finding above
10,000), Key Lookup (add INCLUDE columns), Sort / Hash Match spilling to
tempdb (missing index or bad estimate), CONVERT_IMPLICIT warning (parameter
type does not match the column type).

## Missing-index DMVs

```sql
SELECT * FROM sys.dm_db_missing_index_details WHERE database_id = DB_ID();
SELECT * FROM sys.dm_exec_query_stats ORDER BY total_logical_reads DESC;
```

## Catalog views

```sql
SELECT * FROM sys.tables;      -- tables
SELECT * FROM sys.columns WHERE object_id = OBJECT_ID('dbo.orders');
SELECT * FROM sys.indexes WHERE object_id = OBJECT_ID('dbo.orders');
EXEC sp_help 'dbo.orders';     -- columns, indexes, constraints in one call
```

## Hints — use with care

- `WITH (NOLOCK)` reads uncommitted rows: duplicates and missing rows are
  possible. Never added by default; flagged in review whenever it appears.
- `OPTION (RECOMPILE)` helps parameter-sniffing cases; it recompiles on
  every run, so it is not a default.
- Index hints (`WITH (INDEX(...))`) override the optimizer; prefer fixing
  the index or the query first.

## Types to prefer

- Money: `decimal(19,4)`, never `float`.
- Dates: `datetime2`, never `varchar`.
- IDs: `int identity` or `uniqueidentifier` with `NEWSEQUENTIALID()`.
- Short text: `varchar(n)` / `nvarchar(n)`; `varchar(max)` only for long
  text. `text` / `ntext` / `image` are removed in current versions.
