---
name: writing-plans
description: "Write an implementation plan before building — bite-sized steps with a verification check after each step, so no step is ever marked done unverified. Use when you have an approved spec or requirements for a multi-step build and need a plan an executor can follow task by task. Do NOT use for a one-step task, or before the design is approved — go back to brainstorming first."
---

# Writing Plans (Muse)

Write an implementation plan for an executor who has not seen this codebase or this spec. Assume they write idiomatic code in the project's language once they know the exact interface and the exact test, and that they will make a reasonable choice wherever the plan leaves one open. What they cannot know is what you decided: which files, which names and signatures, which values from the spec, which test proves each step, and what to do when a step fails. Document those. Give them the whole plan as bite-sized steps. DRY. YAGNI. TDD. Frequent commits.

The rule this skill adds on top of the obra/superpowers original: **no step is marked done without its verification.** Every step that changes something is followed by a verification step — a command to run and the exact output that means it passed — and the checkbox is ticked only after that verification ran and passed. A plan whose steps cannot be verified is not a plan yet.

## When to use

- You have an approved spec, design doc, or a settled set of requirements for a multi-step build, and the next move is to plan before touching code.
- The work is big enough that an executor needs task-by-task guidance: a new ShopExample feature (quick vs express delivery tiers, shop-radius search), a ExampleApp change (blocker flow, partner approval), a Vercel + Supabase web app, or any multi-file change.
- The user asked for a plan, a breakdown, or "plan it first, then build".

## When NOT to use

- A one-step task — do it directly.
- Before the design is approved — go back to brainstorming first.
- The user asked for research, not a build — use deep-research instead.
- The user asked to build right now with no plan — use executing-plans / subagent-driven-development in superpowers, or build directly for a small change.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; each phase's return is verified on disk before the next starts. Do not poll — results arrive as handoffs.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Ground the spec, check what is already known, map the file structure, decide split-or-single, set size limits and stop conditions |
| 2. Draft | `skills/draft/SKILL.md` | Write the plan document in the fixed format: goal, constraints, tasks with size limits, verification after every step, rollback and risks per task |
| 3. Verify | `skills/verify/SKILL.md` | Run the completeness checklist and self-review gates; return a pass/fail verdict — the plan ships only on pass |

A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Size limits (fixed budgets — never exceeded silently)

- **One task = at most 7 steps**, and at most one test cycle (write failing test → run → implement → run → commit). If a task needs more, split it.
- **One step = one action with one checkable result.** If a step needs an "and" to describe it, it is two steps.
- **Plan length ≤ 2× the spec's length.** A plan several times longer than its spec is a transcript of the program, not a plan — replace bodies with signatures, test names and assertions.
- **At most 5 tasks per plan without a split decision.** More than that means the spec covers multiple subsystems — split into one plan per subsystem (scope phase decides).
- **Verification steps are not optional filler:** every change step has a paired verification step with a command and expected output. A task with no verification step is rejected in phase 3.

## Plan format (deterministic — every plan has the same shape)

