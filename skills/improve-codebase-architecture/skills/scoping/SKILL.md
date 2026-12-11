---
name: improve-codebase-architecture-scoping
description: Phase 1 of improve-codebase-architecture — decide where to look before looking: the user's direction, or the git hot spots, plus the domain glossary and ADRs for the area.
---

# Scoping (Improve Codebase Architecture, Phase 1)

Decide *where* to look before you look. Deepening a module pays off by making future changes to it easier, so the scan must weight the parts of the codebase that actually change.

## Inputs

- The task, in the user's own words — a named module, subsystem, pain point, or spec to build against, if any.
- The repo path (default: the current working directory).

## Steps

1. **User direction wins.** If the user named a direction (a module, a subsystem, a pain point, a spec for a coming build), take it. Skip the inference below and go to step 3 with that scope.
2. **Otherwise, find the hot spots.** Run `git log --oneline` over a good stretch of history (last ~100 commits, or `--since="3 months ago"` on a busy repo) and count which files and directories keep coming up. Rank the paths by change frequency. If the changes are scattered with no clear hot spot, widen the net to the whole repo and say so.
3. **Read the domain language first.** Read `GLOSSARY.md` at the repo root if it exists (create nothing yet), and any ADRs in `docs/adr/` that touch the scoped area. Note the domain nouns — candidates must use them — and the decisions this run must not re-litigate without cause.
4. **Record the scope.** Name the directories/files in scope, the hot-spot evidence (commit counts per path), and any ADRs that constrain the area.

## Return contract

Return to the coordinator, in a few lines:

- `scope:` the directories/files to scan, and why (user direction, or hot-spot counts).
- `hot_spots:` path → approximate commit count, top 5–10.
- `glossary:` the domain nouns that matter for this scope (or "none found").
- `adrs:` the ADRs touching the scope, one line each (or "none found").

## Rules

- YAGNI: never scan the whole repo when the hot spots point somewhere — unless the changes really are scattered.
- Never re-litigate an ADR at this phase. Note it; analysis decides whether the friction warrants reopening it.
- If the repo has no git history (no `.git`, or too few commits), say so and fall back to the largest / most-imported modules as the scope.
