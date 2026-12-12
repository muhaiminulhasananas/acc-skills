---
name: ecc-recipes
description: Match a described job to a proven multi-step agent workflow recipe — the sequence of stages, who does each, and the condition that ends it — or browse the available recipe families. Advisory only; it plans the route, it does not run the job. Use when someone asks how to structure a task (build an MVP, fix a defect, run a refactor, review a release), which workflow fits, or wants the catalog of recipes. Not for executing the task itself or documenting a single command.
---

# Agent Workflow Recipes

A recipe answers three questions before work starts: what stages, in what
order, and when do we stop? Picking the shape up front prevents the two
classic failures — improvising a pipeline mid-task, and looping forever
because nobody defined "done".

## First principle: read the live inventory

Command and skill sets change. Never quote counts, names, or membership from
memory. List what is actually installed (the commands/skills directories of
the current setup), group by shared prefix or purpose, and classify from
that list. Anything that fits no family goes under "standalone tools" with a
one-line job description rather than being forced into a group.

## Recipe families worth recognising

- **Gated pipeline** — research → plan → test-first build → review → commit,
  with a checkpoint between stages. Default for features and defect fixes.
- **Spec-to-ship pipeline** — product brief → technical plan → implementation
  → pull request. For work that starts as a vague idea, not a ticket.
- **Parallel epic** — decompose a large effort into independent units, claim
  and validate them concurrently, then integrate. Only when units genuinely
  don't share files or state.
- **Generator/evaluator loop** — one agent builds, a separate one grades
  against a rubric, iterate. For quality-bar work (UI, writing, design).
- **Autonomous loop** — a managed repeating run with monitoring. Powerful and
  expensive; never recommend it without a hard bound (below).
- **Per-language triad** — test, build/fix, review commands for one stack.
  The small, fast option for a scoped change in a known codebase.
- **Learning loop** — capture what worked, distil it into reusable guidance,
  prune what is stale. Runs after delivery, not instead of it.

## Workflow

1. **Restate the job in one sentence.** If you cannot, ask one clarifying
   question — recipe choice depends on it.
