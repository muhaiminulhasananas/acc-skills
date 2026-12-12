# Perl Cookbook and Tooling (perl-patterns reference)

Worked patterns that sit behind the summary rules in `SKILL.md`. Every
example assumes the deployment floor has been checked first (`perl -v`,
and the same version pinned in CI), because several idioms below are
version-gated: signatures and `say` ride along with `use v5.36`,
the infix `isa` operator needs 5.32+, the experimental `class`
keyword needs 5.38+, multi-variable `for` lists are experimental in
5.36 and stable in 5.40, and native `try/catch` needs 5.40+.

## Signatures in anger

Defaults are evaluated per call, slurpy parameters must come last, and
arity errors are raised before the body runs — which is exactly why
manual `@_` unpacking is inferior: a wrong argument count there
silently becomes `undef` deep inside the routine.

```perl
use v5.36;

sub connect_db($host, $port = 5432, $timeout = 30) {
    return DBI->connect("dbi:Pg:host=$host;port=$port", undef, undef,
        { RaiseError => 1, PrintError => 0 });
}

sub log_message($level, @details) {
    say "[$level] " . join(' ', @details);
}
```

Decision table:

| Situation | Choice |
|---|---|
| Fixed arguments, some optional | Signature with defaults |
| Variadic tail | Slurpy `@rest` / `%opts` as last parameter |
| Named options, many of them | One hashref parameter, validated inside |
| Callback-heavy legacy API | Keep `@_`, document why, wrap it |

## Context, slices, and safe deep access

Context is not decoration: the same expression counts, copies, or
returns a list depending on where it sits. Force `scalar` when a count
is embedded in a larger expression, and never rely on a function
"knowing" which you meant.

```perl
my @items = (1, 2, 3, 4, 5);
my @copy  = @items;             # list context: all five
my $count = @items;             # scalar context: 5
say 'Items: ' . scalar @items;  # explicit, unambiguous

my $config = { database => { host => 'localhost', port => 5432,
                              options => ['utf8', 'sslmode=require'] } };
my $port    = $config->{database}{port};  # 5432
my $missing = $config->{cache}{host};     # undef, no exception

my %subset;
@subset{qw(host port)} = $config->{database}->@{qw(host port)};
my @first_two = $config->{database}{options}->@[0, 1];
```

Autovivification warning: merely *reading* `$config->{cache}{host}`
can create the intermediate `cache` hash in some contexts, and
assigning through a missing path definitely creates it. When absence
is meaningful (feature flags, optional sections), test with `exists`
level by level or use a defined-or chain, rather than discovering
later that your "read-only" check mutated the structure. A measured
`undef` is also different from a missing key: `exists` distinguishes
"present but undefined" from "absent", and conflating them loses
information callers may need.

Multi-variable iteration (experimental in 5.36, stable in 5.40):

```perl
use feature 'for_list';
no warnings 'experimental::for_list';
for my ($key, $val) (%$config) { say "$key => $val" }
```

Only enable the feature where the floor version is guaranteed; the
`no warnings` line must be scoped as narrowly as possible so it does
not silence unrelated experimental warnings elsewhere in the file.

## Error handling, three ways

Pick one mechanism per codebase and use it consistently; mixing all
three makes callers guess which failures throw and which return
`undef`.

`eval`/`die` for small scopes — check `$@` immediately, it is global
and the next `eval` overwrites it:

```perl
sub parse_config($path) {
    my $content = eval { path($path)->slurp_utf8 };
    die "Config error: $@" if $@;
    return decode_json($content);
}
```

Try::Tiny as the pragmatic default on 5.36–5.38; note the error lands
in `$_` inside `catch`, and the trailing semicolon after the block is
required:

```perl
use Try::Tiny;
sub fetch_user($id) {
    my $user = try {
        $db->resultset('User')->find($id) // die "User $id not found\n";
    } catch {
        warn "Failed to fetch user $id: $_";
        undef;
    };
    return $user;
}
```

Native `try/catch` on 5.40+, where the caught value is a lexical:

```perl
use v5.40;
sub divide($x, $y) {
    try {
        die "Division by zero" if $y == 0;
        return $x / $y;
    } catch ($e) {
        warn "Error: $e";
        return;
    }
}
```

