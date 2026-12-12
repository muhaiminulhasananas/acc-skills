---
name: dotnet-patterns
description: Write idiomatic C#/.NET — immutability with records, dependency injection, async/await done correctly, options pattern, result types over exceptions for expected failures, EF Core repository/data patterns, middleware, and minimal APIs. Use when writing or reviewing C#/.NET code.
---

# .NET Patterns

Modern C# rewards explicitness: immutable data, injected dependencies, async all the way, and failures modelled in types where they're expected.

## Core principles

- **Immutability by default.** Records and `init`-only properties for DTOs/value objects; mutation is a deliberate, localised choice. `with` expressions over setter sprawl.
- **Depend on abstractions at boundaries.** Constructor injection, interfaces where substitution/testing matters — not an interface per class by ritual.
- **Explicit over clever.** Nullable reference types on, warnings as errors in CI, no `dynamic` outside genuine interop.

## Async done right

- Async all the way down: no `.Result`/`.Wait()` (deadlocks, thread-pool starvation), no `async void` outside event handlers.
- `ConfigureAwait(false)` in library code; in ASP.NET Core it's largely moot but harmless — be consistent.
- Parallelise independent awaits with `Task.WhenAll`; sequence only true dependencies. Pass `CancellationToken` through every layer and honour it.
- Don't wrap synchronous work in `Task.Run` to fake async; don't use async for CPU-bound work without a reason.

## Configuration & DI

Options pattern (`IOptions<T>` with validation on startup) over scattered `IConfiguration` reads; fail fast on invalid config. Lifetimes chosen deliberately: singleton for stateless/thread-safe, scoped per request (DbContext), transient sparingly. Captive dependencies (singleton holding scoped) are bugs the container can be made to catch in development.

## Errors: result types vs exceptions

Expected failures (validation, not-found, conflict) return a `Result<T>`/discriminated outcome the caller must handle; exceptions for genuinely exceptional states. Guard clauses at method entry (`ArgumentNullException.ThrowIfNull`) keep bodies flat. Never catch-and-swallow; catch specifically, add context, rethrow or convert deliberately.

## Data access (EF Core)

- DbContext is scoped, short-lived, not thread-safe — don't share across parallel tasks.
- `AsNoTracking()` for read-only queries; project to DTOs in the query instead of loading entities to map in memory.
- Watch N+1: eager-load with `Include` where the shape is known, or project; log/inspect generated SQL in development.
- Migrations reviewed like code; repository layer only if it adds a real abstraction — a generic repository over EF often just hides the ORM's power. Prefer query services / specifications for complex reads.

## Web layer

Minimal APIs or controllers — pick per project, consistently. Middleware order is design (exception handling → HTTPS → auth → endpoints); custom middleware stays fast and exception-safe. Model validation at the boundary, business rules in services, `ProblemDetails` for consistent error responses.

## Verification gate

Build warning-clean with nullable enabled · async code free of blocking calls (analyser rules on) · DI graph validates on startup in dev · EF queries inspected for N+1 on list endpoints · cancellation honoured in long operations.

## Pitfalls

`.Result` deadlocks · singleton capturing scoped services · entities leaked as API contracts · generic repository hiding EF · exceptions for control flow · config read ad hoc without validation.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
