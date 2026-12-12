# kotlin-exposed-patterns — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Kotlin Exposed Patterns

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Kotlin Exposed Patterns**, the concrete surface is `JetBrains`.

## When to Use

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **When to Use**, that means naming the exact inputs, outputs and failure modes before touching anything.

## How It Works

_Source area: `SKILL.md`._

Start **How It Works** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `HikariConfig`, `newSuspendedTransaction` must keep their documented meaning.

## Examples

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Examples**, that means naming the exact inputs, outputs and failure modes before touching anything.

## DSL Query

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **DSL Query**, write the expected behaviour down first in terms of `UUID`, `UserRow`, `UsersTable`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## DAO Entity Usage

_Source area: `SKILL.md`._

Start **DAO Entity Usage** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `CreateUserRequest`, `UserEntity` must keep their documented meaning.

## HikariCP Configuration

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **HikariCP Configuration**, the concrete surface is `TRANSACTION_READ_COMMITTED`, `HikariConfig`.

## Database Setup

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Database Setup**, that means naming the exact inputs, outputs and failure modes before touching anything.

## HikariCP Connection Pooling

_Source area: `SKILL.md`._

Start **HikariCP Connection Pooling** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `TRANSACTION_READ_COMMITTED`, `DatabaseFactory`, `DatabaseConfig`, `HikariConfig`, `HikariDataSource` must keep their documented meaning.

## Flyway Migrations

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Flyway Migrations**, write the expected behaviour down first in terms of `FlywayMigration`, `DatabaseConfig`, `DatabaseFactory`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Migration Files

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Migration Files**, the concrete surface is `CREATE`, `TABLE`, `UUID`, `PRIMARY`, `DEFAULT`, `VARCHAR`, `NULL`, `UNIQUE`.

## Table Definitions

_Source area: `SKILL.md`._

Start **Table Definitions** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## DSL Style Tables

_Source area: `SKILL.md`._

**DSL Style Tables** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `CASCADE`, `UsersTable`, `UserMetadata`, `CurrentTimestampWithTimeZone`, `OrdersTable`, `OrderStatus`, `OrderItemsTable`, `ReferenceOption`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Composite Tables

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Composite Tables**, write the expected behaviour down first in terms of `CASCADE`, `UserRolesTable`, `UsersTable`, `ReferenceOption`, `RolesTable`, `PrimaryKey`, `user_roles`, `user_id`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.
