---
name: kotlin-patterns
description: Idiomatic Kotlin — null safety, immutability, sealed hierarchies, scope functions, extensions, delegation, DSL builders, sequences, and error handling. Use when writing or reviewing Kotlin for correctness and idiomatic structure.
---

# Kotlin Patterns

Kotlin's value is making illegal states unrepresentable: reach for the type
system before runtime checks, immutability before locks, structured
concurrency before threads. Use when writing, reviewing, or refactoring
Kotlin, designing modules/libraries, or configuring Gradle Kotlin DSL.
Code patterns: [references/patterns.md](references/patterns.md);
coroutines/Flow/DSL/Gradle depth: [references/coroutines-dsl-gradle.md](references/coroutines-dsl-gradle.md).

## Core principles
1. **Null safety**: nullable vs non-nullable types are distinct; use safe
   call `?.`, Elvis `?:` for defaults/early return, `let` for scoped
   non-null work. `!!` is a code smell requiring a comment proving safety —
   it converts a compile-time guarantee into a runtime crash. Smart casts
   work on local `val`s; copy `var`/property values to a local first.
2. **Immutability by default**: `val` over `var`, read-only collections
   (`List`/`Map`/`Set`) in APIs, `copy()` on data classes for updates.
   Mutable state is encapsulated inside a class, exposed as read-only.
3. **Expression bodies** for single-expression functions; `when` as an
   expression with exhaustive branches; expression `if` over statement
   plus assignment. Concise, but readability wins — a dense one-liner
   nobody can debug is not idiomatic, it is just short.
4. **Data classes for value objects**: generated `equals/hashCode/copy/
   toString/componentN`. Not for entities with identity/lifecycle, not
   with mutable `var` properties participating in equality, and mind
   arrays inside data classes (reference equality surprises).
5. **Value classes** (`@JvmInline value class UserId(val value: Long)`)
   for type-safe wrappers with zero allocation overhead — ids, money,
   validated strings; validate in `init` with `require`.

## Sealed classes and interfaces
Model restricted hierarchies so `when` is exhaustive and the compiler
forces handling of new variants: result/error types, UI states
(loading/content/error), domain events. Sealed **interfaces** allow a type
to belong to multiple hierarchies. API response modelling:
`sealed interface ApiResult<out T>` with `Success`, `HttpError(code)`,
`NetworkError` — callers must handle every case, no forgotten else branch
swallowing a new error kind. Keep hierarchies in one module/package as
sealed requires; use objects for stateless variants, data classes for
variants carrying data.

## Scope functions — choose by intent
| Function | Receiver | Returns | Use |
|---|---|---|---|
| `let` | `it` | lambda result | null-check transform, scoping |
| `run` | `this` | lambda result | compute with receiver |
| `with` | `this` (arg) | lambda result | grouping calls on an object |
| `apply` | `this` | receiver | configure/build object |
| `also` | `it` | receiver | side effects (logging, validation) |
Anti-patterns: nesting scope functions three deep, `let` chains replacing
readable statements, `apply` hiding mutation of shared state. If a reader
must track which `this`/`it` is which, rewrite with named variables.

## Extension functions
Add behaviour without inheritance: `fun String.toSlug()`, `fun User.
displayName()`, `fun Instant.toLocalDate(zone)`. Extensions are statically
resolved (no polymorphism), must be imported, and should be discoverable —
put them near the type or in a clearly named file, not scattered. Member
functions win over extensions with the same signature; avoid shadowing.
Nullable-receiver extensions (`fun String?.orEmpty()`) are legitimate and
useful. Do not use extensions to smuggle in state or break encapsulation
of a class you own — add a member instead.

## Coroutines and Flow (summary)
Structured concurrency: `coroutineScope { val a = async { }; val b = async
{ }; a.await() + b.await() }` — children cancel together, failures
propagate, no leaked work. Inject dispatchers; `Dispatchers.IO` for
blocking IO, `Default` for CPU, `Main` for UI. Never `GlobalScope` in
production code. Cancellation is cooperative: check `ensureActive()` /
`isActive` in loops, clean up in `finally` (with `NonCancellable` only for
short essential cleanup). Flow for cold reactive streams: `map/filter/
distinctUntilChanged`, `StateFlow` for state, `SharedFlow` for events,
`collect` in a lifecycle-aware scope. Depth in reference.

