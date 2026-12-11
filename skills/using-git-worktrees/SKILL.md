---
name: using-git-worktrees
description: "Use when starting a new feature branch, running parallel agent work on separate branches, or working on multiple tasks at once without stashing or switching branches — creates isolated git worktree checkouts so each branch and each agent has its own directory. Use when the user says 'worktree', 'parallel work', 'new branch for this work', or 'isolated environment'."
---

# Using Git Worktrees (Muse)

Give every branch — and every parallel agent — its own checkout, so work on
one branch can never clobber work on another. One worktree per branch, one
agent per worktree, and nothing is merged or pushed until it is verified.

**Core principle:** detect existing isolation first, then create a worktree
only when none exists. Never fight the harness, and never create a duplicate
worktree for a branch that already has one.

## When to use

- Starting a new feature branch that must not interfere with current work.
- Running two or more agents in parallel on different branches (with
  `dispatching-parallel-agents`): each agent gets its own worktree.
- Working on several tasks at once (bug fix + feature, hotfix + review).
- Creating a clean environment for testing, code review, or a release build.
- Running long tests or builds while continuing development in the main checkout.

## When NOT to use

- A single small change on the current branch — just work in place.
- The repo is not a git repository (`git rev-parse --git-dir` fails) — there
  is nothing to worktree. Say so and stop.
- The task is a one-line fix with no parallel work and no branch switch —
  a worktree adds setup cost for no benefit.
- You are already inside a linked worktree and the task belongs to that
  branch — use the current directory (Phase 1 detects this).

## What a worktree is (60 seconds)

`git worktree` checks out a second branch of the same repository into a
separate directory. Both directories share one object database and one
`.git`, so there is no second clone and no extra disk for history. Each
worktree has its own working files, its own index, and its own HEAD — but
git enforces **one branch checked out in at most one worktree at a time**.
All commands below were verified in this VM against git 2.43.0.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents do not inherit context). Phases run in order;
Phase 3 is the only fan-out. A subagent's "success" report is never evidence
on its own — verify the worktree on disk (`git worktree list`) before the
next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Detect | `skills/detect/SKILL.md` | Already in a worktree? Existing worktree for this branch? Inside a git repo at all? Returns: reuse, create, or stop. |
| 2. Create | `skills/create/SKILL.md` | Directory selection (existing convention → project config → ask user), safety gates, `git worktree add`, project setup, clean baseline test. |
| 3. Parallel work | `skills/parallel-work/SKILL.md` | One agent per worktree via `subagent.spawn`, one branch per worktree, no cross-worktree edits, never force-push from a worktree. |
| 4. Cleanup | `skills/cleanup/SKILL.md` | Verify tests, hand off merge/PR, remove the worktree, prune stale registrations, handle locked and dirty worktrees without data loss. |

## Command reference (verified in this VM, git 2.43.0)

```bash
git worktree list                          # all worktrees: path, HEAD, branch
git worktree list --porcelain              # machine-readable; shows "detached" and "locked"
git worktree add <path> -b <branch> <base> # new branch from <base> (default base: HEAD)
git worktree add <path> <existing-branch>  # check out an existing branch
git worktree add <path> --detach <commit>  # detached HEAD (read-only review, no branch)
git worktree remove <path>                 # refused if the worktree is dirty or locked
git worktree remove --force <path>         # only after confirming the work is saved elsewhere
git worktree move <path> <new-path>        # relocate a worktree
git worktree lock <path>                   # protect from accidental removal
git worktree unlock <path>                 # lift the lock
git worktree prune                         # drop registrations whose directory is gone
git worktree repair                        # fix registrations after a manual move
```

Verified behaviours — never claim otherwise:

- Checking out a branch that is already used by another worktree fails:
  `fatal: 'feature/auth' is already used by worktree at '/tmp/...'` (exit 128).
- Removing a dirty worktree (modified or untracked files) is refused without
  `--force`: `fatal: '<path>' contains modified or untracked files` (exit 128).
- Removing a locked worktree is refused: `fatal: cannot remove a locked
  working tree` (exit 128). Unlock first, or `remove -f -f` to override.
- `git worktree remove` never deletes the branch — delete it separately
  (`git branch -d <branch>`) only after the work is merged.
- Worktrees do NOT share untracked files, `.env` files, ignored files, or
  installed dependencies (`node_modules/`, `build/`, `.gradle/`). Each
  worktree needs its own setup run (Phase 2).

## Hard rules (never bend)

1. **One branch, one worktree.** Never check out the same branch in two
   places — git refuses, and working around it corrupts state.
2. **Never force-push from a worktree.** A worktree agent pushes only
   fast-forward (`git push` with no `--force`). If history must be rewritten,
   stop and ask the user; the rewrite happens once, in one place, with their
   explicit approval. Force-pushing from a parallel agent can silently
   discard another agent's pushed work.
3. **Never `--force`-remove a worktree on your own initiative.** A refused
   removal means uncommitted work exists nowhere else. Commit it, stash it,
   or ask the user — never delete it for them.
4. **Never copy a real `.env` into a worktree.** Copy `.env.example` /
   `.env.template` only and tell the user to fill in values. Secrets are
   never pasted in chat and never committed.
