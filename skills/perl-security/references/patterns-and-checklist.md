# Perl security patterns in detail

Activate for: user input in Perl, web apps (CGI, Mojolicious, Dancer2,
Catalyst), security review, file operations with user-supplied paths,
executing system commands, DBI queries. Order of work: taint-aware input
boundaries first, then validate/untaint, constrain filesystem and process
execution, parameterise every DBI query, encode output per context.

## Taint mode

`-T` tracks data from outside the program (ARGV, ENV, STDIN, query string)
and blocks its use in unsafe operations until explicitly validated.

```perl
#!/usr/bin/perl -T
use v5.36;
my $input = $ARGV[0];              # tainted
my $form  = <STDIN>;               # tainted
$ENV{PATH} = '/usr/local/bin:/usr/bin:/bin';   # sanitise early (required)
delete @ENV{qw(IFS CDPATH ENV BASH_ENV)};
```

Untaint only through a specific anchored capture; the captured `$1` is
untainted, everything else stays tainted:

```perl
sub untaint_username($input) {
    return $1 if $input =~ /^([a-zA-Z0-9_]{3,30})$/;
    die "Invalid username: 3-30 alphanumeric/underscore\n";
}
sub untaint_filename($input) {
    return $1 if $input =~ m{^([a-zA-Z0-9._-]+)$};
    die "Invalid filename\n";
}
# Pointless and dangerous: /^(.*)$/s accepts anything.
```

Note: taint mode must be on the interpreter invocation/shebang — enabling it
"in code" after startup does nothing. Frameworks under PSGI may not run with
`-T`; then the validation discipline below carries the whole load.

## Input validation: allowlists and limits

```perl
sub validate_sort_field($field) {
    my %allowed = map { $_ => 1 } qw(name email created_at updated_at);
    die "Invalid sort field\n" unless $allowed{$field};
    return $field;
}
sub validate_email($email) {   # shape check, not deliverability proof
    return $1 if $email =~ /^([a-zA-Z0-9._%+-]+\@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})$/;
    die "Invalid email address\n";
}
sub validate_integer($input) {
    return $1 + 0 if $input =~ /^(-?\d{1,10})$/;
    die "Invalid integer\n";
}
sub validate_comment($text) {
    die "Comment is required\n"         unless length($text) > 0;
    die "Comment exceeds 10000 chars\n" if length($text) > 10_000;
    return $text;
}
```

Blocklists (`die if /[<>"';&|]/`) are always incomplete — encodings and
contexts multiply faster than the list. Length limits belong on every
free-text field, before regexes run on it.

## Regex safety (ReDoS)

Nested quantifiers over overlapping classes backtrack catastrophically:
`^(a+)+$`, `^([a-zA-Z]+)*$`, `^(.*?,){10,}$`. Rewrite flat (`^a+$`,
`^[a-zA-Z]+$`), or use possessive quantifiers (`^[a-zA-Z]++$`, 5.10+) /
atomic groups (`^(?>a+)$`). For genuinely untrusted patterns, enforce a
timeout:

```perl
use POSIX qw(alarm);
sub safe_match($string, $pattern, $timeout = 2) {
    my $matched;
    eval {
        local $SIG{ALRM} = sub { die "Regex timeout\n" };
        alarm($timeout);
        $matched = $string =~ $pattern;
        alarm(0);
    };
    alarm(0);
    die $@ if $@;
    return $matched;
}
```

Test suspect patterns with near-miss inputs (long run of `a`s plus one `b`)
and time them; anchor validation patterns at both ends.

## Files: three-arg open, containment, atomicity

```perl
sub read_file($path) {
    open my $fh, '<:encoding(UTF-8)', $path or die "Cannot open '$path': $!\n";
    local $/;
    my $content = <$fh>;
    close $fh;
    return $content;
}
# Two-arg open with user data is command injection: "|rm -rf /" runs.
```

TOCTOU + traversal:

```perl
use Fcntl qw(:DEFAULT :flock);
use File::Spec;
use Cwd qw(realpath);

sub create_file_safe($path) {   # atomic, fails if it already exists
    sysopen(my $fh, $path, O_WRONLY | O_CREAT | O_EXCL, 0600)
        or die "Cannot create '$path': $!\n";
    return $fh;
}
sub safe_path($base_dir, $user_path) {
    my $real = realpath(File::Spec->catfile($base_dir, $user_path))
        // die "Path does not exist\n";
    my $base_real = realpath($base_dir) // die "Base dir does not exist\n";
    die "Path traversal blocked\n" unless $real =~ /^\Q$base_real\E(?:\/|\z)/;
    return $real;
}
```

The `(?:\/|\z)` matters: without it `/srv/files-evil` passes a `/srv/files`
prefix check. `realpath` resolves symlinks, so a symlink inside the base
pointing out is caught — but only if you check the resolved path, as here.
Use `File::Temp` (`tempfile(UNLINK => 1)`) for temp files and
`flock(LOCK_EX)` against races. Edge: `realpath` on a not-yet-existing
upload target returns undef — validate the parent directory instead, then
join a validated basename.

## Processes: list form, no shell

