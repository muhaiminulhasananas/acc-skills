---
name: subagent-driven-development
description: "Execute an implementation plan with one fresh subagent per task, a review gate after each task, and a whole-change review before integration. Use when a written plan has mostly independent tasks — code, docs, or a multi-part deliverable — and each task deserves its own fresh context. Do NOT use for a single quick fix, a one-line change, tightly coupled work where every task rewrites the same files, or when the user chose inline execution."
---

# Subagent-Driven Development (Muse)

Execute a plan by dispatching a fresh implementer subagent per task, reviewing
each task before it counts as done, and integrating only verified work.
One agent per task, fresh context per agent, integration afterwards.

**Why subagents:** each implementer gets exactly the context its task needs
and nothing else — no session history, no other tasks' half-finished state.
That keeps it focused, keeps your own context free for coordination, and
means a bad task contaminates one agent, not the whole run.

**Core principle:** split cleanly → brief precisely → implement in fresh
context → review every task → integrate in dependency order → final review.
A task is done only when its review is clean, not when its agent says so.

## When to use

- You have a written implementation plan (from writing-plans, or the user's
  own plan) with tasks that are mostly independent.
- The work is non-trivial: several tasks, several files, or real risk if a
  task is done wrong — a feature, a refactor, a document set, a multi-part
  build (for example a ShopExample feature, a ExampleApp change, or a set
  of HSC Chemistry packs in Bengali).
- Subagents are available and the user did not choose inline execution.

## When NOT to use

- A single quick question, a read-only lookup, or a one-line fix — just do it.
- Tasks are tightly coupled: every task rewrites the same files or the same
  shared state. Use executing-plans (inline) instead, or re-split first.
- No written plan exists — brainstorm or plan first; never dispatch agents
  against a vague idea.
- The user explicitly asked to skip subagents or to do it inline.

**vs. inline execution:** fresh context per task and a review after each task,
instead of one context doing everything with one review at the end. It costs
a fresh context per task and per review; inline costs one context plus one
final reviewer. Both share the same plan and ledger and never pause between
tasks.

## Phases — one subagent per phase, one agent per task

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Split & plan | `skills/split-and-plan/SKILL.md` | Decompose the plan into independent tasks, run the preflight conflict scan, write one brief per task, set the integration order, create the ledger |
| 2. Implement | `skills/implement/SKILL.md` | The implementer brief: one fresh agent per task, with done criteria, test evidence, and a report file |
| 3. Review & fix | `skills/review-and-fix/SKILL.md` | Task reviewer brief, scoped re-reviewer brief, and the fix loop (max 5 rounds, then adjudicate) |
| 4. Integrate & finish | `skills/integrate-and-finish/SKILL.md` | Integration in dependency order, conflict handling, whole-change final review, one fix wave, rulings roll-up |

Dispatch: `subagent.spawn`, one call per agent, brief = the sub-skill file
path + the full task context (subagents do not inherit your context, so put
everything they need in the brief). Sequential phases wait for the previous
handoff. Phase 2 is the exception: independent tasks dispatch in the same
turn, in parallel — see "Parallel dispatch" below. Do not poll for results;
results arrive as handoffs. A subagent's "success" report is never evidence
on its own — verify its output yourself (phase 3) before the next step.

## The run contract — fixed, every run

1. **Workspace first.** Before dispatching anything, create the run
   workspace: `~/workspace/<project>/sdd/<plan-slug>/` with
   `progress.md` (the ledger), `briefs/task-N-brief.md` (one per task),
   `reports/task-N-report.md` (one per task), `reviews/` (review packages).
   The ledger's first line is `# SDD ledger — plan: <plan file path>`.
   The ledger is the recovery map: after any interruption, trust the
   ledger and `git log` over your own recollection. Never re-dispatch a
   task whose ledger line says `complete`.
2. **Read the plan and the spec once.** The spec is the binding authority;
   the plan is its argument; conflicts resolve against the spec. A plan
   with no reachable spec gets a ledger note saying so — rulings made
   without one are provisional.
3. **Record BASE before each task** (`git rev-parse HEAD` via `muse.exec`,
   or "no git repo — file snapshot" if the work is not in git). The review
   package and fix-round diffs need it. Never use `HEAD~1` for a
   multi-commit task — it silently drops all but the last commit.
4. **Briefs are files, never pasted history.** Hand each agent a brief file
   path, not the whole plan and never accumulated summaries of earlier
   tasks. Exact values (numbers, strings, signatures, test cases) live
   only in the brief. A dispatch carries: (a) one line on where the task
   fits, (b) the brief path — "read this first, it is your requirements,
   use its exact values verbatim", (c) interfaces and decisions from
   earlier tasks the brief cannot know, (d) your resolution of any
   ambiguity you noticed, (e) the report-file path and the report contract.
5. **No agent spawns agents.** Implementers never dispatch helpers or
   reviewers; reviewers never dispatch second opinions. Review arrives
   from you, after the report. A worker-spawned reviewer duplicates the
   task review at full cost and its verdict counts for nothing — flag it
   in the ledger if it happens.