5. **Never claim what wasn't run.** Report the worktree path, branch, base,
   setup command result, and baseline test result only after running them.
   `git worktree list` is the proof a worktree exists — not the plan to make one.
6. **No outward action without approval.** Creating a PR, merging, or pushing
   from a worktree needs the user's go-ahead, same as any send.

## Worktree location — priority order

1. A worktree for this branch already exists → reuse it, create nothing.
2. The project already has worktrees → use the same parent directory.
3. A project config names a directory (e.g. `worktree-directory:` in the
   project's instructions file, or an existing `.worktrees/` directory) →
   use it.
4. No convention → ask the user, suggesting
   `../worktrees/<project>/<branch>`. Never assume a default silently.
5. Inside the repo root is allowed only if the path is git-ignored
   (`.worktrees/` in `.gitignore`); otherwise the worktree's files show up
   as untracked clutter in the main checkout.

## Setup detection (per worktree, after creation)

| Indicator file | Ecosystem | Setup command |
|---|---|---|
| `package-lock.json` / `package.json` | Node.js (npm) | `npm install` |
| `pnpm-lock.yaml` | Node.js (pnpm) | `pnpm install` |
| `yarn.lock` | Node.js (yarn) | `yarn install` |
| `pyproject.toml` / `requirements.txt` | Python | `pip install -e .` / `pip install -r requirements.txt` |
| `go.mod` | Go | `go mod download` |
| `Cargo.toml` | Rust | `cargo build` |
| `Gemfile` | Ruby | `bundle install` |
| `composer.json` | PHP | `composer install` |
| `build.gradle` / `build.gradle.kts` | Android / Gradle (e.g. ExampleApp) | `./gradlew assembleDebug` (or the project's documented task) |
| `vercel.json` / Next.js project | Vercel (e.g. ShopExample) | `npm install`, then `vercel dev` / `vercel build` per the project |

Run setup for each ecosystem present. A worktree that skips setup fails
builds for missing dependencies, not for bad code.

## Baseline test (hard gate)

Before any work starts in a new worktree, run the project's test suite
(`npm test`, `pytest`, `go test ./...`, `cargo test`, `./gradlew test`) and
record pass/fail. If the baseline fails, report it and stop — a failing
baseline means later failures cannot be blamed on the new work. Never skip
this gate to save time.

## Return contract

When the skill finishes setting up, report exactly this:

- **Worktree:** absolute path
- **Branch:** branch name (or `detached HEAD @ <commit>`)
- **Base:** base branch or commit
- **Setup:** setup command(s) run + result
- **Baseline tests:** passed / failed (with counts) / not run + why
- **Agents:** which agents are working in which worktrees (Phase 3), or none
- **Cleanup:** what still needs removing, or "nothing pending"

## Worked example

User: "Build the new ShopExample checkout flow and the rider payout fix at the
same time, without touching my main checkout."

1. **Detect** — `git worktree list` shows only the main checkout on `main`;
   not already in a worktree; verdict `create`.
2. **Create** — existing convention: none, so the user confirms
   `../worktrees/shop-example/<branch>`. Two worktrees are made:
   `../worktrees/shop-example/feature/checkout` (`-b feature/checkout main`)
   and `../worktrees/shop-example/fix/rider-payout`
   (`-b fix/rider-payout main`). Each runs `npm install`; each runs
   `npm test` as its baseline (both pass).
3. **Parallel work** — two agents spawn in one turn, one per worktree.
   Each commits in its own worktree and pushes fast-forward only.
4. **Cleanup** — tests re-run in each worktree, PRs opened with `create-pr`,
   worktrees removed, `git worktree prune` run, `git worktree list` shows
   only the main checkout again.

## Anti-patterns

| Anti-pattern | Why it is wrong | Do instead |
|---|---|---|
| Duplicate worktree for the same branch | Git refuses (exit 128); wasted time | `git worktree list` first |
| Worktree inside repo, not git-ignored | Files show as untracked in main checkout | Add to `.gitignore` first |
| Skipping dependency install | Build/test failures from missing deps | Run setup per table above |
| Skipping baseline tests | Cannot tell pre-existing failures from new ones | Run tests before starting work |
| Assuming `.env` is shared | Each worktree has its own untracked files | Copy `.env.example` only, tell user to fill values |
| Force-removing a dirty worktree | Permanent loss of uncommitted work | Commit, stash, or ask first |
| Force-pushing from a worktree | Can discard another agent's pushed work | Fast-forward push only; ask before any rewrite |
| Leaving stale worktrees after merge | Disk waste, confusing `git worktree list` | Remove + prune in Phase 4 |
| Working in the main checkout "just this once" during parallel work | Clobbers the branch another agent owns | Stay inside your own worktree directory |

## Integration points

| Skill | Integration |
|---|---|
| `dispatching-parallel-agents` | Fan out agents; each agent is confined to its own worktree |
| `git-pushing` | Push rules for worktree branches (fast-forward only) |
| `commit` | Commit inside the worktree before cleanup |
| `create-pr` | Open the PR from the worktree branch after verification |
| `verification-before-completion` | Validate work before leaving the worktree |
| `subagent-driven-development` | Worktree creation is the first step of plan execution |
