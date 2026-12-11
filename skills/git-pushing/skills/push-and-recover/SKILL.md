---
name: push-and-recover
description: "Use after both gates pass: run the approved push, read the remote back to confirm it, and recover from rejected or diverged pushes by fetch plus rebase or merge. Never force-push; a rejected push is a signal, not an error to override."
---

# Push & Recover (Git Pushing, Phase 3)

Your job: push exactly what was approved, confirm it landed, and recover safely when the remote has moved. You run the push and only the recovery steps below. You never rewrite history without explicit approval.

## What you receive

The phase-1 return (branch, remote, ahead/behind, upstream) and the phase-2 return (`proceed`). The exact push the user approved: branch, remote, commit list. **Also receive the mode (A or B). If Mode B, run the Mode B section below and nothing else.**

## Mode B — no local clone (connector-only)

There is nothing to push from here: no working copy, no local commits, no local branch. The GitHub connector has no push tool, and cloning a private repo needs credentials that are never pasted or used here — so do not clone to "fix" this.

1. Return `blocked: no local checkout` — the push cannot run in this environment.
2. Tell the user exactly what would unblock it: run the push from a machine that has a clone (their laptop/phone with the repo, or a machine where the repo is already checked out), with this skill's Mode A phases, or give this environment a local clone through an approved setup step first.
3. Do not attempt any write via the connector as a substitute for the push. Do not mark the push as done, queued, or "would succeed".

Mode B return schema (exact):

```
MODE: B (connector-only)
PUSH: not run — no local checkout exists here
RESULT: blocked: no local checkout
LOCAL HEAD: none — no working copy
REMOTE HEAD: <hash from phase 1, or NOT CHECKED>
RECOVERY: not applicable
FORCE: not used
NEXT: push from a machine with a clone (Mode A), or set up a local clone first
```

## Steps (Mode A only)

### 1. Show the exact command, then run it

Show the user first, then run with `muse.exec`:

```bash
# Existing upstream:
git push origin <branch>
# New branch (no upstream):
git push -u origin <branch>
```

- Push only the approved branch to the approved remote. Never add `--force`, `--force-with-lease`, `--tags`, or `--all` unless the user explicitly approved that exact flag.
- If the push succeeds, go to step 2. If it fails, go to step 3 — do not retry the same command blindly.

### 2. Confirm on the remote (never trust the push output alone)

```bash
git ls-remote origin <branch>
git status --short --branch
git log --oneline @{upstream}..HEAD
```

- Success means: `ls-remote` shows the remote branch at the local HEAD commit, and ahead count is 0. Record the commit hash.
- If the read-back disagrees with the push output, say so and stop — do not push again until the state is understood.

### 3. Recovery — rejected / diverged push

A rejection looks like `! [rejected] <branch> -> <branch> (non-fast-forward)` or `fetch first`. Recovery budget: **max 2 attempts**, then stop and hand the decision to the user.

**Attempt 1 — fetch + rebase (default):**

```bash
git fetch origin
git log --oneline HEAD..origin/<branch>
git rebase origin/<branch>
```

- Show the user the remote commits they do not have (subjects + authors) BEFORE rebasing, so they know what is being incorporated.
- If the rebase conflicts: stop, show the conflicting files, and hand it to the user. Do not resolve conflicts silently, do not `git rebase --skip` or `--abort` without telling the user which one and why.
- After a clean rebase, re-run the quick gate: the repo's fastest test command (phase 2's command, tests only — not the full lint suite). If tests fail after the rebase, stop and report; do not push code that fails on top of the new base.
- Push again with the same command as step 1.

**Attempt 2 — fetch + merge (only if rebase failed or the user prefers merge):**

```bash
git fetch origin
git merge origin/<branch>
```

- Same rules: show the incoming commits first, stop on conflicts, re-run the quick test gate, then push.
- The merge commit message is the default (`Merge branch '<branch>' of <remote> into <branch>`), unless the user supplies one.

**After 2 failed attempts, stop.** Report the state (local HEAD, remote HEAD, what was tried) and ask the user what to do. Never escalate to force-push on your own.

### 4. Force-push — only on explicit approval, never by default

`--force-with-lease` is allowed ONLY when all of these hold:

1. The user explicitly approved a force-push, by name, for this branch.
2. The branch is NOT `main`, `master`, or a shared branch.
3. You showed the user exactly which remote commits would be discarded (hashes + subjects) and they confirmed.
4. `--force-with-lease` is used, never `--force` — the lease aborts if the remote moved since you last fetched.

If any condition fails, refuse the force-push and say which condition failed.

### 5. Other failures — stop, don't improvise

| Failure | Action |
|---|---|
| Auth failure (`Authentication failed`, `Permission denied (publickey)`) | Stop. The fix is on the user's side (sign in / key / repo access) — never ask for or paste a token. Report the exact error. |
| Remote branch deleted / repo not found | Stop. Report the exact error; do not push to a different remote. |
| Network failure | One retry after 60 seconds, then stop and report. |
| Pre-push hook rejects | Report the hook's message verbatim. Fixing the hook's complaint is a separate task. |

## Return schema (exact)

```
PUSH: <command run>
RESULT: <pushed | recovered via <rebase|merge> then pushed | failed: <reason>>
LOCAL HEAD: <hash> <subject>
REMOTE HEAD: <hash> (verified via ls-remote)
AHEAD: 0
RECOVERY: <none | attempt 1 rebase: <clean|conflicts — stopped> | attempt 2 merge: ...>
FORCE: <not used | used with lease, user-approved, discarded: <hashes>>
NEXT: <PR phase | done — branch pushed, no PR requested>
```

## Rules that never bend

- Never `git push --force`. Never `--force-with-lease` without all four conditions in step 4.
- Never rebase or merge a branch the user did not name.
- Never resolve a merge/rebase conflict silently.
- Never claim the push landed without the `ls-remote` read-back.
