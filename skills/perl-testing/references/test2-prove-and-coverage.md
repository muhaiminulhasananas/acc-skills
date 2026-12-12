# Test2::V0, prove, mocking, and coverage in depth

Companion to the main skill. Activate for writing new Perl (TDD), designing
suites, reviewing coverage, setting up infrastructure, migrating Test::More
to Test2::V0, or debugging failing tests.

## TDD loop

Red: write a failing test first (e.g. `t/unit/calculator.t` with subtests
asserting `add(2,3)==5`, `add(-1,1)==0`). Green: minimal implementation
(`lib/Calculator.pm`, Moo class, signatured method). Refactor with tests
green, running `prove -lv t/unit/calculator.t`. Never write the
implementation first and tests as decoration.

## Test::More fundamentals (core, widely deployed)

Plan upfront (`plan tests => N`) or end with `done_testing` — always one of
them, so silently skipped code cannot fake a pass. Core assertions: `is` /
`isnt` equality, `ok` boolean, `is_deeply` structures, `like` / `unlike`
regex (e.g. error mentions "not found"; output must not contain "password"),
`isa_ok`, `can_ok`. Conditional execution:

```perl
SKIP: {
    skip 'No database configured', 2 unless $ENV{TEST_DB};
    my $db = connect_db();
    ok($db->ping, 'database is reachable');
    is($db->version, '15', 'correct PostgreSQL version');
}
TODO: {
    local $TODO = 'Caching not yet implemented';
    is($cache->get('key'), 'value', 'cache returns value');
}
```

Skip count must match the assertions skipped; TODO marks expected failures
without hiding them.

## Test2::V0: why and how

Modern replacement: richer deep comparison, better diagnostics, cleaner
subtest scoping, extensible via `Test2::Tools::*`, backward-compatible with
Test::More tests. Prefer it for new projects; do not rewrite working
Test::More suites gratuitously.

Builders for partial/exact structure matching:

```perl
is($user->to_hash, hash {
    field name  => 'Alice';
    field email => match(qr/\@example\.com$/);
    field age   => validator(sub { $_ >= 18 });
    etc();                      # ignore remaining fields
}, 'user has expected fields');

is($result, array {
    item 'first';
    item match(qr/^second/);
    item DNE();                 # no extra items allowed
}, 'result matches expected list');

is($tags, bag { item 'perl'; item 'testing'; item 'tdd'; },
   'has all required tags regardless of order');
```

Subtests group related assertions and isolate state (`User creation`,
`User validation`); `warns { ... }` captures warnings for assertion.
Exceptions: `like(dies { divide(10,0) }, qr/Division by zero/, ...)` and
`ok(lives { divide(10,2) }, ...) or note($@)`; combine in an error-handling
subtest (valid config parses; missing file dies with `Cannot open`).

## Organization and prove

Layout: `t/00-load.t` (modules compile), `t/01-basic.t`, `t/unit/*.t` by
module, `t/integration/` (database, api), `t/lib/TestHelper.pm` shared
helpers loaded via `use lib 't/lib'` exporting factories such as
`create_test_db()`, `create_temp_dir()`, `fixture_path()` through Exporter,
and `t/fixtures/` data files (config.json, users.csv).

| Command | Purpose |
|---|---|
| `prove -l t/` | all tests, `lib/` in `@INC` |
| `prove -lv t/` / `prove -lv t/unit/user.t` | verbose, all or one file |
| `prove -lr t/` | recursive |
| `prove -lr -j8 t/` | parallel, 8 jobs |
| `prove -l --state=failed t/` | rerun only last failures |
| `prove -l --color --timer t/` | coloured, timed |
| `prove -l --formatter TAP::Formatter::JUnit t/ > results.xml` | CI XML |

`.proverc` can pin defaults (`-l`, `--color`, `--timer`, `-r`, `-j4`,
`--state=save`). Missing `-l` is the classic "Can't locate MyApp/User.pm in
@INC" failure — always include `lib/`.

## Fixtures, isolation, hermetic integration

Subtest isolation with `File::Temp` (`tempdir(CLEANUP => 1)`) and
`Path::Tiny` (`spew_utf8`) gives setup/teardown that cleans itself up.
Integration tests stay hermetic: in-memory SQLite via DBI
(`dbi:SQLite:dbname=:memory:`, `RaiseError => 1`, create table, insert,
select back) instead of a shared database; mock `HTTP::Tiny` for API tests
instead of the network. Keep tests fast: mock I/O, in-memory stores.

## Mocking at boundaries only

`Test::MockModule` replaces methods on a package and restores automatically
when the mock object leaves scope:

```perl
my $mock = Test::MockModule->new('MyApp::API');
$mock->mock(fetch_user => sub ($self, $id) {
    return { id => $id, name => 'Mock User', email => 'mock@test.com' };
});
# call-count verification: re-mock with a counter closure, call twice, is($n, 2)
```

For injectable doubles use `Test::MockObject` (`->mock()`, verify with
`->called_ok()`). Never monkey-patch via typeglob assignment
(`*MyApp::API::fetch_user = sub {...}`) — it leaks across tests. Over-mocking
is the cardinal sin: mock the dependency, not the code under test; a test
that only verifies a mock returns what you told it tests nothing. Mock
external dependencies (network, database, filesystem); trust CPAN modules to
work — do not test them.

## Coverage with Devel::Cover

`cover -test` runs and reports; step-wise: `perl -MDevel::Cover -Ilib
t/unit/user.t` then `cover`. HTML: `cover -report html`, open
`cover_db/coverage.html`. Threshold check: `cover -test -report text | grep
Total`. CI gate example (own composition): run `cover -test`, then parse the
text report restricted to `lib/` and exit 1 if total < 80. Aim for 80%+
focused on business-logic paths; coverage of trivial accessors is not the
goal, and chasing 100% produces brittle tests.

## Do / don't summary

Do: TDD red-green-refactor; Test2::V0 for new work; subtests; mock external
dependencies; `prove -l`; clear names ("user login with invalid password
fails"); edge cases (empty strings, undef, zero, boundaries); 80%+ coverage
of logic; fast tests. Don't: test implementation instead of behaviour; share
state between subtests (use `my`, never `our` — test pollution); skip
`done_testing`; over-mock; start new projects on Test::More; ignore failures
(all green before merge); test CPAN modules; write brittle over-specific
string matches.

Quick reference: run all `prove -lr t/`; one verbose `prove -lv
t/unit/user.t`; parallel `prove -lr -j8 t/`; coverage `cover -test && cover
-report html`; equality `is($got,$expected,'label')`; deep `is($got, hash {
field k => 'v'; etc() }, 'label')`; exception `like(dies {...}, qr/msg/,
'label')`; no exception `ok(lives {...}, 'label')`; mock
`Test::MockModule->new('Pkg')->mock(m => sub {...})`; skip/TODO blocks as
above.

## Verification gate

- [ ] Every file ends with `done_testing` or a fulfilled plan
- [ ] `prove -lr t/` green from a clean checkout; parallel run also green
      (catches shared-state pollution)
- [ ] Mocks scoped and restored; no typeglob patching; boundaries only
- [ ] Coverage measured on `lib/`, threshold enforced in CI
- [ ] Edge cases (undef/empty/zero/boundary) covered for new logic
