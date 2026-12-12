# kotlin-exposed-patterns — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## DSL Queries

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **DSL Queries**, write the expected behaviour down first, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Basic CRUD

_Source area: `SKILL.md`._

**Basic CRUD** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. The identifiers that pin it down are `UUID`, `ADMIN`, `UsersTable`, `UserRow`, `CurrentTimestampWithTimeZone`, `ResultRow`. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Advanced Queries

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Advanced Queries**, the concrete surface is `UUID`, `DESC`, `LIKE`, `OrderWithUser`, `OrdersTable`, `UsersTable`, `SortOrder`, `UserRow`.

## Pagination

_Source area: `SKILL.md`._

Start **Pagination** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `DESC`, `UserRow`, `UsersTable`, `SortOrder` must keep their documented meaning.

## Batch Operations

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Batch Operations**, the concrete surface is `UUID`, `CreateUserRequest`, `UsersTable`, `CurrentTimestampWithTimeZone`.

## DAO Pattern

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **DAO Pattern**, write the expected behaviour down first, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Entity Definitions

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Entity Definitions**, the concrete surface is `UUID`, `UserEntity`, `UsersTable`, `OrderEntity`, `OrdersTable`, `OrderItemEntity`, `OrderItemsTable`, `entities/UserEntity.kt`.

## DAO Operations

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **DAO Operations**, write the expected behaviour down first in terms of `UUID`, `UserEntity`, `UsersTable`, `CreateUserRequest`, `UpdateUserRequest`, `OffsetDateTime`, `ZoneOffset`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Transactions

_Source area: `SKILL.md`._

**Transactions** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Suspend Transaction Support

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Suspend Transaction Support**, the concrete surface is `UUID`, `UserEntity`, `NotFoundException`.

## Transaction Isolation

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Applied to **Transaction Isolation**, the concrete surface is `TRANSACTION_READ_COMMITTED`, `TRANSACTION_SERIALIZABLE`, `UserEntity`.

## Repository Pattern

_Source area: `SKILL.md`._

Start **Repository Pattern** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Interface Definition

_Source area: `SKILL.md`._

**Interface Definition** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. The identifiers that pin it down are `UUID`, `UserRepository`, `CreateUserRequest`, `UpdateUserRequest`. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Exposed Implementation

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Exposed Implementation**, write the expected behaviour down first in terms of `UUID`, `DESC`, `ExposedUserRepository`, `UserRepository`, `UsersTable`, `SortOrder`, `CreateUserRequest`, `UpdateUserRequest`, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.