Plans are saved as files under `~/workspace/plans/YYYY-MM-DD-<feature-name>.md` (or under the goal's `files/` folder when the work belongs to a goal, e.g. ShopExample). The working checklist also lives in `todo.write`. Every plan starts with this header:

```markdown
# [Feature Name] Implementation Plan

**Goal:** [One sentence describing what this builds]

**Architecture:** [2-3 sentences about approach]

**Tech Stack:** [Key technologies/libraries — for the user: Vercel + Supabase for web apps, Kotlin for ExampleApp Android]

**Spec:** [path to the spec/design doc this plan implements — the plan argues from the spec, so the spec travels with it]

**Scope decision:** [Single plan / split into N sub-plans — and why, from the scope phase]

**Stop conditions:** [Conditions under which execution stops and comes back to the user instead of pushing on — e.g. a step's verification fails twice after a minimal fix, a dependency is unavailable, the spec contradicts the codebase]

## Global Constraints

[The spec's project-wide requirements — version floors, dependency limits, naming and copy rules, platform requirements — one line each, with exact values copied verbatim from the spec. Every task's requirements implicitly include this section.]

## Risks & Rollback

[Per-risk: what could go wrong, how likely, what the plan does about it. Per-task rollback: the exact undo for that task — `git revert <commit>`, restore a file, disable a flag — so a failed task never leaves the codebase half-changed.]

## Review Focus

[The five input classes or failure modes the spec implies but no task's tests exercise that are most likely to bite a person using this software — one line each, naming the input or condition and the behaviour a reasonable person would expect, most likely first. Each line gets its test added to the owning task.]

## Tasks

### Task 1: [Component Name]

**Files:**
- Create: `exact/path/to/file`
- Modify: `exact/path/to/existing:123-145`
- Test: `tests/exact/path/to/test`

**Interfaces:**
- Consumes: [what this task uses from earlier tasks — exact signatures]
- Produces: [what later tasks rely on — exact function names, parameter and return types]

**Rollback:** [exact undo for this task]

- [ ] **Step 1: Write the failing test** — [test name + assertions as code, with the spec's exact values]
- [ ] **Step 2: Run test to verify it fails** — Run: `<command>` — Expected: FAIL with `<exact message>`
- [ ] **Step 3: Implement `function(input: InputType) -> ResultType` in `exact/path/to/file`** — [one line on approach only where the signature and test leave a choice]
- [ ] **Step 4: Run test to verify it passes** — Run: `<command>` — Expected: PASS
- [ ] **Step 5: Commit** — `git add <files>` + `git commit -m "<type>: <what>"`
```

## The verification rule (never bend it)

- A step's checkbox is ticked **only after its verification step ran and passed**. "I wrote the code" is not done. "The test passed" is done.
- A verification step names the **command** and the **exact expected output**. "Check it works" is not a verification step — phase 3 rejects it.
- If a verification fails, the executor fixes minimally and re-runs it **once**. If it fails a second time, execution **stops** and returns to the user with the failing output — it does not push on, guess, or mark the step done anyway.
- Never claim a step, task, or plan is done, tested, or verified when the check was not actually run. "Never claim what wasn't run/seen" applies to plans as much as to research.

## User context (the user)

- **Stack:** Vercel for deploying live sites/domains, Supabase as backend; Kotlin for the ExampleApp Android app; Stripe and Zapier are connected. Plans name the real stack and the real deploy target — never a generic placeholder.
- **Projects:** ShopExample (delivery startup: fashion → medicine → gadget accessories, quick vs express tiers, 4–5 km shop radius), ExampleApp (Android, Kotlin, blocker + partner approval), HSC Chemistry study in Bengali. A plan for study/exam work is delivered in Bengali, including the plan file.
- **Token discipline:** plans are tight — no padded steps, no filler tasks, no work invented to look busy. If a task is not needed to reach the goal, it is not in the plan.
- **Approval before outward action:** a plan never includes sending an email, message, or post, making a purchase, or connecting an app as a step the executor does silently — those steps are flagged "needs the user's approval first" in the plan.
- **No secrets:** no passwords, tokens, or API keys in a plan file or in chat, ever. A step that needs a credential says "the user provides it" and stops there.

## Worked example (ShopExample — express delivery fee)

User: "Plan the express delivery fee for ShopExample — farther shops cost more." Scope phase grounds this in the known model (quick = nearby, fast, cheaper; express = farther, slower, higher fee), checks memory for the current fee rules, and maps the files (pricing module, shop-radius query, checkout). It decides a single plan: 3 tasks. Draft writes the plan with per-task rollback (revert the pricing commit, keep the old fee table) and stop conditions (fee table missing → stop). Verify runs the checklist, finds Task 2's "update checkout" step has no verification command, and sends it back to draft with the exact fix — the plan ships only after the re-check passes.

## Execution handoff

After phase 3 passes, present the plan file path to the user and ask him to review it and choose an execution method before implementation starts:

- **Subagent-driven** — a fresh subagent implements each task and a fresh reviewer checks it before the next one starts, then a whole-branch review at the end. Most thorough; costs a fresh context per task and per review. (superpowers: subagent-driven-development)
- **Native** — implement every task in this session, then one fresh reviewer checks the whole branch. Cheapest and fastest; no independent review until the end. (superpowers: executing-plans)

If the user already supplied an execution method, ask only "Does the plan capture what you want?" and wait for review before implementation. Never start implementing inside this skill — planning ends at the verified plan.

## Rules that never bend

- Plan before building, when the work is multi-step. One-step work goes direct.
- Every step has a verification with a command and expected output, or it is not a step yet.
- No step is marked done without its verification passing. A failed verification stops execution after one minimal retry.
- A plan longer than the code it describes has written the code instead — signatures and tests, not bodies.
- The plan file survives the session; the checklist lives in `todo.write` too.
- Never claim what wasn't run or seen. Never invent a tool, a file, or a capability Muse doesn't have.