6. **Verification before merging.** Nothing integrates until its task
   review is clean (or every open finding is parked with a ruling at the
   fix-loop cap). Test evidence in the report is a claim until the
   reviewer checks it against the diff.
7. **Ledger every step.** Completion lines, fix rounds, rulings, parked
   findings, deferred minors — all in `progress.md`, in the same message
   as the bookkeeping that produced them.

## Task splitting rules (phase 1 enforces these)

- **One responsibility per task.** A task does one thing, touches a named
  set of files, and has done criteria you can check without judgment
  calls ("14/14 tests pass, output pristine" — not "looks good").
- **MECE:** tasks are mutually exclusive (no two tasks own the same file
  range or the same behaviour) and collectively exhaustive (together they
  deliver the whole plan). Overlap found in preflight is a ruling before
  dispatch, not a surprise during integration.
- **Small enough to hold in one context:** a task that needs more than
  ~5 files or a design decision of its own is split again, or escalated
  to the user as a plan defect.
- **Same-shape batching:** several small edits of the same kind across
  files (one-line fix, constant change, field addition) go in ONE brief
  to ONE agent and are reviewed as one unit — not one agent per line.
- **Done criteria in every brief:** the exact test command, the expected
  result, the files that must change, and what must NOT change.

## Parallel dispatch — when it is safe, and when it is not

Parallel is the point of this skill, and also its main failure mode.
Dispatch tasks in parallel **only** when all of these hold:

- **Disjoint files:** no two parallel tasks write the same file, and
  neither writes a file the other reads as input.
- **No shared interface in flight:** neither task defines an interface
  (function signature, data shape, API contract, document structure)
  the other consumes. If task B consumes what task A produces, B waits
  for A — that is a sequence, not a parallel pair.
- **No shared state:** no shared test fixtures, no shared config, no
  shared branch state both agents would commit against.

If any condition fails, run those tasks sequentially in dependency order.
When in doubt, sequence them — a sequential run that works beats a
parallel run that conflicts. Phase 1's independence test (in
split-and-plan) produces the parallel groups; never improvise a parallel
group mid-run without re-running the test.

**Parallel mechanics:** dispatch all agents in the group in the same turn
(one `subagent.spawn` per task). While they run, do local work — ledger
updates, the next review package, reading reports. Never poll with short
timeouts, and never sit in one silent open-ended wait: when genuinely
idle, wait in bounded stretches (five to ten minutes), post one line of
status between stretches, and reconcile live children — list them, chase
any that finished without reporting. A stuck or lost child must be
noticed within minutes, not at the end of the session.

**If parallel agents conflict anyway** (same file edited, divergent
interfaces, a commit that no longer applies): stop the group, keep the
first-completed task's work, re-brief the conflicting task(s) with the
winning interface as a fixed constraint, and re-dispatch sequentially.
Ledger the conflict and the ruling. Never merge conflicting work by hand
in your own session — hand-merged work skips review.

## The task loop (per task, in order)

1. **Dispatch the implementer** — `skills/implement/SKILL.md` as the
   brief, with the task brief path, the report path, and the base commit.
2. **Handle the report** — four statuses, handled per review-and-fix:
   `DONE` → review. `DONE_WITH_CONCERNS` → read the concerns; if they
   touch correctness or scope, resolve before review, else note and
   review. `NEEDS_CONTEXT` → supply the missing context and re-dispatch.
   `BLOCKED` → change something before retrying (more context, a more
   capable approach, a smaller split, or a ruling correcting the plan) —
   never force the same agent to retry unchanged.
3. **Review the task** — dispatch the task reviewer with three paths
   (brief, report, review package) plus the global constraints copied
   verbatim. Both verdicts are required: spec compliance AND quality.
   Implementer self-review never replaces it.
