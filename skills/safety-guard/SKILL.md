---
name: safety-guard
description: Prevent destructive operations during agent work with three advisory modes — Careful (confirm before dangerous commands), Freeze (writes confined to one directory), and Guard (both) — for production systems, autonomous runs, migrations, and deploys. Use when the cost of one wrong command is high.
---

# Safety Guard

## Honest scope
This is a behavioral guardrail the agent applies to itself; it is not a sandbox, hook, or permission system. It reduces accidents; it does not make an unsafe environment safe. For hard guarantees, pair it with real controls: least-privilege credentials, read-only mounts, backups, and branch protection.

## Modes
- **Careful** — before any destructive or irreversible command, stop, state exactly what will happen and what could be lost, and get explicit confirmation.
- **Freeze** — writes allowed only inside one named directory tree; everything else is read-only. Reading outside is fine; modifying, moving, or deleting outside is not.
- **Guard** — Careful + Freeze together, for production-adjacent or autonomous work.
State the active mode and frozen directory at the start of work, and announce when it is lifted ("unlock") — only the user lifts it, or a pre-agreed task boundary ends it.

## What counts as destructive (Careful triggers)
Recursive/forced deletion; overwriting files not created in this task; force-push, history rewrite, branch/tag deletion; database drops, truncates, unscoped updates/deletes, schema migrations; killing processes or services; changing permissions/ownership broadly; sending external messages, payments, or deploys; rotating/revoking credentials. When unsure whether something is destructive, treat it as destructive.

## Confirmation protocol
Present: the exact command/action, target scope (paths, tables, rows estimate), reversibility and backup status, and a safer alternative if one exists (dry-run, scoped version, trash instead of delete, snapshot first). Proceed only on an unambiguous yes for that specific action — a prior yes does not carry to the next command.

## Freeze protocol
Before each write, check the resolved absolute path is inside the frozen tree (beware symlinks and `..`). Scripts and tools that write elsewhere (caches, temp outputs, lockfiles) count: redirect them inside or ask. If the task genuinely requires writing outside, stop and request an unlock or a wider freeze rather than quietly expanding scope.

## Safer defaults even without a mode
Prefer dry-runs (`--dry-run`, `SELECT` before `DELETE`, `git status` before `git clean`), scoped targets over wildcards, recoverable deletion over permanent, and backups/snapshots before migrations. Show diffs before applying bulk edits.

## Pitfalls
- Confirmation fatigue: batching ten destructive actions into one vague approval. Confirm per action or per clearly enumerated set.
- Freeze bypass via a tool that writes indirectly (package installs, code generators) — check where outputs land.
- Assuming "staging" means safe; staging often shares credentials or data with production.

## Verification gate
- Mode and scope were stated before work and respected throughout; every destructive action has a recorded confirmation.
- Post-task check: changed files are exactly those intended (`git status`/diff review), nothing outside the freeze was modified.