Whichever mechanism: die with messages naming the operation and the
offending input (never secrets), end die messages with `\n` when you
do not want Perl appending "at file line N", and do not return `undef`
for both "not found" and "error" — that forces every caller to guess.

## Objects: Moo, roles, and the native class keyword

Moo with types validates at construction; a blessed hashref validates
nothing and lets typos become silent new fields.

```perl
package Shop::Customer;
use v5.36;
use Moo;
use Types::Standard qw(Str Int ArrayRef);
use namespace::autoclean;

has email => (is => 'ro', isa => Str, required => 1);
has name  => (is => 'ro', isa => Str, required => 1);
has roles => (is => 'ro', isa => ArrayRef[Str], default => sub { [] });
has age   => (is => 'ro', isa => Int, default => sub { 0 });

sub is_admin($self) { grep { $_ eq 'admin' } $self->roles->@* }
sub greet($self)    { "Hello, I'm " . $self->name }
1;
```

Reference defaults must be coderefs. `default => []` shares one array
across every instance, so one customer's role change leaks into all
the others — the classic Moo footgun.

Roles compose behaviour without inheritance trees; `requires` states
the contract the consuming class must satisfy:

```perl
package Role::Serializable;
use Moo::Role;
use JSON::MaybeXS qw(encode_json);
requires 'TO_HASH';
sub to_json($self) { encode_json($self->TO_HASH) }
1;

package Shop::Customer;   # (separate file in real code)
use Moo;
with 'Role::Serializable';
sub TO_HASH($self) { { name => $self->name, email => $self->email } }
1;
```

Reach for Moose only when its metaprotocol is genuinely needed
(traits, deep introspection); Moo covers the common case at a
fraction of the startup cost. The experimental native `class`
feature (5.38+, Corinna) is worth knowing for greenfield code where
the floor and team familiarity allow:

```perl
use v5.38;
use feature 'class';
no warnings 'experimental::class';

class Point {
    field $x :param;
    field $y :param;
    method magnitude() { sqrt($x**2 + $y**2) }
}
my $p = Point->new(x => 3, y => 4);
say $p->magnitude;   # 5
```

Decision table:

| Need | Choice |
|---|---|
| Plain data + validation | Moo + Types::Standard |
| Shared behaviour across unrelated classes | Moo::Role with `requires` |
| Metaprotocol, traits, heavy introspection | Moose |
| 5.38+ floor, team fluent, no CPAN OO needed | native `class` |
| One-off script hash | Plain hashref, no blessing theatre |

## Regexes that survive refactoring

Named captures plus `/x`, precompiled once with `qr//` outside loops:

```perl
my $log_re = qr{
    ^ (?<timestamp> \d{4}-\d{2}-\d{2} \s \d{2}:\d{2}:\d{2} )
    \s+ \[ (?<level> \w+ ) \]
    \s+ (?<message> .+ ) $
}x;
if ($line =~ $log_re) {
    say "Time: $+{timestamp}, Level: $+{level}";
    say "Message: $+{message}";
}

my $email_re = qr/^[A-Za-z0-9._%+-]+\@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;
sub validate_emails(@emails) { grep { $_ =~ $email_re } @emails }
```

Positional `$1..$9` across a long pattern breaks silently when a
group is inserted during refactoring; `$+{name}` does not. Remember
`$+{...}` is only valid immediately after a successful match — copy
captures into lexicals before calling anything else that might match.
For hostile-input regex safety (catastrophic backtracking, taint),
see the perl-security skill.

## File I/O

Three-argument open, lexical handle, explicit encoding; `autodie`
(core) removes repetitive `or die`:

```perl
use autodie;
sub read_file($path) {
    open my $fh, '<:encoding(UTF-8)', $path;
    local $/;
    my $content = <$fh>;
    close $fh;
    return $content;
}
```

Two-argument open (`open FH, $path` or `open FH, "< $path"`) is never
acceptable in new code: the filename is interpreted as a mode/command
string, which is a shell-injection risk with user data.

Path::Tiny for everyday work:

```perl
use Path::Tiny;
my $file = path('config', 'app.json');
my $content = $file->slurp_utf8;
$file->spew_utf8($new_content);
for my $child (path('src')->children(qr/\.pl$/)) {
    say $child->basename;
}
```

