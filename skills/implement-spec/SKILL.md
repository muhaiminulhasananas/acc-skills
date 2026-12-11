---
name: implement-spec
description: "Use when the user hands you a written spec, plan, or ticket list and asks you to build it step by step — 'implement this spec', 'build this to spec', 'execute this plan', 'work through these tickets'. Turns the spec into a spec-to-step map, implements one step at a time with a verification gate after every step, and stops on ambiguity, failing verification, or scope creep instead of pushing on. Do NOT use to write a spec or plan from scratch (use writing-plans), for a single quick fix with no spec, or for research with no implementation."
---

# Implement Spec (Muse)

Execute a written spec step by step, with verification after each step. The spine is Matt Pocock's `implement-spec` (mattpocock/skills, v1.3.2, read in full 2026-11-16): a task graph with a frontier of ready tickets, a fresh agent per ticket, one integration branch, and a code review at the end. This version keeps that spine and adds what the original lacks: a spec-to-step map with a testable acceptance and a verification command per step, a verification gate after every step, fixed budgets, explicit stop conditions, and a rule that no step is marked done without its verification evidence quoted in the tracker.

No performance multiple is claimed for this skill. It is built to be stronger by method — more checks, tighter contracts, fewer ways to be wrong — not by a measured multiple.

## When to use

- The user gives a written spec, plan, or ticket list and asks for it to be built.
- The work has more than one step and the order matters, or steps depend on each other.
- The user wants proof per step, not a single "done" at the end.

## When NOT to use

- Writing a spec or plan from scratch — that is writing-plans, not this skill.
- A single quick fix with no spec — do it directly.
- Research with no implementation — use deep-research.
- The spec is a vague idea with no testable steps — send it back for clarification first; intake stops the run in that case.

## The iron law

```
NO STEP MARKED DONE WITHOUT ITS VERIFICATION EVIDENCE
```

Evidence is the command output, file read, or diff quoted in the tracker for that step. An agent's report of success is not evidence. A passing run from before a later change is not evidence for the changed code. A step with no evidence stays OPEN, however finished it looks.

## Effort tiers — scale to the spec

Read `references/execution-contract.md` for the full contract. The tiers:

| Tier | When | Mapping | Execution |
|---|---|---|---|
| small | 5 steps or fewer | Short map, inline in the tracker | One executor, steps in order, gate after each |
| standard | 6–20 steps | Full map with task graph and frontier | Frontier fan-out, at most 3 implementers in parallel |
| large | More than 20 steps | Split into milestones of at most 10 steps; re-run mapping per milestone | Stop and report at each milestone boundary before continuing |

Never run a large tier as one unbroken run. Never present a small-tier run as a fully reviewed delivery — the closing verification still runs.

## Phases — one subagent per phase

Every phase reads `references/execution-contract.md` and follows it exactly. Every agent brief carries WHO, WHY, WHAT (with boundaries), TODAY's date, and HOW.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | Read the spec, check readiness, triage ambiguity, pick the effort tier, STOP or GO |
| 2. Mapping | `skills/mapping/SKILL.md` | Build the spec-to-step map, task graph and frontier, one testable acceptance and one verification command per step |
| 3. Execution | `skills/execution/SKILL.md` | Implement one step at a time with a fresh agent per step, verification gate after every step, stop on a failed gate |
| 4. Verification-close | `skills/verification-close/SKILL.md` | Re-verify the whole spec against the map, review, close-out report, persist the tracker |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Phase 3 is the exception: the orchestrator spawns at most 3 implementer agents in one turn, only for frontier steps with no dependency between them; dependent steps run in order. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files and the quoted evidence in the tracker before the next phase starts.

## Stop conditions — STOP, report, do not push on

| Code | Trigger | Action |
|---|---|---|
| S1 | A step has no testable acceptance after 2 clarification rounds | STOP the run, list the ambiguous steps verbatim |
| S2 | A step's verification gate fails twice after fix attempts | STOP that step, keep the failing evidence in the tracker, report |
| S3 | Work outside the map is needed | STOP and ask — never silently extend the spec |
| S4 | A step needs an app, key, account, or file that is absent | STOP that step, continue only with independent steps, report the blocker |
| S5 | A push, PR, deploy, email, or message is required | STOP and get explicit approval first — this skill never does outward actions on its own |
| S6 | The spec contradicts itself or the codebase | STOP and surface both sides with quotes |

A stopped run is a correct outcome, not a failure. The close-out report records the stop code, the evidence, and the exact next question for the user.

## Budgets — fixed, from the contract

- Clarification rounds: at most 2, then S1.
- Fix attempts per failed gate: at most 2, then S2.
- Parallel implementers: at most 3.
- Milestone size: at most 10 steps.
- A budget hit ends that step or run. It is never extended by retrying the same action and hoping.

## Worked examples

**Example 1 — standard tier, ShopExample.** User: "Implement the quick vs express delivery spec for ShopExample checkout." Intake reads the spec (from the Claude export the user pasted), finds 8 steps, picks standard tier. Mapping builds the step map: step 3 "Express fee = base fee + distance surcharge" gets acceptance "an order 7 km away charges more than an order 3 km away" and verification "run the pricing function on both distances and quote both totals". Execution runs steps in order, gate after each. Verification-close re-runs every step's verification command once more against the finished checkout and delivers the close-out report: 8 of 8 steps verified, evidence quoted per step.

**Example 2 — S2 stop, ExampleApp.** User: "Implement the spec: only partner-email approval can turn blocking off; the PIN can never do it." Mapping gives step 4 "PIN entry on the turn-off screen is rejected" the verification "enter the correct PIN, confirm blocking stays on". Execution: the gate fails — the PIN turns blocking off. Two fix attempts fail the same way. The run STOPS under S2 with the failing output quoted in the tracker, and the report says plainly: step 4 is not done, the spec is not implemented, and the next question is whether to change the code or change the spec. Nothing is marked done on a promise.

## Rules that never bend

- No step is marked done without its verification evidence quoted in the tracker.
- Never silently extend the spec. Work outside the map stops the run under S3.
- Never do an outward action (push, PR, deploy, email, message, post) without explicit approval — S5.
- Never put a password, token, or secret in chat, in a skill file, or in the tracker.
- Never claim a step, a tier, or the whole spec is complete on an agent's word alone.
- Evidence lives on disk in the tracker (`~/workspace/impl/<slug>/tracker.md`), not in chat alone.
- Report in the user's language. Study and exam work is delivered in Bengali; code specs are executed in English and reported in the language the user used.
- Say what was not verified. Every close-out report ends with run stats and a "not verified" section.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; at most 3 implementer agents in parallel in phase 3, only for independent frontier steps.
- `muse.read` / `muse.write` / `muse.edit` — read the spec, write code and docs, maintain the tracker.
- `muse.exec` — run the verification commands (tests, builds, linters) and read their full output, including exit codes.
- `browser.search` / `browser.open` — only for external documentation a ticket names by URL; never as a substitute for reading the spec or the code.
- Connectors — GitHub read for a spec stored in a repo; Vercel or Supabase only when the spec names them and the user approved the deploy step (S5). No connector is connected by this skill.
- `muse.memory_search` — check what is already known about the project (ShopExample rollout, ExampleApp blocker rules) before implementing; the user's own records outrank a web guess.
- Artifact tools — write the close-out report as a document only when the user asked for a file.