2. **Read the live inventory** and note which families are actually present.
3. **Pick one primary family, at most one alternative.** Justify each in a
   single line tied to the job ("gated pipeline: the fix touches auth, so
   review must be a separate stage").
4. **Write the run-order**: each step, its input, its output, and the gate
   that must pass before the next step starts.
5. **State the stop condition explicitly** — tests green plus review pass,
   rubric score at threshold, N consecutive clean runs, or single-shot.
6. **Point to the docs** for each step so the user can read before running.

## Catalog mode

With no job described, output the families found in the live inventory:
members, one-line purpose, typical run-order, and the total count — then
invite a job description for a matched recipe. Do not pad the catalog with
families that are not installed.

## Cost guardrail for loops

Any self-repeating recipe needs two stop conditions: a success signal *and*
a backstop (max iterations, max spend, or wall-clock limit), whichever hits
first. Warn plainly that an unbounded loop burns budget while looking busy.

## Examples

- "Fix a flaky payment test" → gated pipeline, defect variant: reproduce →
  isolate → failing test → fix → review. Stop: test passes 10/10 runs and
  review approves. Not an autonomous loop; the job is one defect.
- "Build the whole app from this brief, hands-off" → spec-to-ship to produce
  the plan, then generator/evaluator units inside a bounded loop. Stop: all
  units pass review twice consecutively, or 20 iterations, whichever first.
- "Just tell me what's available" → catalog mode, from the live listing.

## Pitfalls

- Recommending a heavyweight pipeline for a one-file change.
- Parallelising units that edit the same files; integration pain eats the gain.
- A stop condition like "when it looks good" — unmeasurable, therefore absent.
- Executing the recipe when only advice was asked for, or vice versa.

## Verification gate

Before delivering: every named step exists in the live inventory, the
run-order has no step whose input nobody produces, and the stop condition
could be checked by a third party without asking the author.


## Live inventory: where to look

Resolve the commands directory — first that exists wins — then list names;
never hardcode counts or membership, because the command set changes:

```bash
for D in "$HOME"/.claude/plugins/marketplaces/ecc/commands \
         "$HOME"/.claude/plugins/cache/ecc/ecc/*/commands \
         ./commands ./.claude/commands "$HOME"/.claude/commands; do
  [ -d "$D" ] && CMD_DIR="$D" && break
done
[ -z "${CMD_DIR:-}" ] && { echo "No ECC commands directory found."; return 1; }
find "$CMD_DIR" -maxdepth 1 -name '*.md' -exec basename {} .md \; | sort
```

Optionally read `manifests/install-*.json` for richer grouping; use the
smallest set of reads that answers the question. This skill fills the gap
between a flat command catalog (`ecc-guide`: lists commands and docs) and a
single-prompt matcher (`prompt-optimizer`): it adds family grouping,
run-order, and a stop condition. Argument shape: a workflow description, or
empty to list all.

## Family classification rules (prefix → meaning → run-order)

| Prefix | Meaning | Typical run-order |
|---|---|---|
| `orch-*` | gated research/plan/TDD/review/commit per task type | pick one by task kind; it runs its own phases |
| `multi-*` | multi-model workflow | `multi-plan` → `multi-execute` → review, or `multi-workflow` end-to-end |
| `prp-*` | PRD → plan → implement → PR | `prp-prd` → `prp-plan` → `prp-implement` → `prp-commit` → `prp-pr` |
| `epic-*` | large multi-unit epic, parallel | `epic-decompose` → `epic-claim` → `epic-validate` → `epic-review` → `epic-unblock` → `epic-sync` → `epic-publish` |
| `loop-*` | managed autonomous loop + monitor | `loop-start <pattern>`, watch with `loop-status` |
| `gan-*` | generator/evaluator loop | `gan-build` (code) or `gan-design` (UI); self-looping |
| `*-build`/`*-review`/`*-test` | per-language CI triad | `<lang>-test` (TDD) → `<lang>-build` (fix) → `<lang>-review` |
| `hookify-*` | behaviour-hook management | `hookify` → `hookify-list` → `hookify-configure` |
| `learn`/`instinct-*`/`evolve`/`promote`/`prune` | continuous learning | `learn` → `instinct-status` → `evolve` → `promote` |
| singletons | `santa-loop`, `plan`, `plan-prd`, `pr`, `code-review`, `checkpoint`, … | standalone or glue between groups |

Anything matching no prefix rule is listed under singletons with its
one-line description — classification rules are stable, membership is read
live every run.

## Modes and output template

Catalog mode (no description): family table with member counts, members,
one-line meaning, typical run-order; end with the total command count and an
invitation to describe a workflow. Match mode: restate the workflow in one
sentence, pick the best one or two families with a one-line why each, give
the exact run-order, an explicit stop condition (max runs, completion
signal, review passes, single-shot), and where to read
(`commands/<name>.md`, or `/ecc-guide <name>`). Advisory only — print the
plan, never run the matched commands.

```text
Workflow: <one-sentence restatement>
Best fit: <family> — <why>   (Alt: <family> — <why>)
Run-order:
  /<cmd1>  # job
  /<cmd2>  # job
  STOP when: <condition>
  WARNING (autonomous loops only): unbounded loops burn subscription/credits;
  add a max-iteration or max-cost backstop beside the completion signal.
Read full docs: commands/<cmd1>.md (or /ecc-guide <cmd1>)
```

Examples: "plan a whole app upfront, then auto-build with adversarial review
until done" → `loop-*` wrapping `gan-*`/`santa-loop`: `plan-prd` →
`loop-start rfc-dag --mode safe` → monitor `loop-status`; stop when all
units pass review N consecutive times, with a max-iteration backstop. "Fix a
bug in my Go service" → `orch-fix-defect` (reproduce, fix, review, commit),
alt `go-test` → `go-build` → `go-review`; stop when the regression test is
green and review passes. Route away when: the user wants the task done now
(run the command), deep docs for one command (`ecc-guide`), or a prompt
rewritten (`prompt-optimizer`).
