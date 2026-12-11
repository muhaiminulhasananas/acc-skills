---
name: parallel
description: "Phase 4 of git-advanced-workflows: worktrees for working on several branches at once without stashing or switching, and submodules for managing nested repositories. Runs only after Assess has created the safety snapshot."
---

# Parallel — Worktrees and Submodules

You are Phase 4 of `git-advanced-workflows`. Two independent tools for one problem: doing more than one thing in one repository at the same time. Assess has already snapshotted the main repo. If there is no snapshot in the brief, STOP and send the run back to Assess.

## A. Worktrees

One repository, several checked-out branches in separate directories — no stash, no switch, no losing your place.

### Lifecycle

```bash
git worktree list                              # what exists now
git worktree add ../project-feature feature/new-feature
git worktree add -b bugfix/urgent ../project-hotfix main   # create the branch too
git worktree remove ../project-feature          # when done (fails if dirty or uncommitted — commit or stash first)
git worktree prune                              # drop stale metadata for worktrees deleted by hand
```

### Rules

- **One branch, one worktree.** The same branch cannot be checked out in two worktrees at once. If Git refuses with "already checked out", that is the rule working — use a different branch or remove the other worktree first.
- **Keep worktrees next to the main repo, not inside it.** `../project-feature` (a sibling directory), never a subdirectory of the repo — a nested worktree confuses tools, builds, and `.gitignore`.
- **Name worktrees after their branch** (`../<repo>-hotfix`, `../<repo>-feature`) so a `ls ..` shows what is what.
- **Clean up when done.** Orphaned worktrees consume disk and hold locks that block `git gc` and branch deletion. The run's final report lists every worktree created and whether it was removed.
- **Each worktree is a full working directory**: it needs its own build/install step (e.g. its own `node_modules`, its own Gradle build for the ExampleApp Android app). Budget for that — a worktree is not free.
- **Never `git worktree remove --force` on a dirty worktree.** That discards uncommitted work. Commit or stash it first, or report it as blocking.

### Typical flow — urgent hotfix without dropping current work

```bash
cd ~/projects/myapp
git worktree add -b hotfix/critical-bug ../myapp-hotfix main
cd ../myapp-hotfix
# fix, commit, push the hotfix branch (push needs the user's approval, as always)
cd ~/projects/myapp
git worktree remove ../myapp-hotfix
```

## B. Submodules

A submodule is a separate repository pinned inside yours at one exact commit. It is a dependency with a Git address — powerful, and the source of most "why is this directory empty?" confusion.

### Lifecycle

```bash
git submodule add <url> <path>              # add (records the URL + the pinned commit in .gitmodules)
git submodule update --init --recursive     # clone/checkout every submodule after a fresh clone
git submodule status                        # what is pinned vs what is checked out (a leading "-" means not initialised, "+" means checked out at a different commit)
git submodule update --remote <path>        # move a submodule to its upstream's latest commit, then commit the new pin in the parent repo
```

### Updating a submodule, step by step

1. `cd <path>` — you are now inside the submodule's own repo.
2. `git checkout <branch>` and `git pull`, or `git checkout <hash>` for a specific version.
3. `cd ..` back to the parent, then `git status` shows the submodule as "modified" (new pinned commit).
4. Commit that change in the parent repo: `git commit -m "chore: bump <name> to <short-hash>"`. Until the parent commit lands, nobody else gets the new pin.

### Rules and pitfalls

- **A fresh clone does not fetch submodules by default.** After cloning a repo with submodules, run `git submodule update --init --recursive` — an empty directory is the normal symptom, not corruption.
- **The parent pins a commit, not a branch.** Saying "the submodule is on main" is meaningless unless the parent's recorded commit is also on main. Always verify with `git submodule status`.
- **Never commit inside a submodule and forget the parent.** The parent still points at the old commit, so the change is invisible to everyone else until step 4 above is done.
- **Detached HEAD inside a submodule is normal.** Submodules check out a commit, not a branch. Do not "fix" it by checking out a branch unless you intend to move the pin.
- **Do not use a submodule for code that changes in lockstep with the parent.** If every parent commit needs a matching submodule commit, it is one repo, not two — a submodule will only add friction. A monorepo or a package dependency fits better.
- **Removing a submodule** is a multi-step operation (`git submodule deinit`, remove the directory, remove the `.gitmodules` entry, remove the `git/modules` metadata). Do it with the checklist in `references/safety-gates.md` and verify with `git status` after each step — a half-removed submodule leaves broken state.
- **No credentials in submodule URLs.** If a submodule URL needs authentication, it uses the connected GitHub identity — never a token pasted into the URL or the config.

## Return schema

```text
Operation: worktrees | submodules | both
Worktrees: <created: path → branch; removed: path; still open: path → branch>
Submodules: <added/updated/pinned: path → commit; parent commit recording the pin: <hash>>
Verification: <git worktree list / git submodule status output summary>
Open items: <e.g. "worktree ../myapp-hotfix still open — needs the user to finish the review before removal">
```

## Rules that never bend

- Never `--force` a worktree removal on a dirty tree.
- Never commit inside a submodule without also committing the new pin in the parent (or flagging it as the open item).
- Never claim a submodule is "up to date" without `git submodule status` output to prove it.
- A fresh clone's empty submodule directory is expected — initialise before diagnosing anything else.
