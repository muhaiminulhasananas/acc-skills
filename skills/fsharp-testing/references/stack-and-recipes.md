# F# Testing Stack and Recipes (fsharp-testing reference)

Activate when writing new F# tests, reviewing test quality and
coverage, setting up test infrastructure for an F# project, or
debugging flaky/slow tests. Shared .NET infrastructure
(`WebApplicationFactory`, Testcontainers) behaves the same as in C#
— see `csharp-testing` — and architecture/DI conventions live in
`dotnet-patterns`; this reference covers the F#-specific surface.

## The stack, and what each piece is for

| Tool | Purpose | Reach for it when |
|---|---|---|
| xUnit | Test framework (standard .NET choice) | Always; the runner everything else plugs into |
| FsUnit.xUnit | F#-friendly assertion syntax (`should equal`) | Fluent assertions read better than raw `Assert.*` |
| Unquote | Assertions via F# quotations (`test <@ … @>`) | Failure messages must show the full expression |
| FsCheck.xUnit | Property-based testing in xUnit | A function has invariants over many inputs |
| NSubstitute | Mocking .NET interfaces | The dependency is a C#-style interface |
| Testcontainers | Real infrastructure in containers | In-memory fakes would hide real behaviour (SQL dialect, constraints) |
| WebApplicationFactory | ASP.NET Core integration tests | Testing through the real HTTP pipeline |

Do not adopt all of them by default. xUnit + one assertion style +
FsCheck covers most F# codebases; add NSubstitute/Testcontainers
when the dependency shape demands it.

## Unit tests: FsUnit style

Backtick-quoted names make test lists read as specifications:

```fsharp
module OrderPlacementTests

open Xunit
open FsUnit.Xunit

[<Fact>]
let ``new orders start as Pending`` () =
    let placed = Order.create "cust-9" [ sampleLine ]
    placed.Status |> should equal Pending

[<Fact>]
let ``confirm changes status to Confirmed`` () =
    let order = Order.create "cust-1" [ validItem ]
    let confirmed = Order.confirm order
    confirmed.Status |> should be (ofCase <@ Confirmed @>)
```

`ofCase` asserts on the discriminated-union case without forcing you
to construct the full payload — use it when the case is the
behaviour and the payload is incidental; assert the payload
explicitly when it is not.

## Assertions with Unquote

Unquote evaluates the quotation and, on failure, prints the
expression with sub-values substituted — "expected X, got Y" becomes
a readable trace of *which part* diverged:

```fsharp
module OrderValidationTests

open Xunit
open Swensen.Unquote

[<Fact>]
let ``PlaceOrder returns success when request is valid`` () =
    let request = { CustomerId = "cust-123"; Items = [ validItem ] }
    let result = OrderService.placeOrder request
    test <@ Result.isOk result @>

[<Fact>]
let ``order total sums item prices`` () =
    let items = [ { Sku = "A"; Quantity = 2; Price = 10m }
                  { Sku = "B"; Quantity = 1; Price = 5m } ]
    let total = Order.calculateTotal items
    test <@ total = 25m @>

[<Fact>]
let ``validated email rejects empty input`` () =
    let result = ValidatedEmail.create ""
    test <@ Result.isError result @>
```

Assert on typed values and pattern matches, never on `sprintf`
output: string assertions break on formatting changes and hide type
errors that a typed assertion would catch at compile time.

## Async tests

Return the `task { }` computation expression directly; xUnit awaits
it. Do not block with `.Result` / `Async.RunSynchronously` in tests —
that is how deadlocks and flaky timeouts enter a suite.

```fsharp
[<Fact>]
let ``PlaceOrder returns success when request is valid`` () = task {
    let deps = createTestDeps ()
    let request = { CustomerId = "cust-123"; Items = [ validItem ] }
    let! result = OrderService.placeOrder deps request
    test <@ Result.isOk result @>
}

[<Fact>]
let ``PlaceOrder returns error when items are empty`` () = task {
    let deps = createTestDeps ()
    let request = { CustomerId = "cust-123"; Items = [] }
    let! result = OrderService.placeOrder deps request
    test <@ Result.isError result @>
}
```

