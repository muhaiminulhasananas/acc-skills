---
name: perl-security
description: Secure Perl development and review — taint mode and allowlist validation, ReDoS-safe regexes, safe file handling and path traversal defense, list-form process execution, DBI placeholders and identifier allowlists, XSS/CSRF/session hardening, dependency pinning, and perlcritic security policies. Use when Perl code handles user input, files, shell commands, databases, or the web.
---

# Perl security: validate at the boundary, encode at the exit

Perl gives you sharp tools — two-arg open, string-form `system`, string eval,
interpolated SQL all "work" right up until hostile input arrives. The
discipline is uniform: treat everything from outside as tainted, validate
against an allowlist before use, and encode for the specific context on the
way out.

## Taint mode as a tripwire

For CGI/web-facing and setuid-ish scripts, run with `-T`. External data
(`@ARGV`, `%ENV`, STDIN, form input) is marked tainted and cannot reach
dangerous operations until validated. Set up the environment immediately:

```perl
#!/usr/bin/perl -T
use v5.36;
$ENV{PATH} = '/usr/local/bin:/usr/bin:/bin';
delete @ENV{qw(IFS CDPATH ENV BASH_ENV)};
```

Untaint only through a specific anchored pattern that captures exactly what
is allowed:

```perl
sub untaint_username($input) {
    return $1 if $input =~ /\A([A-Za-z0-9_]{3,30})\z/;
    die "invalid username\n";
}
```

`/^(.*)$/s` "untainting" is fraud — it accepts everything and silences the
very check that was protecting you. Flag it in review on sight. Taint mode is
a safety net, not a substitute for the validation below; plenty of Perl runs
without it and must be safe anyway.

## Input validation: allowlists and limits

Define what is permitted, not what is forbidden — blocklists miss encodings
and novel metacharacters. Validate type, shape, and length for every field
(sort columns, enum values, integers, emails), and reject rather than
sanitize-and-continue where the value drives behavior. Cap sizes early;
unbounded input is a denial-of-service invitation before it is anything else.

## Regex safety

Nested quantifiers over overlapping classes (`^(a+)+$`) backtrack
catastrophically on near-miss input. Rewrite without nesting, use possessive
quantifiers (`[A-Za-z]++`) or atomic groups where appropriate, anchor
validation patterns with `\A`/`\z`, and never compile a user-supplied pattern
without length limits and a timeout strategy. Test validators against
adversarial near-miss strings, not just valid/invalid examples.

## Files: three-arg open, contained paths, atomic creation

```perl
open my $fh, '<:encoding(UTF-8)', $path or die "open failed: $!";
```

Two-arg open with user data can execute commands (`|cmd`); there is no safe
version of it. For user-influenced paths, resolve the real path and require
it to stay under the intended base directory (compare with a trailing
separator so `/srv/data-evil` does not pass for `/srv/data`). Create files
atomically with `sysopen(..., O_CREAT|O_EXCL, 0600)` where races matter, use
File::Temp for temporaries, and lock (`flock`) around read-modify-write.
Beware symlinks inside the base pointing out of it — realpath resolution
before the containment check is what catches those.

## Processes: list form, no shell

```perl
system('grep', '-r', '--', $pattern, '/var/log/app') == 0
    or die "grep failed";
```

List-form `system`/`exec` bypasses the shell entirely. String-form system,
backticks with interpolation, and piped opens built from user data are shell
injection. Capture output with IPC::Run3 or Capture::Tiny in list form, check
exit status, and pass `--` before user values that could be read as options.
The same option-injection care applies to any external tool invocation.

## Databases: placeholders for values, allowlists for identifiers

```perl
my $sth = $dbh->prepare('SELECT * FROM users WHERE email = ?');
$sth->execute($email);
```

Every value goes through a placeholder — including `LIKE` patterns (bind
`"%$name%"` as a value; escape `%`/`_` in the user part if literal matching
is intended). Placeholders cannot bind table/column names or sort direction,
so those come from a fixed allowlist map, never from input text. ORMs like
DBIx::Class generate bound queries, but raw SQL fragments passed into them
reopen the hole — review those specifically. Connect with `RaiseError => 1`,
`PrintError => 0`, and credentials from the environment/secret store, not
source.

## Web layer

- **XSS:** encode for context — HTML entities for HTML, URI escaping for
  URLs, a JSON encoder for JSON. Prefer template auto-escaping
  (Mojolicious `<%= %>`, Template Toolkit `| html`) and treat raw-output
  syntax as a code-review event requiring justification.
- **CSRF:** use the framework's token mechanism on every state-changing
  request; if hand-rolling, tokens come from a CSPRNG (Crypt::URandom, 32
  bytes, base64url) and are compared in constant time.
- **Sessions/cookies:** Secure, HttpOnly, SameSite; rotate session ids on
  privilege change; long random app secrets, rotated.
- **Headers:** CSP (`default-src 'self'` as a starting point),
  `X-Content-Type-Options: nosniff`, frame protection, HSTS on HTTPS sites.
- **Redirects:** only to allowlisted/local targets; user-supplied redirect
  URLs are phishing infrastructure.
- **Errors:** generic messages to users; detail (paths, SQL, stack) to logs
  only.

## Dependencies and tooling

Pin versions in the cpanfile, prefer maintained modules (check release
recency), and keep the dependency count deliberate — each CPAN module is code
you now trust. Enforce the mechanical rules with perlcritic's security theme
in CI: prohibit two-arg open, stringy eval, and backticks; require checked
syscalls and lexical filehandles.

## Review checklist

Taint/validation at every input boundary · allowlists, not blocklists ·
length caps · ReDoS-checked patterns · three-arg open + path containment ·
list-form exec with `--` · placeholders everywhere, identifier allowlists ·
context-encoded output · CSRF + session flags + headers · no secrets in
source/logs/errors · pinned, maintained dependencies.

## Pitfalls

- Lazy untainting, blocklist validation, "internal only" as a security model.
- Validating on create but not on update/import paths.
- Encoding for HTML and reusing the value in a JS or URL context.
- Trusting `%ENV` values (upload dirs, paths) without sanitizing.
- Logging the very secrets/PII the code was careful not to leak.

## Verification gate

Adversarial tests pass: injection strings in SQL/shell/path contexts are
inert, near-miss regex inputs return promptly, traversal attempts are
refused, raw-output template uses are justified, and perlcritic security
policies pass in CI.

## Reference

Detailed patterns, worked examples, and edge cases: [references/patterns-and-checklist.md](references/patterns-and-checklist.md).
