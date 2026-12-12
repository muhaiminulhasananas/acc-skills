---
name: loop-design-check
description: Design or audit a goal-oriented agent loop so it converges instead of spinning, gaming its verifier, or confidently finishing the wrong thing — machine-decidable goals, boundaries, independent judging, retry caps, and human sign-off. Use when writing a repeating agent workflow or reviewing one before it runs unattended.
---

# Loop Design Check

A model on its own does not steer toward a goal across turns; the loop around it does. That makes loop design mostly a question of feedback quality: what is measured, who measures it, and what stops the machine. This skill covers goal definition and runaway prevention, not scheduling/wiring mechanics.

## The split that must not collapse

- **Execution feedback** (machine): "how far from the stated target?" — grind it to zero.
- **Judgement feedback** (human): "is this target still the right one?" — the loop cannot ask this about itself.

Handing sign-off to the loop removes the second level. The loop then sprints efficiently toward a goal nobody questioned. Keep acceptance, merge/publish authority, and goal changes with a human, especially where failure is expensive or irreversible.

## Gate 0 — should this loop exist?

Build only if all four hold; any miss means do it by hand or another way:

1. The task genuinely repeats (weekly or more).
2. Success can be verified automatically.
3. The token/time budget survives worst-case retries, not best-case.
4. The agent has tools that run things and observe results (tests, queries, renders) — a loop that cannot see outcomes is just repeated guessing.

A repo "deserves" a loop when it has a reconciliation baseline (golden sample, upstream total), tests, and lint guards. Without those, a loop amplifies existing errors faster.

## Step 1 — a machine-decidable goal

The exit condition must be judgeable yes/no by a command, not by taste.

- Weak: "make the docs good", "improve performance" → comparator guesses or never passes.
- Strong: "all 96 unit tests green AND no test file weakened AND change-list produced".

Five properties of a sound goal:

1. **Decidable** done-criterion (one command settles it).
2. **Boundaries** stated with it — what must *not* happen. A done-criterion alone invites gaming: "all tests pass" can be achieved by deleting tests.
3. **Failure fallback**: retry cap, then escalate to a human with the failure evidence.
4. **Layered**: sub-goals each decidable, so progress is visible and partial failure is localised.
5. **Reconciled, not merely asserted**: anchor to external fact (golden diff, upstream totals, platform numbers) where possible; self-written assertions can be loosened by the same agent being judged.

Self-check: could a stranger run one command and tell whether it is done? If not, rewrite the goal.

## Step 2 — pick the loop shape

| Situation | Shape | Stops when |
|---|---|---|
| Clear done-test (fix until green, process a batch) | Servo | Goal reached or retry cap hit |
| Maintain a state indefinitely (health/inventory watch) | Regulator | Never; acts only outside a dead-band so noise doesn't trigger work |
| Watch until a condition holds (CI green, deploy done) | Regulator with exit | Condition holds or timeout escalates |
| Must happen on a schedule | Any of the above, cron-wrapped | Per its own rule |

## Step 3 — pick a skeleton

**Maintenance loops (tend something existing): document-driven dispatch.** A doc/table is the queue and state machine: humans write the problem column, the loop writes only the result column, state advances one way, and the final "done" cell is flipped by a human. Exit codes outrank the agent's opinion — if the script says fail, it failed.

**Greenfield loops (build something): plan / build / judge.**

| Role | Job | Constraint |
|---|---|---|
| Plan | Spec + decidable acceptance conditions | Conditions must be script-judgeable |
| Build | Implement to spec | May not edit acceptance conditions |
| Judge | Run acceptance independently | Deterministic checks; never the builder grading itself |

Three failed judge rounds → escalate, don't loop harder.

## Step 4 — damping

Undamped negative feedback oscillates: same failure, same retry, burning budget. Add retry caps, hard time/cost stops, no-progress detection (identical failure signature twice = stop), and the human last switch. Front-load every clarification before launch — an unattended loop will not stop to ask; it will guess and continue.

## Step 5 — land in stages

1. Run once by hand (forces you to state how the judge decides).
2. Harden into a supervised skill/subagent flow.
3. Only then schedule it unattended, with alerting on escalation.

Self-modifying loops (rewriting their own rules/prompts) need *stricter* human review, not looser: the gate must sit before the action, because afterwards is too late to intercept.

## Review checklist — five failure modes

Run any existing loop past these; one hit sends it back:

| # | Failure | Diagnostic question | Fix |
|---|---|---|---|
| 1 | Platitude goal → spins, burns budget | Can a machine judge the exit yes/no? | Decidable result condition |
| 2 | "Looks fine" verification → false confidence | Is the judge the defendant? Is checking deterministic? | Independent judge, exit codes, reconciliation |
| 3 | Tests-pass-only gate → agent deletes tests | Is there a "must not" boundary? | Done-criterion + boundary together |
| 4 | Expects mid-run clarification → guesses to completion | Any runtime "ask the user" point? | Settle everything pre-launch; ambiguous = leave for human |
| 5 | Stale docs/memory → faster loop, faster errors | Who maintains what it reads, and when was it last checked? | Layered memory + periodic lint |

Plus three red lines: human keeps judgement/sign-off; responsibility for irreversible actions does not transfer to the loop; self-improving loops get pre-action human gates.

## Worked example — nightly test-fixer

Naive: "each night, make all tests pass." Hits failure #3 (delete the failing test) and #2 (fixer judges itself).

Reviewed version: goal = "suite green AND no test deleted/weakened AND coverage not lowered AND PR opened with change-list"; judge = independent CI; retry cap 3; ambiguous failures left as PR comments for a human; loop opens a PR but never merges. Four lines of constraint are the difference between waking to a clean PR and waking to a gutted test suite.

## Verification gate

- [ ] Gate 0 passed honestly (repeats, verifiable, budgeted, observable).
- [ ] Goal decidable by one command, boundaries written beside it.
- [ ] Judge independent and deterministic; builder cannot edit acceptance.
- [ ] Retry/time/cost caps and no-progress stop in place; escalation path named.
- [ ] Human flips the final switch; irreversible authority not delegated.
- [ ] Ran once supervised before any unattended scheduling.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