Always pass and verify `CancellationToken` where the API accepts
one; a test that ignores cancellation cannot catch code that does
the same. For eventually-consistent assertions use polling helpers
with a timeout, never `Thread.Sleep` — sleep-based tests are slow
when they pass and flaky when they matter.

## Parameterized tests with Theory

```fsharp
[<Theory>]
[<InlineData("")>]
[<InlineData("   ")>]
let ``PlaceOrder rejects empty customer ID`` (customerId: string) =
    let request = { CustomerId = customerId; Items = [ validItem ] }
    let result = OrderService.placeOrder request
    result |> should be (ofCase <@ Error @>)

[<Theory>]
[<InlineData("", false)>]
[<InlineData("a", false)>]
[<InlineData("user@example.com", true)>]
[<InlineData("user+tag@example.co.uk", true)>]
let ``IsValidEmail returns expected result`` (email: string, expected: bool) =
    test <@ EmailValidator.isValid email = expected @>
```

`InlineData` suits primitive cases; for record/DU inputs use
`MemberData` with typed values so cases stay compile-checked.
Whitespace-only and empty are different cases — include both, as
above; validators that trim after checking emptiness pass one and
fail the other.

## Property-based testing with FsCheck

State the invariant, let FsCheck hunt for counterexamples, and keep
the shrunk failing case as a regression `Fact` once found:

```fsharp
open FsCheck
open FsCheck.Xunit

[<Property>]
let ``order total is always non-negative``
        (items: NonEmptyList<PositiveInt * decimal>) =
    let orderItems =
        items.Get
        |> List.map (fun (qty, price) ->
            { Sku = "SKU"; Quantity = qty.Get; Price = abs price })
    Order.calculateTotal orderItems >= 0m

[<Property>]
let ``serialization roundtrips`` (order: Order) =
    let json = JsonSerializer.Serialize order
    JsonSerializer.Deserialize<Order> json = order
```

Use FsCheck's constrained types (`PositiveInt`, `NonEmptyList`,
`NonEmptyString`) instead of filtering with `==>` everywhere;
heavy precondition filtering starves the generator and silently
tests almost nothing. Roundtrip, idempotence, commutativity, and
"output is a permutation of input" are the highest-yield property
shapes. Watch for properties that are true but vacuous (asserting
`total >= 0m` when prices can be negative in production means the
*test* encoded the wrong domain — fix the generator or the code,
deliberately).

### Custom generators

When arbitrary values are mostly invalid (emails, SKUs, dates in
range), generate valid ones by construction:

```fsharp
type OrderGenerators =
    static member ValidEmail () =
        gen {
            let! user = Gen.elements [ "alice"; "bob"; "carol" ]
            let! domain = Gen.elements [ "example.com"; "test.org" ]
            return $"{user}@{domain}"
        }
        |> Arb.fromGen

[<Property(Arbitrary = [| typeof<OrderGenerators> |])>]
let ``valid emails pass validation`` (email: string) =
    EmailValidator.isValid email
```

Keep generators in the test project near the domain types they
build; a generator that drifts from the real validation rules
produces green properties over impossible inputs.

## Test doubles the F# way

Function stubs are preferred: dependencies as a record of functions
are trivially faked, with mutable capture cells for assertions.

```fsharp
let createTestDeps () =
    let mutable savedOrders = []
    { FindOrder = fun id -> task { return Map.tryFind id testData }
      SaveOrder = fun order -> task { savedOrders <- order :: savedOrders }
      SendNotification = fun _ -> Task.CompletedTask }

[<Fact>]
let ``PlaceOrder saves the confirmed order`` () = task {
    let mutable saved = []
    let deps =
        { createTestDeps () with
            SaveOrder = fun order -> task { saved <- order :: saved } }
    let! _ = OrderService.placeOrder deps validRequest
    test <@ saved.Length = 1 @>
}
```

Fresh state per test — the mutable cell is created inside the test,
never shared at module level, or parallel test execution turns it
into a race. Record-update syntax (`{ deps with SaveOrder = … }`)
keeps each test's deviation from the default explicit and small.

