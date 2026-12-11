---
name: csharp-testing
description: C#/.NET testing with xUnit, FluentAssertions, NSubstitute/Moq, WebApplicationFactory, and Testcontainers — unit, integration, organization, and flaky-test practices. Use when writing, reviewing, or fixing .NET tests.
---

# C# Testing

A practical stack for .NET: xUnit as the framework, FluentAssertions for readable assertions, a mocking library for boundaries, and real infrastructure (via Testcontainers) where fakes would lie. Match the project's existing choices where they differ — consistency beats preference.

## Unit tests

- **Arrange–Act–Assert**, one behavior per test, names that state scenario and expectation: `Withdraw_WhenBalanceInsufficient_Throws` or the project's convention, applied consistently.
- `[Theory]` with `[InlineData]`/`[MemberData]`/`[ClassData]` for input tables instead of duplicated `[Fact]`s. Keep data near the test unless shared.
- Assert with FluentAssertions for intent-revealing failures: `result.Should().BeEquivalentTo(expected)`, `act.Should().Throw<InvalidOperationException>().WithMessage("*insufficient*")`. Assert outcomes, not internal call sequences, unless the interaction *is* the behavior.
- Test through public APIs. `InternalsVisibleTo` for genuinely internal logic is acceptable; reaching into privates via reflection is a design smell.
- Deterministic: inject clocks (`TimeProvider`), seed randomness, no `DateTime.Now` or `Task.Delay` dependence in logic under test.

```csharp
[Theory]
[InlineData(0)]
[InlineData(-5)]
public void Deposit_NonPositiveAmount_Throws(decimal amount)
{
    var account = new Account(balance: 100m);
    var act = () => account.Deposit(amount);
    act.Should().Throw<ArgumentOutOfRangeException>();
}
```

## Mocking

- Mock boundaries you don't own: HTTP clients, payment gateways, message buses, clocks. Don't mock value objects, DTOs, or the class under test; don't mock what you can construct cheaply (prefer real objects, then fakes, then mocks).
- NSubstitute or Moq per project standard. Verify only interactions that matter (`Received(1)` on the charge call), not every incidental call — over-verification makes tests brittle under refactor.
- Prefer `HttpMessageHandler` fakes / `WireMock`-style stubs over mocking `HttpClient` directly.
- Async code: `Returns(Task.FromResult(...))` / `ReturnsAsync`, and test cancellation paths where they exist.

## Integration tests

- **ASP.NET Core:** `WebApplicationFactory<Program>` with test configuration, replaced services via `ConfigureWebHost`, and `HttpClient` calls against real routing/middleware/serialization. This catches what unit tests can't: model binding, auth policies, filters, JSON shape.
- **Real infrastructure:** Testcontainers for databases/queues/caches — spin the actual engine in Docker per test class/collection, apply migrations, test against truth. In-memory EF Core provider is *not* a substitute: it doesn't enforce constraints, translations, or SQL behavior. Use SQLite in-memory only with eyes open about dialect differences.
- **Isolation:** unique database/schema per test class (or respawn/truncate between tests), no shared mutable state, tests runnable in parallel (`xunit.runner.json` / collection definitions where serialization is truly required).
- Mark categories/traits (`[Trait("Category","Integration")]`) so the fast unit loop stays fast and CI can stage suites.

## Test data

Builders/factories with sensible defaults and named overrides beat giant object initializers repeated everywhere:

```csharp
var order = new OrderBuilder().WithCustomer("cust-1").WithTotal(250m).Build();
```

Bogus or similar for realistic bulk data where shape matters; fixed seeds for reproducibility. Test data should make the *relevant* values obvious and hide the rest.

## Organization

- Mirror the production project structure; test project per production project (or per layer) with naming to match.
- Shared fixtures via `IClassFixture`/`ICollectionFixture` for expensive setup; `IAsyncLifetime` for async init/disposal. Dispose what you create.
- Keep tests independent of execution order — xUnit parallelizes by class by default; design for it.

## Running and coverage

```bash
dotnet test                                   # all
dotnet test --filter "FullyQualifiedName~ParserTests"
dotnet test --collect:"XPlat Code Coverage"   # coverage
dotnet watch test --project tests/MyApp.Tests # inner loop
```

Coverage (coverlet + ReportGenerator) finds untested behavior; don't chase percentages with assertion-free tests. Prioritize error paths and new code.

## Flaky and slow tests

Usual suspects: shared state, real time/sleeps, unseeded randomness, network dependence, test-order coupling, async race (`async void`, unawaited tasks). Diagnose with repeated runs and parallel execution; fix causes, don't add retries. Quarantine only temporarily, with a tracked issue and owner.

## Pitfalls

- Mocking everything and asserting mock calls — tests that pass while behavior is broken.
- EF InMemory provider giving false confidence about queries/constraints.
- `Thread.Sleep`/`Task.Delay` as synchronization — poll conditions or use proper async signals.
- Giant arrange blocks obscuring what's being tested — builders and fixtures exist for this.
- Testing framework behavior (that DI resolves, that JSON serializes) instead of your logic — except at integration boundaries, where that's exactly the point.
