---
name: scale
description: "Phase 5 of git-advanced-workflows: large-history work — partial, shallow and sparse clones, filter-repo surgery, LFS, and gc/repack — plus the final verification gate and run report. Runs only after Assess has created the safety snapshot; filter-repo needs explicit approval."
---

# Scale — Large Histories, and the Final Verification

You are Phase 5 of `git-advanced-workflows`. This phase handles repositories that are too big, too slow, or too old to work with — and it closes every run with verification and a report. Assess has already snapshotted the repo. If there is no snapshot in the brief, STOP and send the run back to Assess.

## Preconditions

- A backup exists (Assess) — for filter-repo work, a full separate clone used as the backup is required, not only a branch (see below).
- `filter-repo` and any other history surgery need the user's explicit approval in the brief, because the result must be force-pushed and every collaborator must re-clone. Without approval, stop and ask.
- Know the repo's size first: `git count-objects -vH` and `du -sh .git`. Never start surgery without a baseline number — otherwise "smaller" cannot be proven.

## A. Avoid downloading the whole history in the first place

| Technique | Command | When |
|---|---|---|
| Partial clone (blobs on demand) | `git clone --filter=blob:none <url>` | Big repo, you only need recent files; Git fetches blobs as you check them out |
| Partial clone (no large blobs) | `git clone --filter=blob:limit=10m <url>` | Big repo with large files you rarely need |
| Shallow clone | `git clone --depth 1 <url>` | You only need the latest state (CI, a quick look). History beyond depth 1 does not exist here |
| Sparse checkout | `git sparse-checkout set <dir>/` | Huge monorepo, you work in one directory |
| Single branch | `git clone --single-branch --branch <name> <url>` | You only need one branch |

Honest limits, stated in your report:

- A shallow clone cannot bisect, rebase across the cutoff, or push history it does not have. If the task needs history, unshallow first (`git fetch --unshallow`) — or don't clone shallow at all.
- Sparse checkout hides files; a build that needs the hidden parts will fail for a reason that looks unrelated. Record which paths are checked out.

## B. Shrinking a repo you already have

### Find what's big

```bash
git count-objects -vH
git rev-list --objects --all | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | sort -k3 -nr | head -20
```

### Garbage collection (safe, routine)

```bash
git gc --prune=now          # repack + prune unreachable objects (safe: reachable history is untouched)
git repack -a -d            # repack all reachable objects into efficient packs
```

Record size before and after (`du -sh .git`). If `gc` barely helps, the bloat is in reachable history — that needs surgery, not collection.

### Large files — Git LFS

For files that must stay in the repo but are large (videos, APKs, datasets):

```bash
git lfs install
git lfs track "*.apk" "*.mp4"
git add .gitattributes
```

Note in your report: LFS changes how clones work (the LFS objects come from a separate store), and every collaborator needs LFS installed. Never LFS-track files that are already committed in history and expect the history to shrink — committed blobs stay until filter-repo removes them.

### History surgery — git filter-repo (deep tier only)

Removes files or secrets from *every* commit in history. Irreversible on the rewritten copy; everyone must re-clone.

```bash
# 1. Full backup clone FIRST (a branch is not enough — the history itself changes)
git clone --mirror <url> /tmp/<repo>-backup-<date>
# 2. Work on a fresh clone, never the live working copy
git clone <url> /tmp/<repo>-rewrite && cd /tmp/<repo>-rewrite
# 3. Rewrite (examples)
git filter-repo --path <path/to/remove> --invert-paths     # drop a path from all history
git filter-repo --replace-text <(echo 'SECRET==>***REMOVED***')  # scrub a secret from all history
# 4. Verify the result: the file/secret is gone from EVERY commit
git log --all --oneline -- <path/to/remove>    # must be empty
git log -p --all -S 'SECRET'                   # must be empty
# 5. Only then, with the user's approval: push and tell every collaborator to re-clone
```

Rules:

- Never run filter-repo in the live working copy. Fresh clone in `/tmp`, verify, then replace deliberately.
- `git filter-branch` is deprecated — use `filter-repo`. If it is not installed, say so and stop; do not fall back to filter-branch without telling the user why.
- Scrubbing a secret from history does not un-leak it: rotate the secret too, and say so in the report.
- After surgery, the old commits still exist on the remote until the force-push lands, and in other people's clones until they re-clone. Report that plainly.

## C. Final verification gate (every run, all tiers)

Run these before the report, whatever the earlier phases did:

```bash
git status               # clean, no operation in progress, on the expected branch
git log --oneline -10    # history matches the plan
git diff --stat          # anything unexpected still uncommitted?
git worktree list        # no forgotten worktrees (if Parallel ran)
git submodule status     # pins match the plan (if Parallel ran)
```

If any check fails, the run is not finished: fix it, or roll back to the backup branch and report. A report that claims success with a failing gate is worse than no report.

## D. Final report

Use the main skill's return schema and add:

```text
Size: .git before <x> → after <y> (Scale runs only)
Irreversible steps taken: <none | list, with approval noted>
Collaborator impact: <none | "everyone must re-clone" | "force-with-lease push done">
```

## Rules that never bend

- No filter-repo without explicit approval, a mirror backup, and a fresh-clone workspace.
- Never claim a repo is smaller without before/after `du -sh .git` numbers.
- Never claim a secret is gone without the `git log -S` verification returning empty.
- The final verification gate runs on every run. A failed gate means the run is not done.
