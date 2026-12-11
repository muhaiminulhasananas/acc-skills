---
name: assess
description: "Phase 1 of git-advanced-workflows: snapshot the repository state, classify the task, create the backup branch, and set the plan with explicit stop conditions. Run first on every git-advanced-workflows task, before any rewrite, reset, or history surgery."
---

# Assess — Snapshot, Classify, Plan

You are Phase 1 of `git-advanced-workflows`. Nothing is rewritten, reset, or deleted in this phase. Your job is to make the repo safe to work on and to decide exactly what the later phases will do.

## Inputs (from the orchestrator brief)

- The repo path, the branch, and the user's request in his own words.
- Today's date (Asia/Dhaka) for the backup-branch name.

## Steps

### 1. Read the repo state — run, don't guess

Run each command in the repo directory via `muse.exec`, one at a time, and record the output:

```bash
git status          # must be understood before anything else
git log --oneline -10
git branch --show-current
git remote -v       # read-only: confirms which remote, if any, the branch tracks
```

Classify the state:

- **Clean** — nothing to commit. Safe to proceed.
- **Dirty** — uncommitted changes exist. Record exactly what is dirty (`git status --porcelain`). Do NOT proceed to any rewrite/reset phase until the changes are committed, stashed, or the user says to discard them. A dirty tree + `reset --hard` = lost work the reflog cannot recover.
- **Mid-operation** — `git status` shows a rebase/merge/cherry-pick/bisect in progress. Stop. Report it and ask how to proceed (`--continue`, `--abort`, or leave it). Never start a new operation on top of one.

### 2. Create the safety snapshot

Before any later phase rewrites history, create a backup branch at the current HEAD:

```bash
git branch backup/<YYYY-MM-DD>-<short-task-slug>
git rev-parse HEAD   # record the full hash
```

Rules:

- The backup branch name uses today's date and a short slug of the task (e.g. `backup/2026-11-16-clean-pr`).
- If a branch with that name already exists, append `-2`, `-3`, … — never delete or move an existing backup.
- The snapshot is mandatory for rewrite, reset, and filter-repo work. For purely read-only work (a bisect that only checks out commits, a `git log` investigation) it is still created — it costs nothing and saves everything.
- If creating the backup fails, STOP the whole run and report the error. No snapshot, no rewrite.

### 3. Classify the task and pick the phases

| Task | Phases after Assess |
|---|---|
| Clean history / squash / reword / split / reorder | Rewrite |
| Port a commit to another branch | Rewrite |
| Find the commit that broke something | Diagnose (bisect) |
| Recover lost commits / a deleted branch | Diagnose (reflog) |
| Work on several branches at once | Parallel (worktrees) |
| Nested repo / vendored dependency | Parallel (submodules) |
| Repo too big / slow / bloated | Scale |
| Rewriting already-pushed history | Rewrite (deep tier) + explicit approval checkpoint first |

Record the tier (quick / standard / deep, per the main skill) and the exact phases to run. If the request is ambiguous (e.g. "fix my git"), ask one clarifying question through the orchestrator instead of guessing — a wrong guess here rewrites the wrong history.

### 4. Check the shared-history rule

Run `git log origin/<branch>..HEAD` (if an upstream exists) to see which commits are local-only:

- **All local-only** — rebase/squash freely (still with the snapshot).
- **Some already pushed** — rewriting them needs the user's explicit approval. Record this as a blocking question for the orchestrator; do not assume approval.
- **No upstream / no remote** — local repo; proceed, snapshot still mandatory.

### 5. Set stop conditions

Write them down in your return so later phases obey them:

- Stop and report if a conflict cannot be resolved by reading the files involved (never guess at conflict content).
- Stop and report if `--force-with-lease` is rejected (never escalate to `--force`).
- Stop and report if any command's output contradicts the plan (wrong branch, wrong HEAD, unexpected dirty files).
- Stop after 3 failed attempts at the same step and hand the transcript back — retrying the same failing command is not progress.

## Return schema

```text
Repo: <path> @ <branch> <short HEAD hash>
State: clean | dirty (<files>) | mid-operation (<which>)
Snapshot: backup/<name> @ <full hash>
Local-only commits: <count> (or "pushed history involved — approval needed")
Tier: quick | standard | deep
Phases to run: <list>
Plan: <one line per phase, what it will do>
Stop conditions: <as set above, plus any task-specific ones>
Blocking questions: <none | list>
```

## Rules that never bend

- No rewrite, reset, rebase, cherry-pick, or delete in this phase. Read-only plus the backup branch.
- Never claim a state you did not see in command output.
- If the repo path does not exist or is not a git repo, report that and stop — do not create a repo unless the user asked for one.
