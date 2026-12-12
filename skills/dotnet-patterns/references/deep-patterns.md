# .NET patterns — deep reference

Companion to SKILL.md: immutability, explicitness, abstractions, async,
options/configuration, result pattern, EF Core repository, middleware,
minimal APIs, guard clauses, anti-patterns, verification.

## Core principles

**Prefer immutability.** Records and `init`-only properties for data models;
`readonly` fields; immutable collections where shared. Mutability is an
explicit, justified choice (EF entities, builders, performance buffers),
not the default. Value equality from records suits DTOs/commands/events.

**Explicit over implicit.** Names and types state intent; no magic strings
for keys/roles/routes (constants/`nameof`), no hidden side effects in
property getters, nullable reference types enabled project-wide
(`<Nullable>enable</Nullable>`) so nullability is in signatures, warnings
treated seriously (ideally as errors in CI).

**Depend on abstractions.** Interfaces at service boundaries, constructor
injection, registration in the DI container with correct lifetimes:
singleton (stateless/thread-safe), scoped (per-request, DbContext),
transient (lightweight). Captive dependencies (singleton holding scoped)
are bugs — validate scopes in development
(`ValidateScopes`/`ValidateOnBuild`).

## Async done right

```csharp
public async Task<Order?> GetAsync(Guid id, CancellationToken ct)
    => await _db.Orders.AsNoTracking()
        .FirstOrDefaultAsync(o => o.Id == id, ct);
```
- Async all the way: never `.Result`/`.Wait()` (deadlocks, thread-pool
  starvation); `async void` only for event handlers.
- `CancellationToken` accepted and forwarded in every async API; honour it
  in loops/long work.
- Parallel independent operations: start tasks, `await Task.WhenAll(...)`;
  bounded parallelism (`SemaphoreSlim`/`Parallel.ForEachAsync`) for fan-out
  against downstream services — unbounded fan-out is a self-DoS.
- `ConfigureAwait(false)` in library code; in ASP.NET Core it is usually
  unnecessary but harmless — be consistent per codebase.
- No async-over-sync wrappers (`Task.Run` around blocking calls in request
  path); use genuinely async I/O APIs. `ValueTask` only where profiling
  shows allocation pressure and consumption rules are understood (await once).
- Timeouts via linked cancellation tokens; retries with Polly-style policies
  only for idempotent operations, with jitter and caps.

## Options pattern & configuration

Strongly-typed options bound from configuration, validated at startup:
```csharp
public sealed class SmtpOptions {
    public const string Section = "Smtp";
    [Required] public string Host { get; init; } = "";
    [Range(1, 65535)] public int Port { get; init; } = 587;
}
builder.Services.AddOptions<SmtpOptions>()
    .BindConfiguration(SmtpOptions.Section)
    .ValidateDataAnnotations().ValidateOnStart();
```
Inject `IOptions<T>` (singleton snapshot), `IOptionsSnapshot<T>` (per-request
reload), or `IOptionsMonitor<T>` (change notifications) deliberately.
Secrets via user-secrets (dev), environment/Key Vault (prod) — never in
`appsettings.json` committed to git. Environment-specific files
(`appsettings.Production.json`) hold non-secret differences only. Fail fast
on invalid config at startup, not first use.

## Result pattern vs exceptions

Expected failures (validation, not-found, conflict, insufficient funds) as
explicit results; unexpected failures as exceptions:
```csharp
public readonly record struct Result<T>(T? Value, Error? Error) {
    public bool IsSuccess => Error is null;
    public static Result<T> Ok(T v) => new(v, null);
    public static Result<T> Fail(Error e) => new(default, e);
}
```
Map results to HTTP status at the boundary (ProblemDetails). Exceptions for
programmer errors and infrastructure failures; global exception handler
middleware converts to ProblemDetails without leaking internals. Never
`catch (Exception) { }` — handle, wrap with context, or let it propagate.
Catch specific exceptions; log with structured properties, not string
interpolation into the message template.

## EF Core data access