Edge cases: `slurp_utf8` dies on invalid UTF-8 (good — silent mojibake
is worse); `spew_utf8` truncates in place, so write to a temp file
and rename when a crash must not corrupt the original; directory
iteration order is filesystem order, sort when output must be stable.

## Project layout, exports, dynamic loading

```text
MyApp/
├── lib/MyApp/        App.pm, Config.pm, DB.pm, Util.pm (one package per file, ending 1;)
├── bin/myapp         thin entry point; logic lives in lib/
├── t/                00-load.t, unit/, integration/   (see perl-testing)
├── cpanfile          dependencies; test deps under `on test`
├── Makefile.PL       build system, where the project uses one
├── .perltidyrc       formatting the team agreed on
└── .perlcriticrc     lint severity/theme the team agreed on
```

Export sparingly — `@EXPORT_OK`, never default exports that pollute
every caller:

```perl
package MyApp::Util;
use v5.36;
use Exporter 'import';
our @EXPORT_OK   = qw(trim);
our %EXPORT_TAGS = (all => \@EXPORT_OK);
sub trim($str) { $str =~ s/^\s+|\s+$//gr }
1;
```

Dynamic loading only through safe mechanisms. String eval
(`eval "require $module"`, `eval "use $module"`) is a code-injection
risk; use Module::Runtime's `require_module($module)` and validate
the name against an allowlist when it comes from outside the program.

## Tooling configuration that earns its keep

`.perltidyrc` starter:

```text
-i=4     # 4-space indent
-l=100   # 100-char line length
-ci=4    # continuation indent
-ce      # cuddled else
-bar     # opening brace on same line
-nolq    # don't outdent long quoted strings
```

`.perlcriticrc` starter — severity 3 with core/pbp/security themes,
checked syscalls except `say`/`print`, explicit `return undef`
flagged harder, magic numbers limited to 0, 1, 2, -1:

```ini
severity = 3
theme = core + pbp + security

[InputOutput::RequireCheckedSyscalls]
functions = :builtins
exclude_functions = say print

[Subroutines::ProhibitExplicitReturnUndef]
severity = 4

[ValuesAndExpressions::ProhibitMagicNumbers]
allowed_values = 0 1 2 -1
```

Dependencies via cpanfile + Carton:

```bash
cpanm App::cpanminus Carton    # install the tools once
carton install                  # install deps from cpanfile
carton exec -- perl bin/myapp   # run with local deps
```

```perl
# cpanfile
requires 'Moo', '>= 2.005';
requires 'Path::Tiny';
requires 'JSON::MaybeXS';
requires 'Try::Tiny';
on test => sub {
    requires 'Test2::V0';
    requires 'Test::MockModule';
};
```

Pin the Perl floor in the cpanfile/CI matrix too; a dependency
resolving on your laptop's 5.40 says nothing about production's 5.36.

## Anti-pattern catalogue

1. Two-argument open — security risk, see above.
2. Indirect object syntax: `new Foo(bar => 1)` parses ambiguously;
   write `Foo->new(bar => 1)`.
3. Excessive `$_`: chained `map { process($_) } grep { validate($_) }`
   is hard to debug; break into named steps
   (`my @valid = grep {...} @items; my @results = map {...} @valid;`).
4. `no strict 'refs'` symbol-table tricks
   (`${"My::Package::$var"} = $value`) — almost always wrong; a hash
   does the same job safely.
5. Mutable `our $TIMEOUT = 30` globals as configuration — use
   `use constant TIMEOUT => 30`, or better a Moo attribute with a
   default so tests can override it per instance.
6. String eval for module loading or dispatch.
7. `builtin::true/false` without noting it is experimental on 5.36+
   (`use builtin 'true', 'false';`) — fine where the floor allows,
   a surprise where it does not.
8. Modernizing syntax while leaving the architecture untouched, then
   calling it a refactor.

## Verification

- `perl -c` clean with warnings on every touched file.
- perltidy and perlcritic pass at the project's own settings (not
  yours).
- Tests green (perl-testing), including at the minimum supported Perl
  in the CI matrix.
- No legacy idiom from the SKILL.md table remains in touched files
  without a stated reason.
- New defaults that are references are coderefs; new regexes use
  named captures; new file opens are three-argument with encoding.
