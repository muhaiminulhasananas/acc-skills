---
name: csharp-testing
description: C#/.NET testing with xUnit, FluentAssertions, NSubstitute/Moq, WebApplicationFactory, and Testcontainers — unit, integration, organization, and flaky-test practices. Use when writing, reviewing, or fixing .NET tests.
---

# C# Testing

A practical stack for .NET: xUnit as the framework, FluentAssertions for readable assertions, a mocking library for boundaries, and real infrastructure (via Testcontainers) where fakes would lie. Match the project's existing choices where they differ — consistency beats preference. Activate this when writing new tests, reviewing test quality and coverage, setting up test infrastructure, or debugging flaky/slow tests.

## Test framework stack

| Tool | Purpose |
|---|---|
| **xUnit** | Test framework (preferred for .NET) |
| **FluentAssertions** | Readable assertion syntax with intent-revealing failures |
| **NSubstitute** or **Moq** | Mocking dependencies (one per project, consistently) |
| **Testcontainers** | Real infrastructure in integration tests |
| **WebApplicationFactory** | ASP.NET Core integration tests |
| **Bogus** | Realistic test data generation (fixed seeds) |

## Unit test structure: Arrange–Act–Assert

One behaviour per test, names stating scenario and expectation — `Method_ExpectedResult_WhenCondition` — applied consistently. Substitutes are fields, the system under test (`_sut`) is built in the constructor; xUnit creates a fresh test-class instance per test, so constructor setup is per-test isolation, not shared state.

```csharp
public sealed class InvoiceServiceTests
{
    private readonly IInvoiceRepository _repository = Substitute.For<IInvoiceRepository>();
    private readonly ILogger<InvoiceService> _logger = Substitute.For<ILogger<InvoiceService>>();
    private readonly InvoiceService _sut;

    public InvoiceServiceTests() => _sut = new InvoiceService(_repository, _logger);

    [Fact]
    public async Task IssueAsync_ReturnsSuccess_WhenRequestIsValid()
    {
        // Arrange
        var request = new IssueInvoiceRequest
        {
            CustomerId = "cust-123",
            Lines = [new InvoiceLine("CONSULTING", 2, 29.99m)]
        };

        // Act
        var result = await _sut.IssueAsync(request, CancellationToken.None);

        // Assert
        result.IsSuccess.Should().BeTrue();
        result.Value.Should().NotBeNull();
        result.Value!.CustomerId.Should().Be("cust-123");
    }

    [Fact]
    public async Task IssueAsync_ReturnsFailure_WhenNoLines()
    {
        var request = new IssueInvoiceRequest { CustomerId = "cust-123", Lines = [] };

        var result = await _sut.IssueAsync(request, CancellationToken.None);

        result.IsSuccess.Should().BeFalse();
        result.Error.Should().Contain("at least one line");
    }
}
```

Assert outcomes on typed properties, not `ToString()` output; one logical assertion per test (several FluentAssertions calls verifying one outcome is fine). Test through public APIs — `InternalsVisibleTo` for genuinely internal logic is acceptable, reaching into privates via reflection is a design smell. Keep tests deterministic: inject clocks (`TimeProvider`), seed randomness, no `DateTime.Now` or `Task.Delay` dependence in logic under test.

## Parameterized tests with Theory

Input tables instead of duplicated `[Fact]`s. `[InlineData]` for constants, `[MemberData]`/`[ClassData]` for objects; keep data near the test unless shared.

```csharp
[Theory]
[InlineData("", false)]
[InlineData("a", false)]
[InlineData("ab@c.d", false)]
[InlineData("user@example.com", true)]
[InlineData("user+tag@example.co.uk", true)]
public void IsValidEmail_ReturnsExpected(string email, bool expected)
    => EmailValidator.IsValid(email).Should().Be(expected);

[Theory]
[MemberData(nameof(InvalidInvoiceCases))]
public async Task IssueAsync_RejectsInvalidRequests(IssueInvoiceRequest request, string expectedError)
{
    var result = await _sut.IssueAsync(request, CancellationToken.None);

    result.IsSuccess.Should().BeFalse();
    result.Error.Should().Contain(expectedError);
}

public static TheoryData<IssueInvoiceRequest, string> InvalidInvoiceCases => new()
{
    { new() { CustomerId = "", Lines = [ValidLine()] }, "CustomerId" },
    { new() { CustomerId = "c1", Lines = [] }, "at least one line" },
    { new() { CustomerId = "c1", Lines = [new("", 1, 10m)] }, "SKU" },
};
```

