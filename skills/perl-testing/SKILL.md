---
name: perl-testing
description: Perl testing with Test2::V0 and Test::More — TDD workflow, subtests, deep-comparison builders, exception and warning assertions, fixtures and tempdirs, mocking at boundaries, prove runner configuration, in-memory integration tests, and Devel::Cover coverage gates. Use when writing or fixing Perl tests, setting up a suite, or measuring coverage.
---

# Perl testing that catches regressions instead of decorating code

A test suite earns its keep when a behavior change turns it red for the right
reason. That means tests assert behavior through public interfaces, run fast
enough to run always, and isolate state so failures point at causes.

## The TDD loop

Red: write the smallest test expressing the next behavior; run it; confirm it
fails for the expected reason (missing feature, not a typo in the test).
Green: minimal implementation. Refactor: improve structure with the suite as
safety net. Skipping the "watch it fail" step produces tests that may never
have been capable of failing.

```perl
# t/unit/pricing.t
use v5.36;
use Test2::V0;
use lib 'lib';
use Shop::Pricing;

subtest 'bulk discount' => sub {
    my $p = Shop::Pricing->new;
    is($p->total(qty => 10, unit => 100), 950, '5% off at 10+');
    is($p->total(qty => 1,  unit => 100), 100, 'no discount below threshold');
};
done_testing;
```

## Test2::V0 for new work, Test::More where it lives

Test2::V0 is the modern default: better diagnostics, subtests, and builders
for partial deep comparison. Existing Test::More suites keep working; migrate
opportunistically, not as a flag day.

Builders assert the fields you care about and ignore the rest explicitly:

```perl
is($user->to_hash, hash {
    field name  => 'Alice';
    field email => match(qr/\@example\.com\z/);
    field age   => validator(sub { $_ >= 18 });
    etc();
}, 'user shape');

is($tags, bag { item 'perl'; item 'testing'; }, 'tags, any order');
```

Exceptions and warnings are assertions, not noise:

```perl
like(dies { divide(10, 0) }, qr/division by zero/i, 'dies on /0');
ok(lives { divide(10, 2) }, 'lives on valid input') or note($@);
```

Always end with `done_testing` (or a plan) — without it, a test file that
dies halfway can look deceptively quiet. Name tests as behavior statements
("login with wrong password fails"), not method echoes.

## Organization and prove

```text
t/00-load.t          modules compile
t/unit/…             fast, isolated, mocked boundaries
t/integration/…      real DB/filesystem, still hermetic
t/lib/TestHelper.pm  factories and shared setup (use lib 't/lib')
t/fixtures/…         input data files
```

```bash
prove -lr t/                 # recursive, lib/ on @INC
prove -lv t/unit/pricing.t   # one file, verbose
prove -lr -j8 t/             # parallel — only if tests are truly isolated
prove -l --state=failed t/   # rerun last failures
```

The `-l` flag (add `lib/` to `@INC`) is the most common missing piece;
encode defaults in `.proverc` (`-l`, `-r`, `--timer`, `-j4`) so nobody has
to remember. Parallel prove exposes shared-state bugs — that is a feature,
but fix the isolation rather than dropping parallelism silently.

## Fixtures, isolation, and hermetic integration

Each subtest builds its own state: tempdirs with cleanup
(`File::Temp::tempdir(CLEANUP => 1)`), fresh objects, lexical variables only
— `our` in tests leaks between subtests. For database integration, in-memory
SQLite gives real SQL behavior without a server; where dialect matters
(Postgres-specific SQL), use a disposable test database and skip cleanly
(`SKIP` with a reason and count) when it is not configured. Mark known-broken
behavior with `TODO` and a reason, so the suite stays green-but-honest and
the test starts passing loudly when fixed. Never let tests depend on network,
wall-clock time, or execution order; inject clocks and seed randomness.

## Mocking at boundaries only

Mock what you do not own — external APIs, mailers, payment gateways — with
Test::MockModule (scoped, auto-restored) or lightweight Test::MockObject
doubles injected as dependencies:

```perl
my $mock = Test::MockModule->new('Shop::Gateway');
$mock->mock(charge => sub ($self, %args) { return { ok => 1, id => 'ch_1' } });
# restored when $mock leaves scope
```

Never monkey-patch without restoration, and never mock the code under test:
a test verifying a mock returns what you told it to verifies nothing. Prefer
dependency injection in the design so doubles slot in without patching.

## Coverage with Devel::Cover

```bash
cover -test                 # run suite under coverage
cover -report html          # inspect uncovered lines/branches
```

Aim coverage at business logic and error paths (80%+ is a reasonable floor,
not a target to game). Read the uncovered branches: the valuable output is
the list of untested error handling, not the percentage. Gate CI on a floor
for `lib/` so coverage cannot silently rot, and exclude generated/vendored
code from the metric rather than writing tests for it.

## What to test, what to skip

Test: boundary values (0, empty, undef, max), error paths, state transitions,
serialization round-trips, and every bug fix (regression test first). Skip:
CPAN modules' internals, trivial accessors, and implementation details whose
change should not break anything — brittle tests that assert exact log
strings or internal call order tax every refactor.

## Pitfalls

- Missing `done_testing`; missing `-l`; tests passing only in file order.
- Shared fixtures mutated across subtests; `our` variables; leftover temp
  files.
- Over-mocking until the test is a tautology.
- Asserting implementation (mock call counts on internals) instead of
  behavior.
- Slow suites people stop running — mock I/O, parallelize, keep unit tests
  in milliseconds.

## Verification gate

Suite runs green via `prove -lr t/` from a clean checkout, in parallel too;
new behavior has a test seen failing before the fix; coverage floor holds;
skips/TODOs carry reasons; no test touches network or shared state.

## Deep-dive reference

See [`references/test2-prove-and-coverage.md`](references/test2-prove-and-coverage.md) for TDD loop, Test::More/Test2::V0 patterns, prove and .proverc, fixtures, mocking boundaries, Devel::Cover gates.
