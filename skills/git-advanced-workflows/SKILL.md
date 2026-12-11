---
name: git-advanced-workflows
description: "Use when cleaning commit history before a PR, porting a fix across branches, hunting the commit that broke something, recovering lost work, juggling several branches at once, managing submodules, or taming a huge or slow repository — interactive rebase, cherry-picking, bisect, reflog recovery, worktrees, submodules, and large-history surgery, with a safety snapshot before every rewrite and a verified result after it. Do NOT use for everyday commit, push, or pull — do those directly."
---

# Git Advanced Workflows (Muse)

Rebase, cherry-pick, bisect, recover, parallelise, and slim down Git history — without ever losing work. The spine is wshobson/agents' `git-advanced-workflows` (read in full 2026-11-16: SKILL.md + references/details.md), which is a solid command catalogue but a flat one: no safety discipline, no verification, no submodules, no large-history handling, and no Muse grounding. This version keeps its command knowledge and adds what it lacks: a mandatory safety snapshot before any rewrite, one dedicated agent per phase, fixed verification gates, a structured return schema, and rules grounded in Muse's real tools and the user's real repos.

## When to use

- Cleaning up commit history before a PR or a merge (squash, reword, reorder, drop, split).
- Porting a fix or feature commit to another branch (cherry-pick, including across release branches).
- Finding which commit introduced a bug (bisect, manual or automated).
- Recovering from a bad reset, a deleted branch, or a lost commit (reflog).
- Working on several branches at once without stashing/switching (worktrees), or managing a nested repo (submodules).
- A repository that is too big, too slow, or too old to work with comfortably (partial clone, filter-repo, LFS, sparse checkout, gc).
- Synchronising diverged branches and deciding rebase vs merge.

## When NOT to use

- Everyday `add` / `commit` / `push` / `pull` / `status` — do those directly, no skill needed.
- A one-line "what does `git rebase` do?" question — answer directly.
- Anything that needs a GitHub write (opening a PR, pushing to a shared branch) without the user's explicit approval — the skill prepares the local state; the outward action waits for him.

## Rules that never bend

1. **Safety snapshot first, every time.** Before any history rewrite, destructive reset, or filter-repo run, Phase 1 creates a backup branch (`backup/<date>-<task>`) pointing at the current HEAD and records the HEAD hash. No snapshot, no rewrite. If the snapshot fails, stop.
2. **Never rewrite shared history without explicit approval.** Rebasing, squashing, or force-pushing commits that are already pushed and that others may have pulled needs the user to say so explicitly. Local-only commits are fair game.
3. **`--force-with-lease` only, never `--force`.** A plain force push can silently overwrite a teammate's work. If `--force-with-lease` is rejected, stop and report — do not escalate to `--force`.
4. **`git reset --hard` never runs with uncommitted changes.** `git status` must be clean (or the changes stashed/committed) first, because `--hard` destroys uncommitted work and the reflog cannot recover it.
5. **Never claim what wasn't run or seen.** Every command the skill reports was actually run via `muse.exec` in the repo, and its output quoted or summarised. If a step was skipped, say so and why.
6. **Verify after every rewrite.** `git log --oneline`, `git status`, and `git diff` (plus the project's tests/build where they exist) run after each phase's change. A rewrite that is not verified is not finished.
7. **No secrets, ever.** No passwords, tokens, or PATs in chat, in skill files, or in any command. GitHub work uses the connected GitHub connector; pushing newer code from AI Studio happens from AI Studio, never by pasting a token here.
8. **Approval before any outward action.** Pushing, opening a PR, or touching a remote waits for the user's go-ahead. Local work proceeds freely.
9. **Explain in the user's language.** When he asks in Bengali, explain in Bengali script; keep command output in English as Git prints it.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; a phase's "success" report is never evidence on its own — verify the files and the repo state on disk before the next phase starts. Independent phases never run in parallel on the same repo: two agents rewriting the same history at once is how work gets lost.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Assess | `skills/assess/SKILL.md` | Snapshot repo state, classify the task, create the backup branch, set the plan and stop conditions |
| 2. Rewrite | `skills/rewrite/SKILL.md` | Interactive rebase (squash/reword/reorder/split/autosquash) and cherry-picking, with conflict handling |
| 3. Diagnose | `skills/diagnose/SKILL.md` | Bisect (manual and automated) to find the breaking commit; reflog recovery of lost work |
| 4. Parallel | `skills/parallel/SKILL.md` | Worktrees for multi-branch work; submodules (add/update/pin/troubleshoot) |
| 5. Scale | `skills/scale/SKILL.md` | Large histories: partial/shallow/sparse clones, filter-repo surgery, LFS, gc/repack; final verification and report |

Most tasks need only Assess + one working phase. Run all five only when the task genuinely spans them (e.g. slim a huge repo, then rebase the result). Never pad a small task with phases it doesn't need.

## Effort tiers — scale to the task

| Tier | When | Phases |
|---|---|---|
| quick | One operation, e.g. cherry-pick one commit, recover one deleted branch | Assess (light: state + snapshot) + the one working phase |
| standard | The default: clean a branch before a PR, bisect a regression, set up worktrees | Assess + the working phase(s) + Scale's verification step |
| deep | High-stakes or irreversible: rewriting pushed history, filter-repo on a repo with remotes, submodule restructuring | All relevant phases in order, with an explicit approval checkpoint before the irreversible step |

## Return schema (every run)

```text
Task: <what the user asked, in his words>
Repo: <path> @ <branch> <short HEAD hash>
Snapshot: backup/<name> @ <hash> (or "none needed — read-only task")
What changed: <commits rewritten / commits ported / commit found / work recovered / worktrees created / history slimmed>
Verification: <git log/status/diff output summary + tests run, if any>
Risks / open items: <e.g. "force-with-lease rejected — push not done", "reflog entries expire after 90 days">
Next step needing the user: <approval to push / PR / nothing>
```

## Worked examples

**Example 1 — standard tier.** the user: "Clean up my ExampleApp feature branch before the PR — squash the typo fixes." Assess snapshots `backup/2026-11-16-clean-pr`, confirms the commits are local-only, and plans an interactive rebase. Rewrite squashes the fixup commits (autosquash), rewords two messages, verifies with `git log --oneline` and a build, and reports the cleaned history. The push waits for the user.

**Example 2 — quick tier.** the user: "The hotfix on main needs to go to the release branch too." Assess confirms a clean tree and snapshots. Rewrite cherry-picks the hotfix commit onto the release branch, resolves no conflicts, verifies with `git log`, and reports. One phase, done.

**Example 3 — deep tier.** the user: "Something broke the build three weeks ago, find the commit." Assess sets the good/bad bounds from tags. Diagnose runs `git bisect run` with the build script, finds the first bad commit, and reports the hash, author, and diff — then stops. No history is rewritten at all.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file; sequential, never parallel on one repo.
- `muse.exec` — all git commands run here, in the repo directory, one logical step at a time so output can be checked before the next step.
- `muse.read` — read files involved in conflicts before resolving them; never guess at conflict content.
- GitHub connector (`/opt/hatch/bin/github`) — read-only repo/branch/PR state when the task needs the remote picture; never a substitute for the local repo.
- Artifact tools — write the final report as a document only when the user asked for a file.