4. **Fix loop, if triggered** — spec ❌, any Critical/Important finding,
   or a confirmed ⚠️ gap. Max 5 rounds per task: rounds 1–3 resume the
   original implementer; rounds 4–5 use a fresh implementer and say so
   ("a prior implementer attempted this N times; you own it now — read
   the report file for what was tried"). Every round ends with a scoped
   re-review of the fix diff only. At the cap, adjudicate: park with a
   ruling, or rule on the smallest change that unblocks dependent work.
   Minor findings never enter the loop — ledger them as deferred for the
   final review. Never fix findings yourself in your own session: your
   context stays clean for coordination, and controller fixes skip review.
5. **Complete the task** — append to the ledger
   `Task <N>: complete (commits <base7>..<head7>, review clean)` or
   `Task <N>: complete (commits <base7>..<head7>, <K> parked)`, and move
   on. Never move on while Critical/Important findings are open and
   neither fixed nor parked-with-ruling at the cap.

## Integration order (phase 4)

Integrate in dependency order, not dispatch order: foundations first
(shared types, interfaces, config), then consumers, then the pieces
that touch everything (docs, index pages, wiring). The ledger's
integration order comes from phase 1; if a task's review parked a
finding a later task builds on, that finding is load-bearing — rule on
it before the dependent task integrates, never silently. See
integrate-and-finish for the conflict procedure and the final review.

## Rulings, not stalls

A running plan does not wait on a human. Conflicts, ambiguities, plan
defects, a cap you would have asked to exceed — decide them. The spec is
the binding authority, the plan is its argument, and your judgment
settles what neither answers. Record every decision in the ledger as
`Ruling: <what you decided> — <why> — <what it costs if wrong>`, and
keep going. A wrong ruling costs rework the user can see and undo; a
session parked on a question costs their whole day and buys nothing.

Four things stop you, and only these: an irreversible or destructive
operation; a security-sensitive action; a side effect outside this work
(a merge, a push to a shared branch, a publish); and a plan so broken
that every path forward is a guess. For those, stop and ask.

## Continuous execution

Do not pause to check in between tasks. Execute all tasks from the plan
without stopping. "Should I continue?" prompts and progress summaries
waste the user's time — they asked you to execute the plan, so execute it.
Narrate at most one short line between tool calls; the ledger and the
tool results carry the record.

## Finish

- Final whole-change review (phase 4) on the most capable effort
  available, with the ledger's deferred minors and parked lines in front
  of it. One fix wave only, then one scoped re-review, then adjudicate
  residuals the same way as the fix-loop breaker.
- Collect every `Ruling:` line from the ledger into the final message
  under "Rulings I made", in order, each with what it costs if wrong.
  A ruling that dies with the workspace was a decision made in secret.
- Report what was built, what was verified and how, in the user's
  language — Bengali for study/exam work. Lead with the result.
- Clean up the run workspace only after the final review is clean and
  its fixes are merged; the git history is the record now.

## Rules that never bend

- Understand before building. Plan before dispatching. Test before
  claiming. Evidence before assertions. A report is a claim; the diff
  and the review are the evidence.
- Never claim a task is done on an agent's word alone. Never skip a task
  review because the work looks simple. Never skip the re-review after a
  fix, however small the fix was.
- Never silently discard a finding. Park it with a ruling, fix it, or
  ledger it as deferred for the final review — those are the only exits.
- Never pre-judge a reviewer: no "do not flag", "don't treat X as a
  defect", "at most Minor", or "the plan chose" in a review brief. If
  you believe a finding would be a false positive, let the reviewer
  raise it and adjudicate it in the loop.
- Approval before any outward action (email, message, post, publish,
  merge, push to a shared branch). No passwords or tokens in chat or in
  any skill file, ever. Token discipline: never pad work, never fake
  results, explicit stop conditions.
- A skill applies whenever the task matches it — using it is not
  optional, and "I remember how it works" is not a reason to skip
  reading the current version.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "Close enough on spec compliance" | Reviewer found spec gaps = not done. Fix or hit the cap and adjudicate — those are the only exits. |
| "I'll fix it myself, dispatching is overhead" | Controller fixes pollute your context and skip review. Resume the implementer. |
| "One more round will converge" | Past the cap, rounds don't converge — the failure is structural. Adjudicate and route. |
| "The reviewer will just find something new anyway" | Scoped re-reviews verify fixes; they cannot wander. New findings on untouched code go to the ledger, not the loop. |
| "This finding is obviously wrong, I'll drop it" | You adjudicate only at the cap, and every ruling is a ledger entry. Silent discards are forbidden. |
| "The fix was small, skip the re-review" | Unreviewed fixes are how regressions land. Every round ends with a scoped re-review. |
| "Reviews slow the loop down" | The loop without reviews is just unverified churn. Reviews are the loop's brakes and steering. |
| "Ledger bookkeeping is overhead" | The ledger is what survives interruption. Runs without one have re-dispatched entire completed task sequences. |
| "Parallel tasks can't conflict — they're independent" | Independence is a test result, not an assumption. If they conflict, sequence the re-dispatch. |
| "The implementer spawned its own reviewer — free extra assurance" | It's a duplicate seat reviewing the same diff; the task review is the gate. Flag it, don't count it. |

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one implementer per task
  (parallel groups in the same turn); one reviewer per task; one
  re-reviewer per fix round; one final reviewer.
- `muse.exec` — `git rev-parse HEAD`, `git log --oneline`, `git diff
  --stat`, `git diff -U10` to build review packages as files; never
  paste a diff into your own context or into a dispatch.
- `muse.read` / `muse.write` — briefs, reports, review packages, ledger.
- `muse.memory_search` — check what is already known before scoping a
  task; the user's own records outrank a web guess.
- No bash scripts ship with this skill: the original's `sdd-workspace`,
  `task-brief` and `review-package` scripts are replaced by the explicit
  file layout above and the `git` commands in the review-and-fix
  sub-skill, so the run works in any Muse workspace, git or not.
