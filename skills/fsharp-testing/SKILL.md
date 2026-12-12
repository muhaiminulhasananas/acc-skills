---
name: fsharp-testing
description: Test F# code idiomatically — xUnit facts/theories, FsUnit or Unquote assertions, FsCheck property-based tests with custom generators, function-stub test doubles, and ASP.NET Core integration tests. Use when writing or reviewing F# unit, property, or integration tests, or organising an F# test project.
---

# F# Testing

F# rewards testing differently from C#: pure functions and discriminated
unions make property-based tests unusually powerful, and function values
make most mocking frameworks unnecessary. Lean into that instead of
transliterating object-oriented test habits.

## Stack choices

- **xUnit** as the runner (`[<Fact>]`, `[<Theory>]` with `InlineData` /
  `MemberData`) — the default, well-supported in F# projects.
- **Assertions**: FsUnit for fluent `should equal` style, or Unquote for
  quoted expressions that print the failing sub-expression values. Pick one
  per project; mixing reads as two dialects.
- **FsCheck** (with FsCheck.Xunit `[<Property>]`) for properties.
- **NSubstitute** only when an interface genuinely needs a double and a
  function stub cannot express it.

## Unit tests that read as specifications

Name tests by behaviour ("rejects expired token"), arrange with plain
values and small builder functions, assert one behaviour per test. Use
`Theory` for input/output tables instead of copy-pasted facts. Async code
returns `Task`/`Async` — await it properly in the test rather than blocking
with `.Result`, which hides deadlocks and mangles exceptions.

```fsharp
[<Fact>]
let ``discount never exceeds order total`` () =
    let order = { Total = 40m; Items = [] }
    applyDiscount 50m order |> fun o -> o.Total |> should equal 0m
```

## Property-based testing with FsCheck

State invariants, let FsCheck hunt counterexamples and shrink them:
round-trips (encode∘decode = id), idempotence, ordering, conservation
(split amounts sum to the original), model-vs-implementation equivalence.
Constrain generators to the valid domain — custom `Arbitrary` instances or
`Gen` combinators for types like non-empty lists, valid dates, money —
because properties drowning in invalid inputs test your guards, not your
logic. When FsCheck finds a failure, add the shrunk case as a regression
fact before fixing.

## Test doubles the F# way

Dependencies passed as functions are stubbed by passing a function:
`let service = makeService (fun _ -> async { return Ok user })`. Record-of-
functions interfaces give the same benefit with named members. Reserve
mocking libraries for wide .NET interfaces you don't own, and verify
behaviour through return values rather than interaction counts wherever
possible.

## Integration tests

For ASP.NET Core, `WebApplicationFactory` hosts the real pipeline in-memory;
swap external services (database, HTTP clients) at the DI boundary with
test doubles or containers. Test the contract: status codes, response
shapes, auth behaviour. Keep integration tests fewer and broader than unit
tests; they are slower and flakier by nature, so isolate shared state per
test class/collection.

## Organisation

Mirror the source layout, one test module per source module, shared
fixtures in a clearly-named support module. Fast tests run on every save
(`dotnet test` with filters for the current area); the full suite plus
coverage in CI. Watch mode during development for the inner loop. Flaky
tests are defects: quarantine with an issue reference, never retry-until-
green in silence.

## Pitfalls

- Testing implementation details (private helpers, exact call sequences)
  so refactors break tests without breaking behaviour.
- Properties that merely restate the implementation.
- Generators producing mostly-invalid data; assertions weakened to cope.
- Shared mutable fixtures leaking between parallel tests.

## Verification gate

Suite green from a clean build; new logic has unit coverage and, where an
invariant exists, a property; failure messages (Unquote/FsCheck shrinking)
actually diagnose; no test depends on execution order or wall-clock luck.

## Deep-dive references

- `references/stack-and-recipes.md`
