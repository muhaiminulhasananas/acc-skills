# gateguard — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## GateGuard — Fact-Forcing Pre-Action Gate

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **GateGuard — Fact-Forcing Pre-Action Gate**, write the expected behaviour down first in terms of `PreToolUse`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## When to Activate

_Source area: `SKILL.md`._

Start **When to Activate** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Procedure**

1. Authorise the actor against the specific record, not just a role.
2. Encode output for its exact context (HTML, JS, URL, SQL, shell).
3. Log security-relevant decisions without logging secrets.
4. Identify the trust boundary and who can reach it.
5. Validate type, length, range and allow-list membership at entry.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Core Concept

_Source area: `SKILL.md`._

**Core Concept** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `DENY`, `FORCE`, `ALLOW`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `DENY` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `FORCE` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `ALLOW` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Evidence

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Evidence**, write the expected behaviour down first, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Procedure**

1. Identify the trust boundary and who can reach it.
2. Validate type, length, range and allow-list membership at entry.
3. Authorise the actor against the specific record, not just a role.
4. Encode output for its exact context (HTML, JS, URL, SQL, shell).
5. Log security-relevant decisions without logging secrets.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Gate Types

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Gate Types**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Validate type, length, range and allow-list membership at entry.
2. Authorise the actor against the specific record, not just a role.
3. Encode output for its exact context (HTML, JS, URL, SQL, shell).
4. Log security-relevant decisions without logging secrets.
5. Identify the trust boundary and who can reach it.
6. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Edit / MultiEdit Gate (first edit per file)

_Source area: `SKILL.md`._

**Edit / MultiEdit Gate (first edit per file)** is where this skill earns its keep: treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. The identifiers that pin it down are `file_path`, `notebook_path`, `MultiEdit`, `NotebookEdit`. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `file_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `notebook_path` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MultiEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NotebookEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Write Gate (first new file creation)

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Write Gate (first new file creation)**, write the expected behaviour down first in terms of `file_path`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

## Questions fit the change

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Questions fit the change**, the concrete surface is `old_string`, `new_string`, `content`, `export`, `exports`, `public`, `declare`, `.d.ts`.

**Key specifics to preserve**

- `old_string` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `new_string` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `content` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `export` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `exports` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `public` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `declare` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.d.ts` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `def` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `class` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Questions by target class

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. For **Questions by target class**, write the expected behaviour down first in terms of `SKILL.md`, `CLAUDE_PROJECT_DIR`, `cwd`, `~/work/tests/`, `.claude/worktrees/<name>/`, `<root>/.claude/worktrees/<name>/.git`, `.claude`, `::$`, then implement to that note. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log).

**Key specifics to preserve**

- `SKILL.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE_PROJECT_DIR` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `cwd` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `~/work/tests/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.claude/worktrees/<name>/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `<root>/.claude/worktrees/<name>/.git` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `.claude` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `::$` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `:stream` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `CLAUDE.md.` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Destructive Bash Gate (every destructive command)

_Source area: `SKILL.md`._

Start **Destructive Bash Gate (every destructive command)** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `rm -rf`, `git reset --hard`, `git push --force`, `drop table`, `drop database`, `drop schema`, `alter table ... drop column`, `--hard` must keep their documented meaning.

**Key specifics to preserve**

- `rm -rf` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git reset --hard` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git push --force` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `drop table` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `drop database` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `drop schema` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `alter table ... drop column` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--hard` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `--force` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git reset` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Routine Bash Gate (once per session)

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Routine Bash Gate (once per session)**, the concrete surface is `or`, `segment is`, `tail`, `wc`, `grep`, `rg`, `find`, `fd`.

**Key specifics to preserve**

- `or` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `segment is` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tail` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `wc` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `grep` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rg` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `find` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fd` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `tree` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `git status` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Parallel Batches and Partial Application

_Source area: `SKILL.md`._

Start **Parallel Batches and Partial Application** from the contract, not from habit. Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Concretely, `tool_use_id`, `batch-deny`, `MultiEdit`, `NotebookEdit` must keep their documented meaning.

**Key specifics to preserve**

- `tool_use_id` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `batch-deny` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MultiEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NotebookEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## What Counts as Already Done

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **What Counts as Already Done**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Order of checks

_Source area: `SKILL.md`._

Treat every input as hostile until a boundary validates it, and grant the narrowest authority that lets the feature work. Defence in depth matters: one missed check should be caught by the next layer (validation, authorisation, encoding, headers, audit log). Applied to **Order of checks**, the concrete surface is `GATEGUARD_EXEMPT_GLOBS`, `src/auth/**`, `GATEGUARD_FACT_FORCE_MAX_DENIALS`, `fact_force_denials`, `NotebookEdit`, `MultiEdit`.

**Key specifics to preserve**

- `GATEGUARD_EXEMPT_GLOBS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `src/auth/**` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `GATEGUARD_FACT_FORCE_MAX_DENIALS` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `fact_force_denials` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `NotebookEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `MultiEdit` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
