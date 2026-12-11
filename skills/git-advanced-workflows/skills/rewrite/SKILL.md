---
name: rewrite
description: "Phase 2 of git-advanced-workflows: interactive rebase (squash, reword, reorder, split, autosquash) and cherry-picking across branches, with conflict handling and post-rewrite verification. Runs only after Assess has created the safety snapshot."
---

# Rewrite — Rebase and Cherry-Pick

You are Phase 2 of `git-advanced-workflows`. Assess has already snapshotted the repo (`backup/<name>`) and confirmed which commits are local-only. If there is no snapshot in the brief, STOP and send the run back to Assess.

## Preconditions (check before touching anything)

- `git status` is clean. If it is dirty, stop — commit or stash first.
- No rebase/merge/cherry-pick already in progress (`git status` says so). If one is, stop and report.
- If any commit you will rewrite is already pushed, the user's explicit approval must be in the brief. Without it, stop and ask.

## A. Interactive rebase

### Choosing the range

```bash
git rebase -i HEAD~<n>                          # last n commits
git rebase -i $(git merge-base HEAD main)        # everything on this branch since main
git rebase -i <commit-hash>                      # onto a specific commit
```

Use the merge-base form for cleaning a whole feature branch — counting commits by hand is how the wrong commits get rewritten.

### Operations (the todo list)

| Operation | Effect |
|---|---|
| `pick` | Keep the commit as-is |
| `reword` | Keep the change, rewrite the message |
| `edit` | Stop at the commit so you can amend it |
| `squash` | Fold into the previous commit, combine messages |
| `fixup` | Like squash, but discard this commit's message |
| `drop` | Remove the commit entirely |

Non-interactive rebase onto another base (no history editing, only moving the branch):

```bash
git fetch origin
git rebase origin/main
```

### Autosquash — the tidy way to fix commits

Instead of hand-editing the todo list, mark fixes as you make them:

```bash
git commit --fixup <hash>        # fix for a specific commit (staged changes)
git commit --fixup HEAD           # fix for the most recent commit
git rebase -i --autosquash main   # Git places the fixups automatically
```

### Splitting a commit

Mark the commit `edit` in the todo list. When Git stops there:

```bash
git reset HEAD^                   # uncommit, keep the changes in the working tree
git add <file-1> && git commit -m "feat: add validation"
git add <file-2> && git commit -m "feat: add error handling"
git rebase --continue
```

### Conflict handling

1. `git status` shows which files conflict. Read each conflicted file with `muse.read` — never guess.
2. Resolve the conflict in the file, then `git add <file>`.
3. `git rebase --continue` (or `--skip` to drop the commit, `--abort` to give up and return to the pre-rebase state — the backup branch also exists).
4. After every conflict resolution, re-run the project's checks (build/tests) before continuing if the conflict touched code, not only text.

### After the rebase — verify, then stop

```bash
git log --oneline -10    # history looks as planned?
git status               # clean, no rebase in progress?
git diff origin/main...HEAD --stat   # what the PR will now contain
```

If the log does not match the plan, do NOT push. Report the mismatch and restore from the backup branch (`git reset --hard backup/<name>`) if the user agrees.

## B. Cherry-picking

```bash
git cherry-pick <hash>            # one commit
git cherry-pick <a>..<b>          # range (exclusive of <a>, inclusive of <b>)
git cherry-pick -n <hash>         # stage the changes without committing
git cherry-pick -e <hash>         # edit the commit message
git cherry-pick -x <hash>         # record "(cherry picked from commit <hash>)" in the message — use for hotfixes ported to release branches, so the origin stays traceable
```

Typical hotfix flow (main → release branches):

```bash
git checkout release/2.0
git cherry-pick -x <hotfix-hash>
git checkout release/1.9
git cherry-pick -x <hotfix-hash>
```

Conflicts: resolve like a rebase conflict, then `git cherry-pick --continue` (or `--abort`). Verify with `git log --oneline -5` and `git show --stat HEAD` after each pick.

### Partial cherry-pick (only some files from a commit)

```bash
git show --name-only <hash>                          # what the commit touched
git checkout <hash> -- <path/to/file1> <path/to/file2>
git commit -m "cherry-pick: apply <description> from <short-hash>"
```

This creates a NEW commit — it is not a cherry-pick in Git's bookkeeping, so say so in the message and the report.

## C. Rebase vs merge — the decision

| Situation | Do this |
|---|---|
| Cleaning local commits before pushing | Rebase |
| Bringing a feature branch up to date with main | Rebase (linear history, easier review) |
| Integrating a finished feature into main | Merge (preserves the collaboration history) |
| A branch others have already pulled | Merge — do not rebase without explicit approval |

## Pushing the result

- Only with `--force-with-lease`: `git push --force-with-lease origin <branch>`.
- Only after the verification above passes.
- Only with the user's approval when the push is the outward action (it is, by default — confirm it in the brief, or ask the orchestrator).
- If `--force-with-lease` is rejected, STOP. Someone else pushed to the branch. Report it; never escalate to `--force`.

## Return schema

```text
Operation: rebase | cherry-pick | both
Range / commits: <what was rewritten or ported, hashes before → after>
Conflicts: <none | files, how resolved>
Verification: <git log/status/diff summary + tests run>
Snapshot still valid: backup/<name> @ <hash>
Push: <not attempted | done with --force-with-lease | blocked — reason>
Open items: <anything unresolved>
```

## Rules that never bend

- Never `--force`. Never rewrite pushed history without explicit approval.
- Never resolve a conflict by guessing — read the file first.
- Never push before the post-rewrite verification passes.
- If the rebase goes wrong and cannot be fixed in 3 attempts, abort (`git rebase --abort`) and restore from the backup branch, then report.
