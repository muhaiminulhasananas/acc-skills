---
name: agentic-engineering
description: Run engineering work where agents do most of the implementation and humans own quality and risk — eval-first execution, small verifiable task units, cost-aware model routing, and review aimed at invariants rather than style. Use when planning or executing agent-delivered work end to end, or setting up the loop a team will run repeatedly.
---

# Agentic Engineering

When agents write most of the code, the engineer's job moves up a level:
defining what "done" means, slicing work into units an agent can land
reliably, routing each unit to a model tier that fits, and reviewing for
the failures agents actually make. Typing speed stops mattering; judgment
about boundaries, evidence, and risk becomes the whole job.

## Principle 1: Evals Before Implementation

Define success before anyone (human or agent) writes code:

1. **Capability eval** — cases that prove the new behavior works.
2. **Regression eval** — cases that prove existing behavior survives.
3. Run both on the current code; record the baseline and the failure
   signatures. A capability eval that passes before implementation is
   measuring nothing.
4. Implement, re-run, compare deltas. Report the delta, not just the
   final green.

Evals can be tests, scripted scenarios, or scored rubrics — what matters is
they're written *first*, run *mechanically*, and would catch the agent
fooling itself.

## Principle 2: Agent-Sized Units

Slice work so each unit is:

- **Independently verifiable** — its own check says pass/fail without
  waiting for sibling units.
- **Single dominant risk** — one hard thing per unit (a migration, *or* a
  tricky algorithm, *or* an auth change), not three stacked.
- **Clear done condition** — statable in one sentence, checkable by the eval.
- **Small** — roughly a 15-minute human task. Bigger than that, split it;
  agents fail more gracefully in small units and review stays tractable.

Sequence units by dependency; run independent units in parallel. Keep
tightly-coupled units in one session; start fresh after phase transitions
(plan → implement → review), and compact context at milestones, not in the
middle of debugging.

## Principle 3: Route Models by Task, Escalate on Evidence

- **Small/fast tier:** classification, boilerplate transforms, narrow
  mechanical edits, summarization.
- **Mid tier:** most implementation and refactors.
- **Top tier:** architecture, root-cause analysis, multi-file invariants,
  security-sensitive review.

Escalate a tier when the lower tier fails with a clear reasoning gap —
not preemptively "to be safe", and not after five identical retries.
Track per task: model, token estimate, retries, wall-clock, outcome.
Cost per *successful* unit is the number that matters; a cheap model that
fails twice and needs top-tier rescue was not cheap.

## Principle 4: Review for What Agents Get Wrong

Agent code is usually syntactically clean and confidently wrong at the
seams. Spend review attention on:

- invariants and edge cases (empty, boundary, concurrent, partial failure),
- error boundaries — what happens when the dependency is down or lying,
- security and auth assumptions — who is trusted, where is it checked,
- hidden coupling and rollout risk — flags, migrations, back-compat.

Don't burn review cycles on style that formatters/linters already enforce.
If a human is arguing about formatting in agent-generated code, automate
the formatter and redirect that attention to behavior.

## Reading Tool Results Without Fooling Yourself

Agents chaining document/tool calls must classify each response before
comparing data. Check three boundaries in order:

1. **Transport envelope** — did the call itself error or time out? An
   indeterminate outcome is *unknown*, not failure and not success.
2. **Operation status** — decode per that tool's documented contract. An
   outer success flag or a present payload doesn't prove the operation
   succeeded; status may live in structured fields or decoded text, and
   there's no universal `result.ok`. Missing/unrecognized status stays
   unknown.
3. **Payload shape** — only after confirmed success, validate the document
   and compare fields. An operation failure is not a data mismatch, and
   must never be reported as one.

Keep the operation name, correlation ID, status/error detail, and original
response for diagnosis (redacting secrets and private data). Never
reconstruct a missing response from a later one's shape. Classification
never authorizes a write or retry by itself: a service-wide maintenance
failure should stop a batch, not trigger the same request per row; a lone
auth error doesn't prove service-wide maintenance. If a write's outcome is
unknown, reconcile via a documented read-back before even considering a
retry — never infer failure, repeat, or overwrite on the basis of a failed
read or a differing field.

| Situation | Classification | Action |
|---|---|---|
| Transport error flag set | tool error | no field comparison; follow recovery policy |
| Transport ok, operation status = failed | operation error | preserve error detail; not a mismatch |
| Transport ok, status missing/unknown | unknown | stop; don't compare, don't retry blindly |
| Success, payload malformed | invalid payload | report shape problem |
| Success, valid payload, ID differs | field mismatch | now comparison is meaningful |

## The Loop, Assembled

```
define evals → baseline → slice units → route & execute →
re-run evals → review seams → ship or iterate with failure signatures
```

Each iteration's failures become new eval cases. That's the compounding
asset: not the code the agent wrote today, but the eval set that keeps
tomorrow's agent honest.

## Verification Gate

Work is done when evals pass with deltas shown against baseline, review
covered invariants/auth/failure modes (not just style), cost per unit is
recorded, and any unknown-outcome operations were reconciled rather than
assumed. "The agent said it's finished" is never the gate.

## Pitfalls

- One giant prompt for a multi-risk feature; no unit can fail cleanly.
- Top-tier model for everything — cost explodes, and you learn nothing
  about where quality actually comes from.
- Reviewing agent code like human code (style first, seams never).
- Treating a tool's outer success as operation success.
- Retrying unknown-outcome writes and creating duplicates.
