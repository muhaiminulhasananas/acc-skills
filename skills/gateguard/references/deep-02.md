# gateguard — detailed reference 2

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Sensitive targets

_Source area: `SKILL.md`._

**Sensitive targets** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `.env`, `.netrc`, `.pgpass`, `.env.`, `.pem`, `.key`, `.p12`, `.pfx`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `.env` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.netrc` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.pgpass` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.env.` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.pem` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.key` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.p12` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.pfx` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `id_rsa` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `id_ed25519` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Hard-linked targets

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Hard-linked targets**, write the expected behaviour down first in terms of `nlink > 1`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `nlink > 1` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Prior-search credit

_Source area: `SKILL.md`._

Start **Prior-search credit** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `additionalContext`, `Glob`, `Grep`, `LS`, `rg`, `grep`, `egrep`, `fgrep` must keep their documented meaning.

**Key specifics to preserve**

- `additionalContext` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `Glob` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `Grep` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `LS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rg` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `grep` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `egrep` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fgrep` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git grep` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git ls-files` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Comment and whitespace-only edits

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Comment and whitespace-only edits**, write the expected behaviour down first in terms of `code`, `test`, `prose`, `<file>`, `trivial_allows`, `//`, `/* */`, `and`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `code` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `prose` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `<file>` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `trivial_allows` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `//` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `/* */` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `and` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `(PowerShell), or` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `::` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Same-turn sibling creation collapse

_Source area: `SKILL.md`._

**Same-turn sibling creation collapse** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `code`, `test`, `prose`, `config`, `instruction`, `.claude`, `.github`, `.git`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `code` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `prose` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `config` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `instruction` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.claude` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.github` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.husky` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.devcontainer` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Canonical path keys

_Source area: `SKILL.md`._

Start **Canonical path keys** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `file_path`, `cwd`, `CLAUDE_PROJECT_DIR`, `a.py`, `./a.py`, `GATEGUARD_EXEMPT_GLOBS` must keep their documented meaning.

## In-session counters

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **In-session counters**, the concrete surface is `GATEGUARD_STATE_DIR`, `dir_gates`, `fact_force_credited`, `denials_by_class`, `code`, `prose`, `test`, `credited_by_class`.

**Key specifics to preserve**

- `GATEGUARD_STATE_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `dir_gates` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fact_force_credited` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `denials_by_class` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `code` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `prose` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `test` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `credited_by_class` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `sibling_allows` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cap_allows` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Compatibility and limits

_Source area: `SKILL.md`._

**Compatibility and limits** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `GATEGUARD_FACT_FORCE_MAX_DENIALS`, `GATEGUARD_METRICS`, `permissionDecision: "allow"`, `NotebookEdit`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `GATEGUARD_FACT_FORCE_MAX_DENIALS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GATEGUARD_METRICS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `permissionDecision: "allow"` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NotebookEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Quick Start

_Source area: `SKILL.md`._

Start **Quick Start** from the contract, not from habit. Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Option A: Use the ECC hook (zero install)

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Option A: Use the ECC hook (zero install)**, write the expected behaviour down first in terms of `scripts/hooks/gateguard-fact-force.js`, `ECC_GATEGUARD=off`, `ECC_DISABLED_HOOKS`, `GATEGUARD_FACT_FORCE_FULL_DENIALS`, `GATEGUARD_FACT_FORCE_MAX_DENIALS`, `GATEGUARD_DISABLED=1`, `GATEGUARD_BASH_ROUTINE_DISABLED`, `rm -rf`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Option B: Full package with config

_Source area: `SKILL.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. Keep secrets out of the repository and document every variable beside a safe placeholder. Applied to **Option B: Full package with config**, the concrete surface is `.gateguard.yml`, `GATEGUARD_*`, `GATEGUARD_`.

**Key specifics to preserve**

- `.gateguard.yml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GATEGUARD_*` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GATEGUARD_` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Anti-Patterns

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Anti-Patterns**, write the expected behaviour down first in terms of `%Y/%m/%d %H:%M`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `%Y/%m/%d %H:%M` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Best Practices

_Source area: `SKILL.md`._

Start **Best Practices** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `GATEGUARD_EXEMPT_GLOBS`, `.venv/**,node_modules/**,**/node_modules/**`, `.gateguard.yml`, `.git/**`, `.git/`, `.git/config`, `node_modules` must keep their documented meaning.

**Key specifics to preserve**

- `GATEGUARD_EXEMPT_GLOBS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.venv/**,node_modules/**,**/node_modules/**` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.gateguard.yml` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.git/**` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.git/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.git/config` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `node_modules` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Related Skills

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Related Skills**, the concrete surface is `safety-guard`, `code-reviewer`, `GateGuard`.

**Key specifics to preserve**

- `safety-guard` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `code-reviewer` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GateGuard` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
