---
name: perl-patterns
description: Modern Perl 5.36+ idioms for maintainable code — version pragma, subroutine signatures, postfix dereferencing, isa, context awareness, error handling, Moo objects and roles, readable regexes, safe file I/O, module layout, and tooling. Use when writing, reviewing, or modernizing Perl code, or migrating legacy Perl to current idioms.
---

# Modern Perl, without the legacy boilerplate

Perl's reputation problem is mostly old Perl. Since 5.36 a single pragma
turns on strict, warnings, signatures, and `say`, and the idioms below read
like a contemporary language. Match the version your deployment actually runs
— check `perl -v` before reaching for 5.38/5.40 features.

## Start every file the same way

```perl
use v5.36;   # strict + warnings + signatures + say

sub greet($name, $punct = '!') {
    say "Hello, $name$punct";
}
```

Signatures give arity checking and defaults for free; slurpy parameters
(`sub log_msg($level, @details)`) handle variadic cases. Manual
`my ($x) = @_;` unpacking in new code is a review comment waiting to happen.

## Read data structures fluently

Postfix dereferencing keeps chains readable left-to-right:

```perl
my @roles = $data->{users}[0]{roles}->@*;
my %first = $data->{users}[0]->%*;
my @pair  = $config->{options}->@[0, 1];   # slice
```

Remember context: `my $n = @items;` counts, `my @c = @items;` copies — say
`scalar @items` when you mean the count in a larger expression. Deep hash
access through missing levels yields `undef` rather than dying, which is
convenient and occasionally a silent bug; check definedness where absence
matters. Type-check objects with the infix operator: `if ($obj isa 'My::Class')`.

## Errors: pick one mechanism per codebase

- `eval { ... }; if ($@) { ... }` — fine for small scopes; localize `$@`
  handling immediately, it is global and fragile.
- Try::Tiny — reliable `try/catch` on any supported Perl; the pragmatic
  default for 5.36–5.38.
- Native `try/catch` — 5.40+; use it when the floor version allows.

Die with messages that name the operation and input (without secrets), and
let callers decide policy. Returning `undef` for both "not found" and "error"
forces every caller to guess.

## Objects: Moo by default

Blessed hashrefs with hand-written accessors validate nothing. Moo gives
typed attributes and roles at low cost; reach for Moose only when you need
its metaprotocol, and for the experimental native `class` feature (5.38+)
only where the version floor and team familiarity allow.

```perl
package Shop::Customer;
use v5.36;
use Moo;
use Types::Standard qw(Str ArrayRef);
use namespace::autoclean;

has name  => (is => 'ro', isa => Str, required => 1);
has roles => (is => 'ro', isa => ArrayRef[Str], default => sub { [] });

sub is_admin($self) { grep { $_ eq 'admin' } $self->roles->@* }
1;
```

Roles (`Moo::Role` with `requires`) compose behavior — serialization,
logging — without inheritance trees. Defaults that are references must be
coderefs (`sub { [] }`), or every instance shares one array.

## Regexes people can maintain

Named captures and `/x` for anything non-trivial; precompile with `qr//`
outside loops:

```perl
my $log_re = qr{
    ^ (?<ts> \d{4}-\d{2}-\d{2} \s \d{2}:\d{2}:\d{2} )
    \s+ \[ (?<level> \w+ ) \] \s+ (?<msg> .+ ) $
}x;
say $+{level} if $line =~ $log_re;
```

Positional `$1..$9` across a long pattern is how refactors break parsing.
(For hostile-input regex safety, see perl-security.)

## Files and paths

Three-argument open with lexical handle and explicit encoding, or Path::Tiny
for everyday work; `autodie` removes repetitive `or die`:

```perl
use autodie;
use Path::Tiny;
my $text = path('config', 'app.json')->slurp_utf8;
path('out.txt')->spew_utf8($text);
```

Two-argument open is never acceptable in new code — it interprets the
filename as a command/mode string (see perl-security).

## Project shape and tooling

```text
lib/MyApp/…        modules, one package per file, ending in 1;
bin/myapp          thin entry point; logic lives in lib/
t/                 tests (see perl-testing)
cpanfile           pinned-ish dependencies; test deps in `on test`
.perltidyrc        formatting (indent, line length) — run it, don't debate it
.perlcriticrc      lint severity/theme the team agreed on
```

Export sparingly: `@EXPORT_OK` with `use Exporter 'import'`, never default
exports that pollute callers. Load modules dynamically only through safe
mechanisms (Module::Runtime), never string `eval "require $m"`.

## Legacy → modern, at a glance

| Legacy | Modern |
|---|---|
| `use strict; use warnings;` + feature flags | `use v5.36;` |
| `my ($x,$y) = @_;` | `sub f($x, $y)` |
| `@{ $ref }` / `%{ $ref }` | `$ref->@*` / `$ref->%*` |
| `open FH, "< $file"` | `open my $fh, '<:encoding(UTF-8)', $file` |
| blessed hashref | Moo class with types |
| `$1, $2` in long patterns | `$+{name}` |
| `blessed($o) && $o->isa('X')` | `$o isa 'X'` |
| `new Foo(...)` indirect syntax | `Foo->new(...)` |
| `no strict 'refs'` symbol tricks | a hash |
| mutable `our $CONFIG` globals | constants or object attributes |

## Pitfalls

- Assuming the newest feature exists on the production Perl; pin the floor
  in the cpanfile and CI matrix.
- Shared reference defaults in Moo attributes.
- `$_` chains of map/grep nobody can debug — break them into named steps.
- String eval for loading or dispatch.
- Modernizing syntax while leaving the architecture untouched, then calling
  it a refactor.

## Verification gate

Code compiles under `perl -c` with warnings clean, perltidy/perlcritic pass
at the project's settings, tests green (perl-testing), and no legacy idiom
from the table remains in touched files without a stated reason.

## Deep-dive references

- `references/cookbook-and-tooling.md`
