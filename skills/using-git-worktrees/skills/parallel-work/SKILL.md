---
name: parallel-work
description: "Use once worktrees exist and parallel work starts: dispatch one agent per worktree, enforce one branch per worktree, keep agents inside their own directory, and forbid force-pushes from any worktree."
---

# Parallel Work (Using Git Worktrees, Phase 3)

Your job: run several agents at once without them clobbering each other.
One agent per worktree, one branch per worktree, and every agent stays
inside its own directory for the whole task.

## What you receive

The list of worktrees (path + branch each, from Phase 2), one task per
worktree, and the shared goal they serve.

## Steps

### 1. Assign one agent per worktree — fan out in one turn

Dispatch with `subagent.spawn`, one agent per worktree, all in the same turn.
Each brief carries:

- The worktree's **absolute path** as its working directory — the agent
  works only there.
- Its **branch name** and the task it owns, with exact file paths.
- The rule: never `cd` out of the worktree, never edit files in the main
  checkout or in another agent's worktree.
- The return contract below.

Do not poll for results — handoffs arrive; acknowledge and wait. A
subagent's "success" report is never evidence on its own: verify its claims
(`git status`, `git log`, test output) inside its worktree before accepting
the work.

### 2. Enforce the branch rules inside every worktree

- **One branch, one worktree.** If an agent needs a different branch, it
  gets a different worktree (back to Phase 2). Never check out a second
  branch inside a worktree that already has one.
- **Never force-push from a worktree.** Agents push fast-forward only:
  plain `git push` (or `git push -u origin <branch>` the first time).
  `--force` and `--force-with-lease` are forbidden from worktree agents.
  If history must be rewritten, the agent stops and reports it; the rewrite
  happens once, in one place, with the user's explicit approval. This is
  the rule that protects parallel work: two agents force-pushing can
  silently discard each other's commits.
- **Pull before push, rebase only with approval.** If the remote branch
  moved, the agent reports the conflict instead of resolving it by force.
  `git pull --rebase` inside a worktree is allowed only when the branch is
  owned by that one agent and nothing else has pushed to it.
- **Commit early, commit in the worktree.** Uncommitted work is invisible
  to every other agent and is lost if the worktree is removed. Agents commit
  (or stash with a named stash) before reporting done.

### 3. Keep shared state out of the worktrees

- Worktrees share the object database but **not** untracked files, ignored
  files, `.env`, or `node_modules/`. An agent that needs a shared fixture
  copies it into its own worktree or reads it from a path outside all
  worktrees — never by writing into another worktree.
- Database files, local servers on a fixed port, and generated artefacts:
  one instance per worktree, on different ports/paths, or the agents will
  fight over the same file or port. Record the port/path per agent in the
  return.
- Never run `git worktree remove`, `prune`, or `git branch -D` while agents
  are still working — that is Phase 4, after every agent has reported done.

### 4. Handle a stuck or failed agent

- If an agent's worktree goes dirty in an unexpected way, do not clean it
  from outside. Ask that agent (or a fresh agent briefed with its worktree
  path) to commit or stash first.
- If an agent must be replaced, its worktree stays put — the replacement
  agent inherits the same path and branch, and starts by running
  `git status` and the baseline test to see where the work stands.
- If two agents' changes conflict at merge time, that is a merge decision
  for Phase 4, not a reason to force-push over one of them.

## Return contract

Return exactly this per agent, nothing else:

- **agent:** task / branch
- **worktree:** absolute path
- **status:** done / blocked / failed
- **commits:** commit hashes created in this worktree
- **tests:** test command + pass/fail counts, run inside this worktree
- **pushed:** yes (fast-forward, commit) / no + why
- **files-changed:** list, all inside this worktree
- **blockers:** anything that needs the user or Phase 4

## Rules that never bend

- One agent, one worktree, one branch. No exceptions.
- Never force-push from a worktree. Ever.
- Never edit outside your own worktree directory.
- Never remove or prune a worktree while its agent is still working.
- Never claim an agent's work is done until its tests were run in its own
  worktree and its commits are listed.
