# Safety Gates — git-advanced-workflows

The non-negotiable safety rules for every run of this skill. Each phase's SKILL.md restates the gates that apply to it; this file is the single reference.

## 1. The snapshot gate

- Before any rewrite, reset, cherry-pick onto a shared branch, or filter-repo run: `git branch backup/<YYYY-MM-DD>-<slug>` at the current HEAD, and record the full hash.
- For filter-repo: a `git clone --mirror` backup as well — a branch cannot save history that is itself rewritten.
- No snapshot → no operation. If the snapshot fails, stop the run.

## 2. The shared-history gate

- `git log origin/<branch>..HEAD` shows which commits are local-only.
- Rewriting pushed commits needs the user's explicit approval. Record it in the brief or stop and ask.

## 3. The clean-tree gate

- `git status` must be clean before rebase, reset --hard, cherry-pick, or bisect.
- `git reset --hard` destroys uncommitted work and the reflog cannot recover it. Commit or stash first.

## 4. The force-push gate

- `--force-with-lease` only. Never `--force`.
- If `--force-with-lease` is rejected, stop and report. Someone else pushed; do not escalate.

## 5. The conflict gate

- Read every conflicted file with `muse.read` before resolving. Never guess.
- After resolving, re-run the project's checks before continuing if code (not only text) was touched.

## 6. The bisect gate

- Test script verified on both bounds (known-good says good, known-bad says bad) before the bisect starts.
- `git bisect reset` after every bisect, verified with `git status`.

## 7. The surgery gate (filter-repo)

- Explicit approval + mirror backup + fresh clone in `/tmp` + verification (`git log --all -- <path>` and `git log -S '<secret>'` both empty) before any push.
- Rotating a scrubbed secret is part of the job, not an afterthought — report it.

## 8. The verification gate

- Every run ends with `git status`, `git log --oneline -10`, and `git diff --stat` (plus `git worktree list` / `git submodule status` when those phases ran).
- A failed gate means the run is not finished.

## 9. Submodule removal checklist

1. `git submodule deinit -f <path>`
2. `git rm <path>` (removes the worktree entry and the `.gitmodules` entry)
3. `rm -rf .git/modules/<path>`
4. Commit, then `git status` — clean, and `git submodule status` no longer lists it.

## 10. Expiry honesty

- Reflog: unreachable entries expire after 30 days, reachable after 90 days, by default.
- A recovery older than that is uncertain — say so; try `git fsck --lost-found` and report the result honestly.