```perl
sub run_command(@cmd) {
    system(@cmd) == 0 or die "Command failed: @cmd\n";
}
run_command('grep', '-r', $user_pattern, '/var/log/app/');

use IPC::Run3;   # Capture::Tiny is the other safe capture option
sub capture_output(@cmd) {
    my ($stdout, $stderr);
    run3(\@cmd, \undef, \$stdout, \$stderr);
    die "Command failed (exit $?): $stderr\n" if $?;
    return $stdout;
}
# Never: system("grep -r '$pattern' …") or `ls $user_dir` — shell injection.
```

List form still needs argument hygiene: a user value starting with `-` can
become a flag (`--output=/etc/…`); insert `--` where the tool supports it or
validate the shape first. Check exit status including signal death
(`$? & 127`), not just non-zero.

## Databases: placeholders for values, allowlists for identifiers

```perl
my $dbh = DBI->connect($dsn, $user, $pass,
    { RaiseError => 1, PrintError => 0, AutoCommit => 1 });

my $sth = $dbh->prepare('SELECT * FROM users WHERE email = ?');
$sth->execute($email);
my $user = $sth->fetchrow_hashref;

$sth = $dbh->prepare(
  'SELECT * FROM users WHERE name LIKE ? AND status = ? ORDER BY name');
$sth->execute("%$name%", $status);
```

Placeholders can't bind column names/directions — allowlist those:

```perl
my %cols = map { $_ => 1 } qw(name email created_at);
my %dirs = map { $_ => 1 } qw(ASC DESC);
die "Invalid column\n"    unless $cols{$column};
die "Invalid direction\n" unless $dirs{uc $direction};
$dbh->prepare("SELECT * FROM users ORDER BY $column $direction");
```

LIKE patterns: escape `%`/`_` in user input if literal matching is intended,
else users wildcard-search beyond their permissions. DBIx::Class generates
parameterised queries (`search({ status => 'active', email => { -like =>
'%@example.com' } }, { order_by => { -asc => 'name' }, rows => 50 })`) —
but raw SQL fragments passed through it lose that protection.

## Web layer

Encode per context: `HTML::Entities::encode_entities` for HTML,
`URI::Escape::uri_escape_utf8` for URLs, `JSON::MaybeXS::encode_json` for
JSON. Mojolicious `<%= %>` auto-escapes, `<%== %>` is raw (trusted content
only); Template Toolkit needs explicit `[% x | html %]`. Raw interpolation
into HTML is XSS, full stop.

CSRF: prefer framework built-ins (Mojolicious/Dancer2/Catalyst). Hand-rolled:
32 random bytes, base64url, constant-time comparison on verify, required on
every state-changing request:

```perl
use Crypt::URandom qw(urandom);
use MIME::Base64 qw(encode_base64url);
sub generate_csrf_token() { encode_base64url(urandom(32)) }
```

Sessions/headers (Mojolicious shape): long random rotated secret;
`sessions->secure(1)` (HTTPS only), `samesite('Lax')`, HttpOnly cookies;
response headers `X-Content-Type-Options: nosniff`,
`X-Frame-Options: DENY`, `Content-Security-Policy: default-src 'self'`,
`Strict-Transport-Security: max-age=31536000; includeSubDomains` (via an
`after_dispatch` hook). Unvalidated redirects (`redirect($user_url)`) are
open-redirect phishing aids — allowlist destinations.

## Dependencies and tooling

Pin versions in `cpanfile` (`requires 'DBI', '== 1.643';`), prefer maintained
modules (check MetaCPAN recency), minimise dependency count — each is attack
surface. perlcritic security profile:

```ini
# .perlcriticrc
severity = 3
theme = security + core
[InputOutput::RequireCheckedSyscalls]
functions = :builtins
severity = 4
[BuiltinFunctions::ProhibitStringyEval]
severity = 5
[InputOutput::ProhibitBacktickOperators]
severity = 4
[InputOutput::ProhibitTwoArgOpen]
severity = 5
[InputOutput::ProhibitBarewordFileHandles]
severity = 5
```

```bash
perlcritic --severity 3 --theme security lib/MyApp/Handler.pm
perlcritic --severity 3 --theme security lib/
perlcritic --severity 4 --theme security --quiet lib/ || exit 1   # CI gate
```

## Checklist and anti-patterns

Verify: `-T` on CGI/web scripts · allowlists + length limits · three-arg
open + traversal checks · list-form system · DBI placeholders · output
encoding/auto-escape · CSRF on state changes · Secure/HttpOnly/SameSite
cookies · CSP/frame/HSTS headers · pinned, audited deps · anchored,
non-nested regexes · error messages leak no stack traces or paths.

Critical anti-patterns: two-arg open on user data · string-form `system` ·
SQL interpolation (`DELETE … WHERE id = $id`) · string `eval` on user input
(RCE) · trusting `$ENV` unsanitised then shelling out with it · lazy untaint
`/(.*)/s` · raw user data in HTML · unvalidated redirects. Defence in depth:
taint + validation + parameterisation + encoding, never one layer alone.
Verify fixes with hostile inputs per boundary (traversal `../`, quote
breakout, flag injection, near-miss regex) — a fix untested against the
attack is a hypothesis.