Exception assertions follow the same shape: `var act = () => account.Deposit(amount); act.Should().Throw<ArgumentOutOfRangeException>();` — with `WithMessage("*insufficient*")` when the message is part of the contract. `BeEquivalentTo(expected)` compares object graphs by value.

## Mocking with NSubstitute (or Moq)

Mock boundaries you don't own: repositories, HTTP clients, payment gateways, message buses, clocks. Don't mock value objects, DTOs, or the class under test; don't mock what you can construct cheaply — prefer real objects, then fakes, then mocks. Prefer `HttpMessageHandler` fakes / WireMock-style stubs over mocking `HttpClient` directly.

Stubbing a return, including a null result:

```csharp
[Fact]
public async Task GetInvoiceAsync_ReturnsNull_WhenNotFound()
{
    var invoiceId = Guid.NewGuid();
    _repository.FindByIdAsync(invoiceId, Arg.Any<CancellationToken>())
        .Returns((Invoice?)null);

    var result = await _sut.GetInvoiceAsync(invoiceId, CancellationToken.None);

    result.Should().BeNull();
}
```

Verifying an interaction — only when the interaction *is* the behaviour:

```csharp
[Fact]
public async Task IssueAsync_PersistsInvoice()
{
    var request = ValidInvoiceRequest();

    await _sut.IssueAsync(request, CancellationToken.None);

    await _repository.Received(1).AddAsync(
        Arg.Is<Invoice>(i => i.CustomerId == request.CustomerId),
        Arg.Any<CancellationToken>());
}
```

Verify only interactions that matter (`Received(1)` on the charge/persist call), not every incidental call — over-verification makes tests brittle under refactor and produces suites that pass while behaviour is broken. Async stubs use `Returns(Task.FromResult(...))` / `ReturnsAsync` equivalents, and cancellation paths get tested where they exist: always pass a `CancellationToken`, and verify cancellation is honoured rather than ignored.

## ASP.NET Core integration tests

`WebApplicationFactory<Program>` with `IClassFixture` hosts the real app in-memory: real routing, middleware, model binding, auth policies, filters, and JSON shape — everything unit tests cannot catch. Replace services via `ConfigureWebHost`/`ConfigureServices`:

```csharp
public sealed class InvoiceApiTests : IClassFixture<WebApplicationFactory<Program>>
{
    private readonly HttpClient _client;

    public InvoiceApiTests(WebApplicationFactory<Program> factory)
    {
        _client = factory.WithWebHostBuilder(builder =>
        {
            builder.ConfigureServices(services =>
            {
                // Swap the real database registration for a test one
                services.RemoveAll<DbContextOptions<AppDbContext>>();
                services.AddDbContext<AppDbContext>(options =>
                    options.UseInMemoryDatabase("TestDb"));
            });
        }).CreateClient();
    }

    [Fact]
    public async Task GetInvoice_Returns404_WhenNotFound()
    {
        var response = await _client.GetAsync($"/api/invoices/{Guid.NewGuid()}");
        response.StatusCode.Should().Be(HttpStatusCode.NotFound);
    }

    [Fact]
    public async Task CreateInvoice_Returns201_WithValidRequest()
    {
        var request = new IssueInvoiceRequest
        {
            CustomerId = "cust-1",
            Lines = [new("CONSULTING", 1, 19.99m)]
        };

        var response = await _client.PostAsJsonAsync("/api/invoices", request);

        response.StatusCode.Should().Be(HttpStatusCode.Created);
        response.Headers.Location.Should().NotBeNull();
    }
}
```

Caution: the EF Core InMemory provider is *not* a substitute for a real database — it doesn't enforce constraints, translations, or SQL behaviour. It's acceptable for API-shape tests like the above; data-layer truth needs Testcontainers. SQLite in-memory only with eyes open about dialect differences.

## Testing with Testcontainers

Spin the actual engine in Docker per test class/collection, apply migrations, test against truth. `IAsyncLifetime` gives async init/disposal:

```csharp
public sealed class PostgresInvoiceRepositoryTests : IAsyncLifetime
{
    private readonly PostgreSqlContainer _postgres = new PostgreSqlBuilder()
        .WithImage("postgres:16-alpine")
        .Build();

    private AppDbContext _db = null!;

    public async Task InitializeAsync()
    {
        await _postgres.StartAsync();
        var options = new DbContextOptionsBuilder<AppDbContext>()
            .UseNpgsql(_postgres.GetConnectionString())
            .Options;
        _db = new AppDbContext(options);
        await _db.Database.MigrateAsync();
    }

    public async Task DisposeAsync()
    {
        await _db.DisposeAsync();
        await _postgres.DisposeAsync();
    }

    [Fact]
    public async Task AddAsync_PersistsInvoice()
    {
        var repo = new SqlInvoiceRepository(_db);
        var invoice = Invoice.Create("cust-1", [new InvoiceLine("CONSULTING", 2, 10m)]);

        await repo.AddAsync(invoice, CancellationToken.None);

        var found = await repo.FindByIdAsync(invoice.Id, CancellationToken.None);
        found.Should().NotBeNull();
        found!.Lines.Should().HaveCount(1);
    }
}
```

