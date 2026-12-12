# tinystruct Database Persistence

## Model

Lightweight ORM-like layer: POJOs extending `AbstractData`, mapped to tables via annotations or XML mapping files, queried through the framework data layer instead of hand-rolled JDBC everywhere. Not JPA/Hibernate — fewer features, smaller footprint, explicit behavior. Verify class/method names against your tinystruct version; the patterns below are the durable shape.

## Entity definition

```java
public class User extends AbstractData {
    private Long id;
    private String name;
    private String email;
    // getters/setters; mapping annotations or XML map fields -> columns
}
```

Mapping options: annotations on class/fields (table name, column names, primary key, auto-increment) or external XML mapping files (useful when generating from existing schemas or keeping POJOs clean). Pick one style per project. Generate POJOs/mappings from existing tables with framework code generation instead of hand-typing; hand mappings drift from schema silently.

## Configuration

```properties
database.url=jdbc:mysql://localhost:3306/app
database.user=app
# password via environment/secret file, not committed properties
# database.autocreate=true   # DEV ONLY: create missing tables from mappings
```

Connection pooling/driver specifics per version and JDBC driver on classpath. `database.autocreate` creates tables from mappings on first use — convenient in dev, dangerous in prod (schema changes must be deliberate migrations with review + backup). Production: migrations via SQL scripts/tooling, autocreate off.

## CRUD patterns

```java
User u = new User();
u.setName("Ana"); u.setEmail("ana@example.com");
u.append();              // insert (method names per version: append/update/delete/find...)

User found = new User();
found.setId(42L);
found.find();            // load by PK / criteria

found.setName("Ana Maria");
found.update();

found.delete();
```

Query patterns: find by criteria object (set fields as conditions), list with pagination (limit/offset — never unbounded list on growing tables), count for totals, metadata operations (table/column introspection) for admin tooling and code generation. Prefer parameterized criteria over string-built SQL; any raw SQL path must bind parameters, never concatenate user input (SQL injection applies here exactly as everywhere).

## Transactions

Multi-write operations (order + items + stock) need atomicity: use the framework's transaction support if present in your version, or explicit connection transaction management around the unit of work. Test rollback paths (force failure mid-operation, assert nothing persisted). Autocommit-per-statement defaults make partial writes the silent failure mode.

## Relationships

Foreign keys as ID fields + explicit loading (no lazy-loading magic assumed): load parent, load children by FK, assemble Builders for API responses. N+1 awareness: list endpoints batch-load related rows (IN query) instead of per-row finds. Cascade deletes: explicit code or DB constraints — decide, document, test.

## Metadata operations

Introspect tables/columns (names, types, keys) for: POJO generation, admin UIs, migration diffing, health checks. Metadata endpoints/actions are admin-only — schema disclosure + write access is a security boundary.

## Testing persistence

Test database (separate schema/container) with migrations applied; reset between tests (truncate/rollback); test CRUD + criteria + pagination + transaction rollback; never test against dev/prod data. Autocreate in tests is acceptable for speed if schema-from-mappings is what prod migrations produce — verify equivalence occasionally.

## Performance notes

Indexes on FK/lookup columns (migrations, not hope); pagination everywhere lists grow; select only needed columns for wide tables where layer supports; connection pool sized to DB limits; slow-query logging in staging. The lightweight layer won't save a missing index.

## Pitfalls

Autocreate in prod · string-concatenated SQL · unbounded list queries · N+1 loading · partial writes without transactions · hand-typed mappings drifting from schema · metadata/admin actions left public · passwords in committed properties.

## Schema design and migrations

Tables: surrogate PKs, created/updated timestamps, soft-delete column where audit matters, unique constraints for natural keys (email), FK constraints enforced in DB not just code. Migrations: numbered SQL scripts, forward-only in prod, tested on staging copy, backup before destructive migrations, expand-contract pattern for renames (add new, dual-write, backfill, drop old across releases). Autocreate never substitutes for migrations outside dev.

## Query patterns in depth

Criteria-object finds (set fields = conditions), pagination with total count, sorting allowlist, filtering allowlist, aggregates (count/sum/group) via metadata/raw parameterized SQL where layer limits hit. Batch insert for imports (chunked transactions). Upsert semantics per DB dialect — explicit check-then-insert inside transaction where portable upsert unavailable. Optimistic locking via version column for concurrent edits; conflict → 409 to client.

## Connection management

Pool sizing: DB max connections ÷ app instances, with headroom; connection timeout + validation; leak detection (unclosed connections from exception paths — try-with-resources discipline in data layer usage). Read replicas: route list/report queries, accept replication lag explicitly, never read-your-writes from replica without lag check.

## Data integrity and audit

Constraints in DB (NOT NULL, UNIQUE, FK, CHECK) as last line; validation in actions as first. Audit columns/tables for sensitive mutations (who, when, before/after). Soft-delete vs hard-delete policy per entity; GDPR/erasure workflows where applicable. Backups: scheduled, restore-tested, point-in-time where DB supports.

## Code generation workflow

Generate POJO + mapping from table → review generated code → commit → regenerate on schema change and diff. Generated code marked as such; hand edits in generated files get overwritten — extend via subclass/helpers instead. XML mapping alternative when generation targets existing schemas.
