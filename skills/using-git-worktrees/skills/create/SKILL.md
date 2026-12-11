---
name: create
description: "Use after detection says 'create': pick the worktree directory by priority order, run the safety gates, create the worktree with git worktree add, run project setup, and verify a clean baseline test run before any work starts."
---

# Create (Using Git Worktrees, Phase 2)

Your job: create exactly one worktree, correctly, and prove it is ready for
work. You run the safety gates first, create second, set up third, and
verify the baseline last. A phase that skips a gate has not finished.

## What you receive

The task, branch name, base branch (default: `main` or the repo's default
branch — confirm with `git symbolic-ref refs/remotes/origin/HEAD` when unsure),
and the detect phase's return.

## Steps

### 1. Select the directory — priority order, no skipping

[HARD-GATE] Do not assume a default path without checking priorities.

1. **Existing worktrees exist** → use the same parent directory as the
   existing ones (`git worktree list` shows the pattern).
2. **Project config names a directory** → check the project's instructions
   file for a `worktree-directory:` hint, and check for an existing
   `.worktrees/` or `worktrees/` directory. Use the configured path.
3. **No convention** → ask the user, suggesting
   `../worktrees/<project>/<branch>`. Stop and wait for the answer — do not
   proceed on an assumed path.
4. **Inside the repo root** (e.g. `.worktrees/<branch>`) is allowed only if
   the path is git-ignored; see step 2.

Record the chosen absolute path before creating anything.

### 2. Safety gates — all must pass before `git worktree add`

[HARD-GATE] Do not create the worktree until every gate passes or is
explicitly waived by the user.

| Gate | Command | Fail action |
|---|---|---|
| Path already exists (not a worktree) | `ls -d <path>` | FAIL — choose a different path |
| Path inside repo, not git-ignored | `git check-ignore <path>` (no output = not ignored) | FAIL — add it to `.gitignore` first, then re-check |
| Branch already checked out elsewhere | `git worktree list` | FAIL — reuse that worktree (Phase 1 should have caught this) |
| Working tree dirty | `git status --porcelain` (in main checkout) | WARN — tell the user; commit, stash, or proceed (creation itself is safe) |
| Base branch missing or stale | `git rev-parse --verify <base>`; `git fetch origin <base>` if needed | FAIL — fix the base first; never create from a stale base silently |

If a FAIL gate cannot be cleared, stop and report which gate failed and what
would clear it. Never work around a gate by forcing a flag.

### 3. Create the worktree

```bash
# New branch from a base
git worktree add <path> -b <branch-name> <base-branch>

# Existing branch
git worktree add <path> <existing-branch>

# Read-only review of a commit (no branch — cannot push from it)
git worktree add <path> --detach <commit>
```

- Verify immediately: `git worktree list` must show the new path and branch.
- Report the absolute path, branch, and base to the user in plain language.
- **STOP — confirm creation succeeded before any setup.** If `add` failed,
  report the exact git error and stop; do not run setup in a half-made directory.

### 4. Project setup — auto-detect, per worktree

Dependencies, ignored files, and `.env` files are NOT shared between
worktrees. Detect the ecosystem from indicator files in the new worktree
and run setup there (never in the main checkout):

| Indicator file | Setup command |
|---|---|
| `package-lock.json` / `package.json` | `npm install` |
| `pnpm-lock.yaml` | `pnpm install` |
| `yarn.lock` | `yarn install` |
| `pyproject.toml` | `pip install -e .` (or `poetry install` if `tool.poetry` is present) |
| `requirements.txt` | `pip install -r requirements.txt` |
| `go.mod` | `go mod download` |
| `Cargo.toml` | `cargo build` |
| `Gemfile` | `bundle install` |
| `composer.json` | `composer install` |
| `build.gradle` / `build.gradle.kts` | `./gradlew assembleDebug` (Android, e.g. ExampleApp) |
| `vercel.json` / Next.js app | `npm install`, then `vercel build` per project docs (e.g. ShopExample) |

Run setup for every ecosystem present. Record each command and its result.
If setup fails, retry once after reading the error (a missing system tool
or a transient network failure is the usual cause); if it fails twice,
stop and report the exact error — never retry endlessly. A worktree with
broken setup is not ready.

**Environment files:** if `.env.example` or `.env.template` exists, copy it
to `.env` and tell the user to fill in real values. Never copy a real `.env`
from the main checkout, and never paste secrets in chat.

### 5. Clean baseline test — hard gate

Run the project's test suite inside the new worktree before any work starts:

```bash
# Node.js: npm test / yarn test / pnpm test
# Python: pytest / python -m pytest
# Go: go test ./...
# Rust: cargo test
# Android: ./gradlew test
```

- Record pass/fail counts.
- Baseline passes → the worktree is ready. Report it with the location
  block (see return contract).
- Baseline fails → report the failures, stop, and do not start feature work.
  A failing baseline means later failures cannot be blamed on the new work;
  the base branch may be broken and needs addressing first.

## Return contract

Return exactly this, nothing else:

- **worktree:** absolute path
- **branch:** branch name (or `detached HEAD @ <commit>`)
- **base:** base branch or commit
- **setup:** each setup command run + result (ok / failed + error)
- **baseline-tests:** passed (counts) / failed (counts + failing tests) / not run + why
- **gates:** each safety gate + pass / warn / fail
- **ready:** yes / no

## Rules that never bend

- Never create a worktree without confirming the directory (step 1).
- Never skip the baseline test gate to save time.
- Never copy a real `.env` into a worktree.
- Never claim setup or tests passed unless you ran them and saw the result.
