# Loop patterns 4–6, de-sloppify, choosing, anti-patterns

## 4. Continuous PR loop

An agent iterates on a branch/PR over hours or days: implement a slice,
run tests/CI, fix, commit, repeat until a completion signal or budget
ends. Typical controls (flag names vary by implementation):

| Control | Meaning |
|---|---|
| `--max-runs N` | Stop after N successful iterations |
| `--max-cost $X` | Stop after spending $X |
| `--max-duration 2h` | Stop after elapsed time |
| `--merge-strategy squash\|merge\|rebase` | How iterations land |
| `--worktree <name>` | Parallel execution via git worktrees |
| `--disable-commits` | Dry-run: no git operations |
| `--review-prompt "..."` | Reviewer pass per iteration |
| `--ci-retry-max N` | Auto-fix CI failures (default small, e.g. 1) |

### Cross-iteration context: shared notes file

Context windows reset; the notes file persists. Keep a
`SHARED_TASK_NOTES.md` (or equivalent) the loop reads at iteration start
and updates at iteration end:

```markdown
## Progress
- <what is done, with commit/PR references>
## Next Steps
- <ordered remaining work>
## Blockers / Decisions
- <failures seen, approaches ruled out, decisions taken and why>
```

Without this, each iteration re-derives state from the diff and repeats
dead ends. With it, a human can also steer mid-flight by editing the file.

### CI failure recovery and completion

On CI failure: fetch logs, classify (flake vs real), attempt bounded
auto-fix (`--ci-retry-max`), then stop and report rather than thrashing.
Completion signal must be external and checkable: all acceptance criteria
verified + CI green + reviewer pass clean — not the agent declaring
itself done. Cost/time/run caps are hard stops checked between
iterations, and the loop reports spend per iteration.

Parallel variant: multiple loops in separate git worktrees on disjoint
file sets, merging through PRs; overlapping scopes serialise.

## 5. De-sloppify pattern (add-on cleanup pass)

Problem: implementer agents over-produce — tests that verify the type
system (`typeof x === 'string'`), defensive checks for guarantees the
types already give, tests of framework behaviour, error handling that
obscures the code. Telling the implementer "don't write unnecessary
tests" backfires: negative instructions make it hesitant about *all*
testing, legitimate edge cases get skipped, quality degrades
unpredictably.

Solution: separate pass, separate context. Step 1 implement (let it be
thorough). Step 2 de-sloppify: a fresh agent briefed only to remove
redundant tests, dead code, and over-defensive checks while keeping the
suite green. In a loop, run de-sloppify after each implementer iteration
or before each PR. Key insight: generation and pruning are different
cognitive modes; one prompt cannot optimise both.

## 6. RFC-driven DAG orchestration (Ralphinho-style)

For large features decomposed from an RFC/spec into work units with real
dependencies, executed by parallel agents with a merge queue.

- **Decomposition**: split the RFC into few, cohesive units; minimise
  cross-unit file overlap (merge risk), keep tests *with* implementation
  (never separate "implement X" and "test X" units), dependencies only
  where a real code dependency exists.
- **Complexity tiers** size the pipeline per unit:

| Tier | Stages |
|---|---|
| trivial | implement → test |
| small | implement → test → code-review |
| medium | research → plan → implement → test → PRD-review + code-review → review-fix |
| large | medium + final-review |

- **Separate context windows per stage** eliminate author bias: the
  reviewer never saw the implementer's reasoning, only the spec and diff.
  Typical model assignment: research/test/PRD-review on a fast model,
  plan/code-review/final-review on a deep model, implement/fix on a
  coding-specialised model.
- **Merge queue with eviction**: non-overlapping units land speculatively
  in parallel; overlapping units land one-by-one with rebase. A unit that
  fails post-merge verification is evicted and its dependents paused;
  conflict reports ("MERGE CONFLICT — resolve before next landing") halt
  the queue rather than letting conflicts compound.
- **Worktree isolation**: each unit works in its own git worktree/branch;
  data flows between stages via files (context doc, plan, review notes),
  not shared context.
- **When earned**: multiple interdependent units, parallel implementation
  genuinely needed, merge conflicts likely, RFC already written. Single-
  file change or quick iteration → simpler pattern, always.

## Choosing the right pattern

| Signal | Choice |
|---|---|
| Scripted daily steps, CI integration | Sequential pipeline |
| Exploration, debugging dialogue | Persistent REPL |
| Many similar artefacts from a spec | Parallel generation |
| Multi-day feature, CI-gated | Continuous PR loop |
| Any implementer output | + de-sloppify pass |
| Large RFC, interdependent parallel units | RFC-driven DAG |
| One-off task | No loop at all |

Combining patterns is normal: REPL to write the spec, pipeline to
implement, de-sloppify to clean, PR loop to harden, DAG only when the
work outgrows one branch.

## Anti-patterns

- Loop with no budget/stop condition; agent grading its own homework.
- State only in context (lost on compaction/restart) instead of files.
- Parallel agents on overlapping files without worktrees/merge queue.
- Negative-instruction quality control instead of a cleanup pass.
- Auto-merge without independent verification (tests + review + CI).
- Retrying CI failures unboundedly; flaky-test blindness.
- Orchestration heavier than the task (DAG for a typo fix).
- Credentials/permissions broader than the loop's job; unattended loops
  get least-privilege tool access and sandboxed execution.

## Attribution / references

Pattern names credit their originators where known: Ralphinho (enitrat),
Infinite Agentic Loop (disler), Continuous Claude (AnandChowdhary),
NanoClaw-style REPL and verification loops from the ECC project. Credit
in docs; implement in your own code.

## Verification gate

Before unattended running: dry-run one iteration with commits disabled;
confirm stop conditions trigger (set a tiny cap and watch it stop);
confirm notes/state files update; confirm verification gate can fail the
loop; confirm spend reporting. Then raise caps deliberately.