## Delegation
Property delegation: `by lazy` (thread-safety mode chosen deliberately),
`by Delegates.observable/vetoable`, custom delegates for preferences/
binding. Interface delegation: `class RepoImpl(db: Db) : Repository by
DbRepository(db)` — compose behaviour without inheritance boilerplate;
override selectively. Delegation hides a call layer: keep it obvious in
naming, and remember delegated members do not see overrides in the
delegating class (the classic delegation-vs-inheritance trap).

## DSL builders
Type-safe builders with receiver lambdas and `@DslMarker` to prevent
implicit receiver leakage between nesting levels: HTML builders
(`html { head { }; body { } }`), configuration DSLs
(`server { port = 8080; routes { } }`). Builder classes collect state,
`build()` validates and returns an immutable result. A DSL earns its keep
when nesting/structure is the point; for flat config, a data class with
named arguments is clearer.

## Sequences for lazy evaluation
`asSequence()` makes collection pipelines lazy: elements flow through
`filter/map` one at a time, `first()` short-circuits. Worth it for large
collections, expensive per-element work, or early termination; overhead
for small lists. Terminal operations (`toList`, `first`, `count`) trigger
evaluation — a sequence stored and consumed twice re-runs the pipeline.

## Error handling
- `require(...)` for argument preconditions (`IllegalArgumentException`),
  `check(...)` for state (`IllegalStateException`), `error(...)` for
  unreachable branches. Fail fast at boundaries with messages naming the
  offending value.
- Domain `Result`-style sealed types (or Kotlin `Result<T>` within its
  limits — not as a general return type in public APIs per its design
  restrictions) when failure is an expected outcome callers must handle;
  exceptions for programming errors and truly exceptional conditions.
  Map errors at layer boundaries (`ApiError.toStatusCode()`,
  `error.toException()`) instead of leaking transport types into domain code.
- Never catch `CancellationException` without rethrowing.

## Collections idiomatically
`filter/map/fold/groupBy/associateBy/partition/chunked/windowed`,
`firstOrNull` over `first` + try/catch, `getOrNull/getOrElse` for safe
access, destructuring in lambdas, `sumOf` with selectors. Prefer
`List` transformations that state intent over manual index loops; reach
for sequences when laziness matters (above). `emptyList()` singletons over
allocating; `buildList/buildMap` for conditional construction.

## Gradle Kotlin DSL (summary)
`build.gradle.kts` with `plugins { kotlin("jvm") version ... }`,
`repositories { mavenCentral() }`, type-safe `dependencies { implementation
(...) ; testImplementation(...) }`, `tasks.test { useJUnitPlatform() }`,
JVM toolchain pinning, version catalogs (`libs.versions.toml`) for
multi-module builds. Detail in reference.

## Quick reference
`val` over `var`; `data class` values; `sealed` hierarchies; `value class`
wrappers; exhaustive `when`; `?.`/`?:`; scope functions by intent;
extensions for behaviour; `copy()` updates; `require/check`;
`async/await` structured concurrency; `Flow` streams; `sequence` laziness;
`by` delegation.

## Anti-patterns
`!!` sprinkled to silence the compiler; `var` + mutable collections as
public API; Java-style getters/setters and builder-for-everything;
`GlobalScope.launch`; blocking `runBlocking` in production paths;
catching `Exception` broadly and returning null; scope-function nesting;
data class with `var` identity fields; extension functions in random files.

## Verification gate
- [ ] No unexplained `!!`; nullability modelled in types
- [ ] Sealed `when`s exhaustive; new variants break compilation loudly
- [ ] Coroutines structured, dispatchers injected, cancellation handled
- [ ] Public API immutable/read-only; Gradle build reproducible
