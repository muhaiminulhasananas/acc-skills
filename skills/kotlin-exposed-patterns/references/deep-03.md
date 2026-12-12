# kotlin-exposed-patterns — detailed reference 3

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## JSON Columns

_Source area: `SKILL.md`._

**JSON Columns** is where this skill earns its keep: keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## JSONB with kotlinx.serialization

_Source area: `SKILL.md`._

Start **JSONB with kotlinx.serialization** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `JSONB`, `ColumnType`, `IllegalArgumentException`, `UserMetadata`, `UsersTable` must keep their documented meaning.

## Testing with Exposed

_Source area: `SKILL.md`._

Start **Testing with Exposed** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation.

## In-Memory Database for Tests

_Source area: `SKILL.md`._

Start **In-Memory Database for Tests** from the contract, not from habit. Prove behaviour with a failing-then-passing check rather than by inspection. Prefer the smallest test that would have caught the defect, keep fixtures deterministic (fixed clocks, seeded randomness, no network), and name the test after the behaviour, not the implementation. Concretely, `DB_CLOSE_DELAY`, `MODE`, `UserRepositoryTest`, `FunSpec`, `UserRepository`, `SchemaUtils`, `UsersTable`, `ExposedUserRepository` must keep their documented meaning.

## Gradle Dependencies

_Source area: `SKILL.md`._

Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. For **Gradle Dependencies**, write the expected behaviour down first, then implement to that note. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible.

## Quick Reference: Exposed Patterns

_Source area: `SKILL.md`._

Start **Quick Reference: Exposed Patterns** from the contract, not from habit. Keep the schema, the mapping and the queries in agreement, and make transaction boundaries explicit. Prefer parameterised queries and typed columns so whole classes of injection and type errors become impossible. Concretely, `object Table : UUIDTable("name")`, `newSuspendedTransaction { }`, `Table.selectAll().where { }`, `Table.insertAndGetId { }`, `Table.update({ condition }) { }`, `Table.deleteWhere { }`, `Table.batchInsert(items) { }`, `innerJoin` must keep their documented meaning.
