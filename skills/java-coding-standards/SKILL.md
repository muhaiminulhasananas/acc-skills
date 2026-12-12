---
name: java-coding-standards
description: Write and review Java for Spring Boot or Quarkus services — naming, immutability, Optional and stream discipline, dependency injection, exception handling, generics, configuration, logging, and tests, adapted to the framework actually in use. Use when coding or reviewing Java services.
---

# Java Coding Standards

First detect the stack from the build file (`spring-boot-starter-*` vs
`quarkus-*`) and follow that framework's idioms; mixing them (e.g. Spring
annotations in Quarkus) is the most common review finding.

## Core rules
- **Immutability by default**: `final` fields, records for value/data carriers,
  unmodifiable collections at boundaries. Mutable state needs a reason.
- **Naming**: types `PascalCase`, methods/fields `camelCase`, constants
  `UPPER_SNAKE`; packages lowercase. Names say what, not how (`pendingOrders`,
  not `orderList2`).
- **Null discipline**: never return null for collections/Optional; annotate
  nullability where the project does; validate arguments with
  `Objects.requireNonNull` at public boundaries.
- **Optional** is a return type for "maybe absent", not a field, parameter, or
  collection element. Prefer `orElseThrow` with a domain exception over
  `.get()`.
- **Streams** for clear transformations; a plain loop when there is branching,
  mutation, checked exceptions, or debugging pain. No side effects inside
  `map`/`filter`. Collect to unmodifiable where appropriate.
- **Exceptions**: domain exceptions with context; catch narrowly; never swallow
  (`catch (Exception e) {}`) or log-and-rethrow repeatedly up the stack.
  Centralize HTTP mapping (`@RestControllerAdvice` in Spring, exception
  mappers in Quarkus) so controllers stay thin.
- **Generics**: no raw types, no unchecked casts without a comment proving
  safety; prefer bounded wildcards (`? extends`) for producers.
- **DI**: constructor injection only (Spring) / CDI constructor injection
  (Quarkus); no field injection, no service-locator lookups, no `new` for
  collaborators you need to mock.
- **Configuration**: typed config objects (`@ConfigurationProperties` /
  `@ConfigMapping`), validated at startup; secrets from environment/secret
  store, never committed defaults.
- **Logging**: parameterized messages (`log.info("order {} placed", id)`),
  no string concatenation, no secrets/PII, levels used honestly (error =
  needs attention).

## Reactive (Quarkus/Mutiny, Spring WebFlux)
Do not block in reactive pipelines; keep blocking work on the right executor;
propagate context explicitly; test with the framework's reactive test tools.
If the service is plain blocking MVC/JAX-RS, do not add reactive types for
fashion.

## Example
```java
public record PriceQuote(String sku, Money amount) {}
public Optional<PriceQuote> quoteFor(String sku) {
    Objects.requireNonNull(sku, "sku");
    return repository.findBySku(sku).map(this::toQuote);
}
```

## Pitfalls
- God services; controllers containing business rules and SQL.
- `equals`/`hashCode` broken by mutable fields or inheritance.
- Catching `Throwable`, empty catch blocks, `printStackTrace`.
- Tests that mock everything and assert nothing about behavior.

## Verification gate
Build passes with warnings treated seriously (`-Xlint`, Error Prone/SpotBugs
if configured); formatter applied (project's, e.g. Spotless); unit tests for
new logic, slice/integration tests for endpoints and persistence; no new
field injection, raw types, or null returns introduced in the diff.
