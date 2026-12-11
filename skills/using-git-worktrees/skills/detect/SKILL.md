---
name: detect
description: "Use when starting a using-git-worktrees run, before creating anything: check whether the current directory is already a worktree, whether a worktree already exists for the target branch, and whether the directory is a git repository at all. Returns reuse, create, or stop."
---

# Detect (Using Git Worktrees, Phase 1)

Your job: find out whether isolation already exists, before anything is
created. You create nothing. You return a verdict the orchestrator acts on.

## What you receive

The task (feature / bug fix / review), the target branch name if known, and
the repository path (default: current working directory).

## Steps

### 1. Confirm this is a git repository

```bash
git rev-parse --git-dir
```

- Fails → **STOP.** Not a git repository; worktrees are impossible. Return
  `verdict: stop`, reason `not-a-repo`, and say so in plain language.
- Succeeds → continue.

### 2. Check whether you are already inside a linked worktree

```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
BRANCH=$(git branch --show-current)
```

- `GIT_DIR != GIT_COMMON` → you are already in a linked worktree on
  `$BRANCH`. **Reuse it.** If `$BRANCH` is the target branch, return
  `verdict: reuse`, `path: <current directory>`. If it is a different
  branch, say so — the orchestrator must not create a second worktree for
  the same task inside this one.
- `GIT_DIR == GIT_COMMON` → normal checkout (usually `main`). Continue.
- Empty `$BRANCH` → detached HEAD. Note it; a detached checkout is not a
  branch worktree and cannot be pushed from.

### 3. Check for an existing worktree for the target branch

```bash
git worktree list --porcelain
```

- The target branch appears → **reuse it.** Return `verdict: reuse` with
  its absolute path. Creating a duplicate is refused by git (exit 128:
  `'feature/x' is already used by worktree at '...'`), so never try.
- A worktree is listed as `locked` → note it; it cannot be removed without
  unlocking, and it may be mid-work by another agent. Do not touch it.
- A worktree is listed as `detached` → it holds no branch; it is for
  read-only review, not for new work on a branch.

### 4. Check for a bare repository

```bash
git rev-parse --is-bare-repository
```

- `true` → a bare repo has no working tree to worktree *from* in the usual
  sense, but `git worktree add` still works from it. Note it in the return;
  creation must use absolute paths.

## Return contract

Return exactly this, nothing else:

- **verdict:** `reuse` | `create` | `stop`
- **path:** absolute path of the worktree to reuse, or empty when `create`/`stop`
- **branch:** current branch (or `detached HEAD @ <commit>`)
- **already-in-worktree:** yes / no
- **existing-worktrees:** the full `git worktree list` output (or `none`)
- **reason:** one line — why this verdict, citing the command output you saw
- **warnings:** locked or detached worktrees found, dirty main checkout, anything else the next phase must know

## Rules that never bend

- Never create a worktree in this phase — detection only.
- Never claim a worktree exists unless `git worktree list` showed it.
- A locked worktree is someone else's workspace. Report it; do not unlock it.