Repository/unit-of-work where it adds value (testability, query reuse);
direct `DbContext` in application services is also idiomatic — do not build
a generic repository that merely forwards DbSet methods and blocks EF
features. Practices: `AsNoTracking()` for read-only queries; projection to
DTOs (`Select`) instead of loading entities then mapping; `Include` only
needed navigations (watch cartesian explosion — split queries where apt);
pagination always on list endpoints (`Skip/Take` with stable `OrderBy`,
max page size); compiled queries/hot-path tuning only after profiling.
Migrations reviewed like code; expand/contract for zero-downtime schema
change; seed data idempotent. Concurrency: rowversion optimistic tokens
where lost updates matter. Transactions explicit for multi-aggregate
writes; retry transient failures with the execution strategy.
N+1 detection: log SQL in development, assert query counts in tests for
critical endpoints.

## Middleware and pipeline

Order matters and is explicit in `Program.cs`: exception handling →
HTTPS/HSTS → static files → routing → CORS → authentication →
authorization → endpoints. Custom middleware: single responsibility,
`InvokeAsync(HttpContext, RequestDelegate)`, no scoped-service capture in
constructor (resolve per-request via `InvokeAsync` parameters), short-circuit
deliberately (auth failures, rate limiting). Correlation-id middleware early
so all logs carry it. Response compression/caching only where measured.

## Minimal APIs (and controllers)

Minimal APIs for focused services: route groups, typed results
(`TypedResults.Ok/NotFound/Problem`) for OpenAPI accuracy, endpoint filters
for validation/auth cross-cutting, `AsParameters` for grouped inputs.
Controllers where conventions/filters/model binding depth earn their keep.
Either way: DTOs at the boundary (never bind EF entities directly —
overposting), validation before domain logic, correct status codes,
ProblemDetails errors, versioning strategy stated, OpenAPI generated and
reviewed. Guard clauses at method entry:
```csharp
ArgumentNullException.ThrowIfNull(request);
ArgumentException.ThrowIfNullOrWhiteSpace(request.Name);
if (quantity <= 0) throw new ArgumentOutOfRangeException(nameof(quantity));
```
Prefer `Argument*Exception.ThrowIf*` helpers; domain invariants throw domain
exceptions or return results consistently per layer.

## Anti-patterns

| Anti-pattern | Fix |
|---|---|
| `async void` methods | return `Task` (except event handlers) |
| `.Result` / `.Wait()` | `await` all the way |
| `catch (Exception) { }` | handle or rethrow with context |
| `new Service()` in constructors | constructor injection via DI |
| Public mutable fields | properties with appropriate accessors |
| `dynamic` in business logic | generics / explicit types |
| Mutable `static` state | DI scoping / `ConcurrentDictionary` |
| `string.Format` in loops | `StringBuilder` / interpolated handlers |
| Service locator (`GetService` everywhere) | constructor injection |
| DbContext as singleton / shared across threads | scoped lifetime |
| Binding entities from requests | DTOs + mapping |
| Sync-over-async, fire-and-forget tasks | awaited tasks, hosted services |

Performance notes: `Span<T>`/`Memory<T>` and pooling for hot parsing paths
only with benchmarks (BenchmarkDotNet); `StringBuilder` for loop
concatenation; avoid allocations in tight loops after profiling, not before.
Logging via `ILogger<T>` structured templates; `LoggerMessage` source
generation for hot paths. Health checks (`AddHealthChecks`) for liveness/
readiness; graceful shutdown honoured (`IHostApplicationLifetime`,
cancellation tokens).

## Verification gate

- `dotnet build -warnaserror` clean (nullable warnings included);
  `dotnet test` green, integration tests via `WebApplicationFactory`.
- DI validation on in development; no captive dependencies.
- Async audit: no `.Result/.Wait/async void` outside event handlers
  (analyzer-enforced where possible).
- EF: migrations apply to empty + existing DB; critical endpoint query
  count asserted; pagination enforced.
- Config: app fails fast with missing/invalid required options; secrets
  absent from repo and logs.
- Load smoke: p95 within budget, no thread-pool starvation symptoms.
