---
name: agent-harness-construction
description: Design the harness around an agent — its tool set and action space, observation format, error-recovery contract, and context budget — so completion rates rise without changing the model. Use when defining or revising tools, trimming an overlapping tool set, fixing opaque tool output, or diagnosing why an agent loops, mis-calls tools, or gives up.
---

# Agent Harness Construction

An agent is a model inside a harness: the tools it may call, the results it
sees, the errors it must recover from, and the context it has to think in.
When completion rates disappoint, the harness is usually the cheaper and
more effective thing to fix. This skill is about shaping that environment
so a competent model can succeed reliably.

## The Four Levers

1. **Action space** — what the agent can do, and how clearly each action is
   distinguished from the others.
2. **Observations** — what each action returns, and whether the agent can
   tell success from failure and decide the next step.
3. **Recovery** — what happens after an error: a path back, or a dead end.
4. **Context budget** — how much of the window is signal versus bulk the
   agent must wade through every turn.

Diagnose before redesigning: sample failed runs and classify each failure
under one lever. Wrong tool chosen → action space. Right tool, misread
result → observations. Error then loop/give-up → recovery. Degrades late in
long tasks → context.

## Designing the Action Space

- **One tool, one job, obvious name.** `search_files`, `read_file`,
  `apply_patch` — a model should predict behavior from the name alone.
  Overlapping tools (`find`, `search`, `grep_files` doing near-identical
  things) split probability mass and cause dithering.
- **Narrow, typed inputs.** Enums over free strings, required fields truly
  required, defaults that are safe. Every optional parameter is a decision
  the model can get wrong; keep the ones that earn their place.
- **Match granularity to risk.** High-blast-radius operations (deploy,
  migrate, grant permissions, delete) get small, explicit tools with
  confirmation. Routine read/edit/search loops get medium tools. Macro
  tools that bundle many steps only when round-trip overhead truly
  dominates — they hide intermediate state the agent may need.
- **No catch-all `run_anything` tool** unless isolation is impossible. If
  one exists, fence it (allowlisted commands, sandbox, approval) and expect
  it to be the source of your worst incidents.
- **Descriptions are prompts.** State when to use the tool, when *not* to,
  what it returns, and one short example. Test descriptions by asking: could
  a new hire pick the right tool from these alone?

Rule of thumb: if two tools' descriptions need a paragraph to explain the
difference, merge them or sharpen the boundary until they don't.

## Designing Observations

Every tool result should let the agent answer three questions instantly:
*did it work, what changed, what can I do next?*

```json
{
  "status": "success | warning | error",
  "summary": "Applied patch to src/auth.ts (3 hunks)",
  "artifacts": ["src/auth.ts"],
  "next_actions": ["run tests: npm test -- auth"]
}
```

- Deterministic shape every time — same fields, same types. Freeform prose
  forces the model to re-parse reality each turn.
- Truncate bulk (logs, file dumps) with an explicit marker and a way to get
  more ("showing 200 of 4,312 lines; re-run with offset"). Silent truncation
  manufactures false beliefs.
- Return identifiers (paths, IDs, handles) the agent can use in the next
  call, not just human-readable text.
- Never return an empty success. "No matches" is information; say it.

## The Error-Recovery Contract

An error message is an instruction to a colleague who cannot ask questions.
Each failure should carry:

- **What went wrong**, specifically ("file not found: src/aut.ts" — and if
  you can, "did you mean src/auth.ts?").
- **Whether retrying helps**: transient (retry with backoff), fixable input
  (change arguments), or terminal (stop and report).
- **The safe next move** and the **stop condition** ("after 3 failed
  attempts, report and halt" — enforced by the harness, not just suggested).

Distinguish *tool* errors (bad arguments, missing file — agent can fix)
from *environment* errors (service down, permission denied — agent usually
cannot). Conflating them causes retry storms against walls.

## Context Budgeting

- Keep the invariant system prompt short; load detailed guidance (skills,
  references) on demand for the task at hand.
- Prefer references over inlining: "see docs/api.md §3" plus a read tool
  beats pasting 800 lines into every session.
- Compact at phase boundaries (after planning, after a milestone), when a
  summary loses little — not mid-debug, when it loses the thread.
- Watch for duplication: the same fact arriving via system prompt, memory,
  and history wastes budget and can contradict itself.

## Choosing the Loop Shape

- **Exploratory tasks, uncertain path:** ReAct-style think-act-observe.
- **Structured, deterministic flows:** typed function-calling with a fixed
  step graph and validation between steps.
- **Most production agents:** hybrid — free planning, typed execution,
  code-enforced gates at irreversible steps.

Whatever the shape, separate the roles: picking the next work item, running
a session, choosing actions, and *validating the result* are different jobs.
The validator especially must not be the worker grading its own homework:
define a deterministic completion check (tests pass, artifact exists and
parses, endpoint returns 200) before the worker starts, and let the harness
run it. A worker's claim of "done" is a hypothesis; the check is evidence.
On failure, feed the check output back for repair, then re-verify — and cap
repair attempts so a stuck item escalates instead of looping forever.

## Measuring Whether It Worked

Change one lever at a time and measure on a fixed task set:

- completion rate, and pass@1 vs pass@3 (does retrying actually help?),
- tool-call errors per task, retries per task,
- cost and time per *successful* task,
- failure classification before vs after.

If completion rose but cost per success doubled, you bought reliability —
decide consciously whether it's worth it.

## Verification Gate

A harness change is done when: the task set shows the improvement (or the
trade-off is explicit); every tool result follows the observation contract,
including errors; a deliberately failing tool produces a recoverable,
bounded retry — demonstrated, not assumed; and no tool overlaps another
without a documented reason.

## Pitfalls

- Adding tools to fix a prompting problem; removing tools the agent needs
  to recover.
- Error strings written for humans reading logs, useless to the agent
  mid-task ("Error: 500").
- Observations so verbose the agent drowns; so terse it hallucinates detail.
- Letting the worker self-certify completion.
- Tuning the harness against one demo task and generalizing from it.
