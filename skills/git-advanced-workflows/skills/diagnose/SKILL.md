---
name: diagnose
description: "Phase 3 of git-advanced-workflows: bisect (manual and automated) to find the commit that introduced a bug, and reflog recovery of lost commits and deleted branches. Runs only after Assess has created the safety snapshot."
---

# Diagnose — Bisect and Reflog Recovery

You are Phase 3 of `git-advanced-workflows`. This phase finds things and recovers things — it does not rewrite shared history. Assess has already snapshotted the repo. If there is no snapshot in the brief, STOP and send the run back to Assess.

## Preconditions

- `git status` is clean, or the work is stashed. Bisect checks out old commits; a dirty tree blocks it and risks losing uncommitted changes.
- For bisect, the good and bad bounds must be known (a tag, a commit hash, or a date). If the user only says "it broke recently", establish the bounds first — e.g. the last known-good release tag and current HEAD — and record them. Never bisect an open-ended range.

## A. Git bisect — manual

```bash
git bisect start
git bisect bad                  # current commit is broken (defaults to HEAD)
git bisect good v1.0.0          # last known-good tag/commit
# Git checks out the middle commit — test it, then:
git bisect good                 # tests pass
# or
git bisect bad                  # tests fail
# Repeat until Git reports the first bad commit
git bisect reset                # ALWAYS reset when done — returns to the original branch
```

Rules:

- Test the same way at every step (same command, same check). Changing the test mid-bisect invalidates the result.
- If a commit cannot be tested (won't build, unrelated breakage), mark it `git bisect skip` — but note that a skipped commit weakens the conclusion; report the skips.
- `git bisect reset` is not optional. A forgotten bisect leaves the repo on a detached HEAD and confuses every later phase. Verify with `git status` after the reset.

## B. Git bisect — automated

Faster and less error-prone when the test is scriptable:

```bash
git bisect start HEAD v1.0.0
git bisect run ./test.sh
git bisect reset
```

The test script's exit code is the verdict:

| Exit code | Meaning |
|---|---|
| `0` | Good |
| `1`–`127` (except 125) | Bad |
| `125` | Skip this commit (cannot be tested) |

Requirements for the script:

- It must be deterministic: same commit, same verdict, every run.
- It must build + run the failing check and nothing flaky (no network, no timestamps, no random ports). A flaky test produces a wrong "first bad commit".
- Test the script on the known-bad HEAD and the known-good bound before starting the bisect — if it doesn't say bad/good correctly at the ends, it will lie in the middle.
- Keep the script in the workspace (e.g. `~/workspace/<task>/bisect-test.sh`) and record its path in your return, so the result is reproducible.

## C. Reflog — the safety net

The reflog records every move of HEAD and of each branch, including commits that no longer appear in `git log`. That is how deleted work comes back.

```bash
git reflog                        # HEAD's movements, newest first
git reflog show <branch>          # one branch's movements
git reflog --date=iso             # with timestamps, when "when did I lose it?" matters
```

### Recover a deleted branch

Deleting a branch also deletes that branch's own reflog — search HEAD's reflog instead:

```bash
git reflog                        # find the hash of the branch tip
git branch <deleted-branch> <hash>
```

### Recover commits lost by a bad reset

```bash
git reflog
# abc123 HEAD@{0}: reset: moving to HEAD~5
# def456 HEAD@{1}: commit: my important changes
git branch recovery def456        # safest: branch first, inspect, then decide
# or, once verified: git reset --hard def456
```

### Restore one file from an old commit

```bash
git restore --source=<hash> <path/to/file>
```

### Expiry — the honest limit

Reflog entries are not forever. By default, entries for commits unreachable from the current tip expire after 30 days (`gc.reflogExpireUnreachable`) and reachable entries after 90 days (`gc.reflogExpire`). If the lost work is older than that, say so plainly and try `git fsck --lost-found` as a last resort — and report that the recovery is uncertain rather than claiming a find you did not make.

## Return schema

```text
Operation: bisect | reflog-recovery | both
Bisect bounds: good=<ref> bad=<ref>
Bisect result: first bad commit <hash> — <subject> by <author> on <date>
  (or "not found — <why>", plus skipped commits if any)
Test script: <path> (automated runs only), verified on both bounds: yes/no
Recovery: <what was recovered, new branch name / restored file>
Verification: <git log/status after bisect reset; git show of the found/recovered commit>
Snapshot still valid: backup/<name> @ <hash>
Open items: <anything unresolved, e.g. "reflog entries older than 90 days — recovery uncertain">
```

## Rules that never bend

- `git bisect reset` after every bisect, verified with `git status`.
- Never run a bisect on a dirty tree.
- Never present a bisect result from a flaky or unverified test script as a finding — label it unverified.
- Recovery first creates a branch from the found hash; `reset --hard` to it only after the user (or the orchestrator) has seen the recovered content.
- Never claim a recovered commit you did not actually see in `git show` / `git log`.
