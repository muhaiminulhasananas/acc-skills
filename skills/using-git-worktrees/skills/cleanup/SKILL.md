---
name: cleanup
description: "Use when work in a worktree is finished: verify tests, hand off the merge or pull request, remove the worktree, prune stale registrations, and handle locked or dirty worktrees without losing uncommitted work."
---

# Cleanup (Using Git Worktrees, Phase 4)

Your job: close a worktree down cleanly — verify first, integrate second,
remove last. Removal is the last step, never the first, and a refused
removal is a signal, not an obstacle to force past.

## What you receive

The worktree path and branch, whether its work is merged / PR-opened /
abandoned, and the parallel-work phase's return.

## Steps

### 1. Verify before anything is removed

Inside the worktree, in order:

1. `git status --porcelain` — list every uncommitted change.
2. `git log --oneline -5` — confirm the commits that exist.
3. Run the project's test suite one last time; record pass/fail.
4. Confirm the branch is pushed (fast-forward only) or the work is merged.

If tests fail here, stop — do not remove the worktree. Report the failures.

### 2. Decide the integration — present options, do not assume

- **Merge into the base branch** (local merge or PR — use the `create-pr`
  skill for a PR, `git-pushing` rules for the push). Merging and pushing
  need the user's go-ahead, like any outward action.
- **Keep the branch, remove the worktree** — the work stays as a branch
  (`git worktree remove <path>` keeps the branch). Use this when the user
  wants to review later.
- **Abandon the work** — only with the user's explicit say-so. Uncommitted
  work is committed or stashed first, or it is lost.

Never merge on your own initiative, and never delete a branch the user has
not agreed to drop.

### 3. Remove the worktree

```bash
# Normal removal (refused if dirty or locked — that is by design)
git worktree remove <path>

# Prune stale registrations (directories deleted outside git)
git worktree prune

# Verify: the worktree must be gone from the list
git worktree list
```

- `git worktree remove` never deletes the branch. Delete the branch
  separately, only after the work is merged:
  `git branch -d <branch>` (safe delete — refuses if unmerged;
  `-D` only with explicit user approval).

### 4. Handle refused removals — never force on your own initiative

| Refusal | What it means | What to do |
|---|---|---|
| `contains modified or untracked files` (exit 128) | Uncommitted work exists nowhere else | Commit it, stash it, or ask the user. Never `--force` it away yourself. |
| `cannot remove a locked working tree` (exit 128) | The worktree is locked against removal | `git worktree unlock <path>`, then remove — only if the lock's reason is resolved. Never `remove -f -f` to override a lock you did not set. |
| Worktree directory already deleted manually | Stale registration | `git worktree prune` (or `git worktree repair` if paths moved) |

A `--force` removal is allowed only when the user has explicitly confirmed
the uncommitted work may be discarded, or when you have verified (by
`git status` and `git stash list`) that nothing of value remains. Say which
one it was in the return.

### 5. Repair, don't recreate, after a manual move

If a worktree directory was moved outside git (e.g. renamed in the file
manager), run `git worktree repair` instead of deleting and recreating it —
repair re-links the registration to the new path. If the directory is gone
entirely, `git worktree prune` drops the stale entry.

## Return contract

Return exactly this, nothing else:

- **worktree:** absolute path (now removed, or still present + why)
- **branch:** branch name + kept / merged / deleted
- **integration:** merged / PR opened (link) / branch kept / abandoned (with whose approval)
- **final-tests:** pass/fail counts from step 1
- **uncommitted-work:** none / committed (hash) / stashed (name) / discarded (whose approval)
- **prune:** ran + result, or not needed
- **remaining-worktrees:** the full `git worktree list` output after cleanup

## Rules that never bend

- Verify tests before removing. Never remove a worktree with failing tests
  you have not reported.
- Never `--force`-remove a worktree on your own initiative.
- Never delete a branch until its work is merged or the user approved the drop.
- Never claim cleanup is done unless `git worktree list` shows the worktree gone.