Isolation: unique database/schema per test class (or respawn/truncate between tests), no shared mutable state, tests runnable in parallel — xUnit parallelizes by class by default; use collection definitions / `xunit.runner.json` only where serialization is truly required. Mark categories with traits (`[Trait("Category", "Integration")]`) so the fast unit loop stays fast and CI can stage suites.

## Test organization

Mirror the production structure; a test project per production project (or per layer), shared helpers in their own project:

```
tests/
  MyApp.UnitTests/
    Services/
      InvoiceServiceTests.cs
      PaymentServiceTests.cs
    Validators/
      EmailValidatorTests.cs
  MyApp.IntegrationTests/
    Api/
      InvoiceApiTests.cs
    Repositories/
      InvoiceRepositoryTests.cs
  MyApp.TestHelpers/
    Builders/
      InvoiceBuilder.cs
    Fixtures/
      DatabaseFixture.cs
```

Shared expensive setup via `IClassFixture`/`ICollectionFixture`; dispose what you create. Tests must be independent of execution order.

## Test data builders

Builders with sensible defaults and named overrides beat giant object initializers repeated everywhere; relevant values stay obvious, the rest is hidden:

```csharp
public sealed class InvoiceBuilder
{
    private string _customerId = "cust-default";
    private readonly List<InvoiceLine> _lines = [new("CONSULTING", 1, 10m)];

    public InvoiceBuilder WithCustomer(string customerId)
    {
        _customerId = customerId;
        return this;
    }

    public InvoiceBuilder WithLine(string sku, int quantity, decimal price)
    {
        _lines.Add(new InvoiceLine(sku, quantity, price));
        return this;
    }

    public Invoice Build() => Invoice.Create(_customerId, _lines);
}

// Usage
var invoice = new InvoiceBuilder()
    .WithCustomer("cust-vip")
    .WithLine("PREMIUM", 3, 99.99m)
    .Build();
```

Bogus for realistic bulk data where shape matters, always with fixed seeds for reproducibility.

## Anti-patterns

| Anti-pattern | Fix |
|---|---|
| Testing implementation details | Test behaviour and outcomes |
| Shared mutable test state | Fresh instance per test (xUnit constructors) |
| `Thread.Sleep` in async tests | Poll conditions / proper async signals; `Task.Delay` with timeout only as a last resort |
| Asserting on `ToString()` output | Assert on typed properties |
| One giant assertion per test | One logical assertion per test |
| Test names describing implementation | Name by behaviour: `Method_ExpectedResult_WhenCondition` |
| Ignoring `CancellationToken` | Always pass it and verify cancellation |
| Mocking everything, asserting mock calls | Real objects/fakes first; verify only meaningful interactions |
| EF InMemory as database proof | Testcontainers for data-layer truth |
| Giant arrange blocks | Builders and fixtures |
| Testing framework behaviour | Your logic — except at integration boundaries, where that's the point |

## Flaky and slow tests

Usual suspects: shared state, real time/sleeps, unseeded randomness, network dependence, test-order coupling, async races (`async void`, unawaited tasks). Diagnose with repeated and parallel runs; fix causes, don't add retries. Quarantine only temporarily, with a tracked issue and owner.

## Running tests

```bash
dotnet test                                            # all tests
dotnet test --collect:"XPlat Code Coverage"            # coverage
dotnet test tests/MyApp.UnitTests/                     # specific project
dotnet test --filter "FullyQualifiedName~InvoiceService"  # by name
dotnet watch test --project tests/MyApp.UnitTests/     # watch mode, inner loop
```

Coverage (coverlet + ReportGenerator) finds untested behaviour; don't chase percentages with assertion-free tests. Prioritize error paths and new code.

## Verification gate

- [ ] Tests are AAA, behaviour-named, deterministic, order-independent
- [ ] Mocks only at boundaries; interactions verified sparingly
- [ ] Integration tests use real routing and, for data, a real engine
- [ ] Cancellation and error paths covered, not just happy paths
- [ ] Suite runs green in parallel, repeatedly, without retries
