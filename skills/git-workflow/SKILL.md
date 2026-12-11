---
name: git-workflow
description: Git workflow for teams — choosing a branching strategy (GitHub Flow, trunk-based, GitFlow), commit conventions, merge versus rebase, cleaning local history before a pull request, and resolving conflicts safely. Use when setting team conventions, preparing a PR, deciding how to integrate branches, or untangling a conflicted history.
---

# Git Workflow

Git problems are rarely command problems; they are agreement problems.
Which branches exist, what a commit means, and how history is integrated
are team decisions — make them explicitly, keep them simple, and the tool
stops generating drama.

## Pick a branching strategy that fits release reality

- **GitHub Flow** (short-lived feature branches off `main`, PR, merge,
  deploy): the default for continuously deployed products. `main` is always
  releasable; branches live days, not weeks.
- **Trunk-based** (tiny branches or direct commits to trunk behind feature
  flags, very frequent integration): for high-velocity teams with strong
  CI. Flags decouple deploy from release.
- **GitFlow** (develop/release/hotfix branches): only when releases are
  versioned, scheduled, and supported in parallel (shrink-wrapped software,
  regulated releases). Its overhead is real; don't adopt it for fashion.

Whichever you choose: protect the main branch, require passing CI and
review for merge, and delete merged branches.

## Commits that explain themselves

One logical change per commit; the tree builds and tests pass at each
commit where feasible. Message format (Conventional Commits is a good
default):

```
feat(auth): add refresh-token rotation

Explain why, not what — the diff shows what. Note trade-offs,
migration steps, or the issue that motivated the change.

BREAKING CHANGE: sessions issued before v2 are invalidated.
```

Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`, `ci`.
Subject in imperative mood, ≤ ~50 characters, no trailing period. "Fix
stuff" and "WIP" are fine locally — they must not survive into shared
history.

## Clean local history before the PR

Reviewers read history; make it readable. Interactive rebase to squash
fixups, reorder into logical steps, and reword messages — on your branch,
before anyone else builds on it. The golden rule: never rewrite history
others have pulled. Force-push only your own branch, with
`--force-with-lease` so you can't clobber a teammate's push.

## Merge versus rebase

- **Rebase** your feature branch onto latest `main` to keep a linear,
  bisectable history and surface conflicts early, in small pieces.
- **Merge** when integrating into shared branches, preserving the fact and
  context of integration; squash-merge PRs when the branch's internal
  commits add no information.
- Pick one integration style per repo and automate it in the PR settings;
  mixed styles produce archaeology, not history.

## Conflicts without panic

Conflicts mean two changes touched the same lines — information, not
failure. Read both sides and the commit messages before choosing; prefer
resolving by understanding intent over picking "ours/theirs" wholesale.
After resolving, run the tests for the touched area, and if the same
conflict recurs across branches, the branch lived too long — integrate
sooner next time. `git rerere` can remember resolutions for repeated
rebases.

## Collaboration hygiene

- Pull/rebase before starting work; small PRs reviewed faster and merged
  safer than large ones.
- Draft PRs for early feedback on direction; mark ready only when CI is
  green and self-review is done.
- Never commit secrets, generated artefacts, or large binaries; a
  `.gitignore` and pre-commit checks are cheaper than history surgery.
  If a secret lands, rotate it first, then clean history.
- Tags mark releases; release notes derive from commit history, which is
  another reason messages matter.

## Recovery basics

Almost nothing committed is truly lost: `git reflog` finds moved HEADs,
`git stash` shelves work, `git revert` undoes shared commits safely (unlike
reset on shared branches). Before any destructive command, check
`git status` and know which of these is your way back.

## Example

Feature branch, three days old: rebase onto `main` (one small conflict in
the router, resolved by intent), squash two fixups, reword messages to
conventional format, force-push with lease, PR with green CI, squash-merge,
branch deleted. History on `main` reads as one clear change.

## Verification gate

Strategy and conventions written where the team can find them; PR history
is logical and messages explain why; CI green; no rewritten shared history;
merged branches cleaned up.
