---
name: mybatis-patterns
description: Build and review MyBatis/MyBatis-Spring persistence — mapper design, XML vs annotations, result maps, dynamic SQL safety, transactions, pagination, batch writes, and N+1/performance review. Use for Java services using MyBatis where explicit SQL control matters.
---

# MyBatis Patterns

MyBatis earns its place when you want explicit SQL with explicit mapping. Keep mappers thin and boring, business transactions in the service layer, and every dynamic fragment justified.

## Mapper design

- Register mappers once (`@Mapper` per interface or a single `@MapperScan`), unambiguously. XML `namespace` must equal the interface's fully-qualified name; statement `id`s are stable, descriptive API — renaming one is a breaking change.
- One mapper per aggregate/table area, methods named by intent (`findActiveByTenant`, not `select2`). Return DTOs/projections for read paths instead of exposing wide entities.
- Schema changes belong in migrations. Mapper startup must never silently create/alter tables.
- XML for anything non-trivial (dynamic SQL, result maps, joins); annotations only for short, static statements. Mixing both for the same mapper invites confusion — pick per mapper and be consistent.

## Parameter binding and SQL safety

- Values always via `#{}` (bound parameters). `${}` is string substitution — an injection hole with user input. Permit `${}` only for identifiers (column/order direction) chosen from a server-side allowlist enum, never raw request data, and comment why at the site.
- Tenant/actor scope comes from authenticated context, added server-side to every relevant statement — never trusted from client-supplied parameters.
- `LIKE` patterns: escape `%`/`_` in user input and bind the whole pattern as one parameter.

## Result mapping

- `resultType` for flat one-to-one mapping with matching column labels (alias columns explicitly; don't rely on global automapping luck).
- `resultMap` for aliases, type handlers, nested objects/collections. Mark identity with `<id>` so MyBatis can deduplicate joined rows correctly.
- Explicit column lists, always — `SELECT *` breaks silently when schemas evolve and drags unused data.
- Nested `select` mappings are a classic N+1 generator. Prefer a join with a collection result map, or a batched second query keyed by IDs. Bound nested collections; multi-joins multiply rows and memory.

## Dynamic SQL

Use `<where>`, `<set>`, `<trim>`, `<choose>`, `<foreach>` instead of string concatenation. Define empty cases in the service: an empty ID list must not produce `IN ()` (syntax error) or, worse, an unfiltered query — return empty or skip explicitly. If a statement has many branches, split it; a query nobody can predict is a query nobody can index. Reuse `<sql>` fragments only for stable, shared column lists/joins.

## Transactions and sessions

- Transaction boundaries belong to the service use case (`@Transactional` there), spanning however many mappers the use case needs. Mappers don't commit.
- Know your executor/session behaviour under MyBatis-Spring: `SqlSessionTemplate` is thread-safe and participates in Spring transactions; manually opened sessions are your responsibility to close and commit/rollback.
- Keep transactions short; no remote calls inside them. Verify rollback actually happens on the failure path with a test, not by assumption.

## Pagination and large reads

- Stable ordering with a unique tie-breaker (`ORDER BY created_at, id`) or pages will duplicate/skip rows.
- Keyset (cursor) pagination for deep/high-volume paging; offset only where its bounded cost is measured and acceptable. Cap page size server-side.
- Exports/large scans: cursor or bounded chunks, not loading the table into a list. Count totals separately and consciously — `COUNT(*)` over a filtered join can cost more than the page.

## Batch writes

Use `ExecutorType.BATCH` or multi-row inserts for bulk writes, in bounded chunks with flush/inspect at predictable boundaries. Check driver parameter limits, generated-key behaviour per statement type, and statement size. Retries must be idempotent-aware: re-running a partially applied batch must not double-insert (unique constraints/upserts are your friend). Validation and business rules stay outside the mapper.

## Performance review

- Read the actual SQL MyBatis generates (log statements in dev) — dynamic branches surprise people.
- `EXPLAIN` the real statement with real parameters against a non-production, read-only target with representative data volume. Check index use for predicates, joins, and sort.
- Hunt N+1: count statements per request in tests/logs; assert a budget for hot paths.
- Watch connection usage: long sessions/transactions and unclosed cursors exhaust pools under load.

## Testing

Integration tests against the production database family (Testcontainers or equivalent) for mapper XML loading, binding, null handling, dynamic branches (including empty-list), result mapping, and rollback. Unit-mock mappers only for service logic. Every fixed N+1/pagination bug gets a regression test asserting statement count or page stability.

## Verification gate

- [ ] Namespaces/statement IDs match interfaces; registration unambiguous.
- [ ] All values `#{}`; every `${}` allowlist-backed and commented.
- [ ] Empty filters/ID lists have defined, tested behaviour.
- [ ] Tenant/actor scoping server-side on every relevant statement.
- [ ] Pagination stable-ordered, capped, plan-checked; batch writes chunked and retry-safe.
- [ ] Tests cover branches, mapping, and rollback on the real DB family; logs contain no secrets/personal data.

## Pitfalls

- `${}` for "just the sort column" fed by request parameters.
- Nested-select result maps quietly issuing hundreds of queries.
- Automapping surprises after a column rename — explicit aliases/maps fail loudly instead.
- Batch executor without flush boundaries, hiding which row failed.
- Treating mapper XML/SQL as trusted when generating it from untrusted input — it isn't.
