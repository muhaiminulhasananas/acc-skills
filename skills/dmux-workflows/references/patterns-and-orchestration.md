# dmux patterns and orchestration in detail

dmux is a tmux-based pane manager for AI agent harnesses: press `n` to create
a pane with a prompt, `m` to merge pane output back to the main session.
Supported harnesses include Claude Code, Codex, OpenCode, Cline, Gemini, and
Qwen. Install from its repository (github.com/standardagents/dmux) after
reviewing the package — don't run unreviewed install scripts. Activate for
parallel sessions, cross-harness coordination, divide-and-conquer tasks, or
"run in parallel / split this work / use dmux / multi-agent".

Quick start: run `dmux`, press `n` per pane and type each prompt (e.g.
"Implement the auth middleware in src/auth/", "Write tests for the user
service", "Update API documentation"), let each pane run its own session,
press `m` to merge results back.

## The five patterns

1. **Research + implement.** Pane 1 researches (rate-limiting best practices,
   library comparison) and writes findings to a file
   (`/tmp/rate-limit-research.md`); Pane 2 starts a basic token-bucket
   implementation in parallel; merge findings into Pane 2's context and
   refine. Works because the first implementation slice doesn't depend on
   the research outcome — if it does, this pattern wastes a pane.
2. **Multi-file feature.** Schema/migrations, API endpoints
   (`src/api/billing/`), dashboard UI in three panes; merge all, integrate in
   the main pane. Pre-agree the interfaces (schema fields, endpoint shapes)
   in each prompt, or integration becomes the real task.
3. **Test + fix loop.** Watcher pane runs the suite in watch mode and
   summarises failures; fixer pane fixes from that output. Give the fixer
   the actual error text, not "tests are failing".
4. **Cross-harness.** Different tools for different strengths: Claude Code
   security review of auth, Codex refactor of utilities, Claude Code E2E
   tests for checkout — same repo, disjoint concerns.
5. **Review pipeline.** Parallel perspectives on one target: security,
   performance, test-coverage gaps over `src/api/`; merge into one report,
   deduplicating overlapping findings yourself.

Prompt-writing rule for every pane: scope (paths), deliverable (files or a
report), constraints (don't touch X), and how to report done. A pane prompt
that could be read two ways will be, differently, by each pane.

## Ground rules

Independent tasks only — never parallelise dependents. Clear boundaries:
distinct files or concerns per pane. Merge strategically: review pane output
before merging, don't bulk-accept. Git worktrees for conflict-prone work.
Resource awareness: each pane is a full agent session burning tokens; keep
total panes under 5–6. Decision check before spawning: if merging will take
longer than doing it serially, don't parallelise.

## Worktree isolation

```bash
git worktree add -b feat/auth ../feature-auth HEAD
git worktree add -b feat/billing ../feature-billing HEAD
# Pane 1: cd ../feature-auth && claude
# Pane 2: cd ../feature-billing && claude
git merge feat/auth
git merge feat/billing
git worktree remove ../feature-auth   # clean up when merged
```

Worktrees share one `.git`, so branches are visible everywhere; uncommitted
work in the main checkout is *not* in the worktree — commit or seed it first
(see `seedPaths` below). Two panes in the same worktree is just two agents
editing one tree: the failure mode worktrees exist to prevent.

## Helper: scripted worktree orchestration

For repeatable runs, a helper script can create one branch-backed worktree
per worker from a JSON plan, optionally overlay `seedPaths` from the main
checkout, write per-worker `task.md` / `handoff.md` / `status.md` under
`.orchestration/<session>/`, start a tmux session with one pane per worker,
launch each command, and leave the main pane free for the orchestrator.
Resolve the script from a reviewed, explicitly authorised checkout and fail
loudly if absent:

```bash
ECC_ROOT="${CLAUDE_PLUGIN_ROOT:-${CLAUDE_CONFIG_DIR:-$HOME/.claude}}"
[ -f "$ECC_ROOT/scripts/orchestrate-worktrees.js" ] || {
  echo "orchestration scripts not found (set CLAUDE_PLUGIN_ROOT)" >&2; exit 1; }
node "$ECC_ROOT/scripts/orchestrate-worktrees.js" plan.json --execute
```

Plan shape:

```json
{
  "sessionName": "skill-audit",
  "baseRef": "HEAD",
  "launcherCommand": "codex exec --cwd {worktree_path} --task-file {task_file}",
  "workers": [
    { "name": "docs-a", "task": "Revise skills 1-4; leave handoff notes." },
    { "name": "docs-b", "task": "Revise skills 5-8; leave handoff notes." }
  ]
}
```

Use `seedPaths` when workers need dirty/untracked local files not yet in
`HEAD` (orchestration scripts, draft plans, docs):

```json
{
  "sessionName": "workflow-e2e",
  "seedPaths": ["scripts/orchestrate-worktrees.js",
                "scripts/lib/tmux-worktree-orchestrator.js",
                ".claude/plan/workflow-e2e-test.json"],
  "launcherCommand": "bash {repo_root}/scripts/orchestrate-codex-worker.sh {task_file} {handoff_file} {status_file}",
  "workers": [{ "name": "seed-check",
                "task": "Verify seeded files are present before starting work." }]
}
```

Treat plan files as code: launcher commands execute in panes, so review a
plan you didn't write before `--execute`. Verify a run by reading each
worker's `status.md`/`handoff.md`, not by assuming pane silence means done.

## Choosing the tool

| Tool | What it does | When |
|---|---|---|
| dmux | tmux pane management for agents | parallel sessions you watch/steer |
| Superset | terminal IDE for 10+ parallel agents | large-scale orchestration |
| Claude Code Task tool | in-process subagent spawning | programmatic parallelism in one session |
| Codex multi-agent | built-in agent roles | Codex-specific parallel work |

## Troubleshooting

Pane not responding → switch to it directly or inspect with
`tmux capture-pane -pt <session>:0.<pane-index>`. Merge conflicts → worktree
isolation next time; resolve in the main pane, not inside a worker pane.
High token usage → fewer panes; each is a full session. tmux missing →
`brew install tmux` (macOS) / `apt install tmux` (Linux). A pane stuck on an
approval prompt looks identical to a pane thinking — check before waiting.