NSubstitute only when the dependency is a .NET interface you cannot
reshape:

```fsharp
open NSubstitute

[<Fact>]
let ``calls repository with correct ID`` () = task {
    let repo = Substitute.For<IOrderRepository>()
    repo.FindByIdAsync(Arg.Any<Guid>(), Arg.Any<CancellationToken>())
        .Returns(Task.FromResult(Some testOrder))
    let service = OrderService(repo)
    let! _ = service.GetOrder(testOrder.Id, CancellationToken.None)
    do! repo.Received(1).FindByIdAsync(testOrder.Id, Arg.Any<CancellationToken>())
}
```

Verify interactions sparingly (call count/arguments) and behaviour
preferentially; interaction-heavy tests break on every refactor
that preserves outcomes.

## ASP.NET Core integration tests

`WebApplicationFactory<Program>` hosts the real pipeline in-process;
swap infrastructure registrations in `ConfigureServices`:

```fsharp
type OrderApiTests (factory: WebApplicationFactory<Program>) =
    interface IClassFixture<WebApplicationFactory<Program>>

    let client =
        factory.WithWebHostBuilder(fun builder ->
            builder.ConfigureServices(fun services ->
                services.RemoveAll<DbContextOptions<AppDbContext>>() |> ignore
                services.AddDbContext<AppDbContext>(fun options ->
                    options.UseInMemoryDatabase("TestDb") |> ignore) |> ignore))
            .CreateClient()

    [<Fact>]
    member _.``GET order returns 404 when not found`` () = task {
        let! response = client.GetAsync($"/api/orders/{Guid.NewGuid()}")
        test <@ response.StatusCode = HttpStatusCode.NotFound @>
    }
```

Caveats: EF Core's in-memory provider does not enforce relational
constraints, transactions, or SQL translation — queries that pass
in-memory can fail against the real database. Use Testcontainers
with the real engine for repository tests where that matters, and
give each test class its own database name/container so parallel
classes do not share state. `IClassFixture` shares the factory per
class; mutable state seeded through it leaks between tests in the
class unless reset.

## Organisation

```text
tests/
  MyApp.Tests/
    Unit/          OrderServiceTests.fs, PaymentServiceTests.fs
    Integration/   OrderApiTests.fs, OrderRepositoryTests.fs
    Properties/    OrderPropertyTests.fs
    Helpers/       TestData.fs, TestDeps.fs
```

F# file order matters: helpers must precede the test files that use
them in the project file. Keep shared builders (`validItem`,
`validRequest`, `createTestDeps`) in `Helpers/` so a domain change
updates one place, and make builders produce *valid* defaults that
tests then perturb in exactly one dimension.

## Anti-patterns

| Anti-pattern | Fix |
|---|---|
| Testing implementation details | Test behaviour and outcomes |
| Mutable shared test state | Fresh state per test |
| `Thread.Sleep` in async tests | `Task.Delay` with timeout, or polling helpers |
| Asserting on `sprintf` output | Assert typed values / pattern matches |
| Ignoring `CancellationToken` | Pass and verify cancellation |
| Skipping property tests | FsCheck for any function with clear invariants |
| Blocking on `.Result` | Return the `task { }` to xUnit |
| One giant test asserting everything | One behaviour per test; name states it |
| Flaky test retried until green | Quarantine, find the race, fix or delete |

## Running tests

```bash
dotnet test                                            # all tests
dotnet test --collect:"XPlat Code Coverage"            # with coverage
dotnet test tests/MyApp.Tests/                         # one project
dotnet test --filter "FullyQualifiedName~OrderService" # by name
dotnet watch test --project tests/MyApp.Tests/         # watch mode
```

Coverage is a diagnostic, not a target: a line covered by a
vacuous assertion is not tested. Review *which* branches lack
assertions, especially error paths, before chasing a percentage.
For flaky/slow suites: run with `--blame-hang-timeout`, check for
shared mutable state and sleep-based waits first, then profile the
slowest tests — integration tests sharing one database are the
usual suspect.
