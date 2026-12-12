---
name: dmux-workflows
description: Coordinate parallel AI agent sessions with dmux (a tmux pane manager for agent harnesses) — workflow patterns for research-then-implement, multi-file features, test-fix loops, cross-harness work, and review pipelines, with git worktree isolation. Use when running several agent sessions at once.
---

# dmux Workflows

dmux puts multiple agent sessions in tmux panes so you can watch, steer, and merge their work. The tool manages panes; you still manage decomposition, isolation, and integration — that's where parallel work succeeds or collides.

## Ground rules

- **Isolate by worktree.** Agents editing the same checkout will overwrite each other. One git worktree + branch per agent; merge deliberately.
- **Brief completely.** Each pane gets a self-contained task: scope, paths, conventions, acceptance check, report format. Panes can't negotiate with each other.
- **Cap parallelism at review capacity.** Three agents you can review beat eight you skim.
- **One integrator.** Merging, conflict resolution, and final verification happen in the main pane/session, sequentially.

## Patterns

**Research → implement.** Pane 1 investigates (codebase exploration, options, risks) and writes findings to a file; Pane 2 implements from that file. Sequential dependency, parallel preparation: brief Pane 2 while Pane 1 runs.

**Multi-file feature.** Split by module boundary with interfaces frozen first. Each agent owns disjoint paths; shared files (config, types, migrations) are edited by one designated agent or in the integration step.

**Test + fix loop.** One agent writes/fails tests against the spec, another implements to green, alternating in rounds with the test output as the shared artifact. Cap rounds; if they oscillate, the spec is ambiguous — decide it yourself.

**Cross-harness.** Different harnesses (e.g. Claude Code, Codex, OpenCode) on the same problem for comparison, or each where it's strongest. Compare on the acceptance check, not on style; merge the winner, discard cleanly.

**Review pipeline.** Parallel reviewers with distinct lenses (correctness, security, performance, tests) over one diff; merge findings into a single deduplicated report with severity and file:line.

## Session hygiene

Name panes by task, keep a scratch file listing pane → branch → status, and snapshot progress (commit WIP in each worktree) before long pauses. When merging results back (dmux's merge action or manual), read the diff — agent summaries are claims, diffs are evidence. Clean up worktrees/branches after integration so stale panes don't resurrect old context.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| Agents overwriting each other | Shared working tree — split into worktrees |
| Divergent assumptions | Briefs lacked the shared interface/context |
| Merge conflict pile | Overlapping paths or long-lived branches — integrate earlier, smaller |
| Pane idle/blocked | Waiting on input or a decision — check in, don't assume progress |
| Context confusion after resume | Stale pane reused for a new task — start fresh |

## Verification gate

All branches integrated one at a time with tests green after each merge; no out-of-scope files in any diff; leftover worktrees/panes cleaned; final main state verified as a whole, not per-pane.

## Reference

Detailed patterns, worked examples, and edge cases: [references/patterns-and-orchestration.md](references/patterns-and-orchestration.md).
