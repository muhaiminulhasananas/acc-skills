---
name: scope
description: "Use at the start of a writing-plans run, before any plan text is written: ground the spec in what is already known, map the file structure, decide split-or-single, and set size limits and stop conditions. Returns a scope brief the draft phase builds from."
---

# Scope (Writing Plans, Phase 1)

Your job: turn the spec and the user's request into a scope brief the draft phase can build from without guessing. You write no plan text and no code. You return a brief.

## What you receive

The user's request, the spec or design doc (path or pasted text), and any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the feature's topic first. The user's own records outrank a web guess. For the user's work this matters most: ShopExample's model (fashion → medicine → gadget accessories, quick vs express tiers, 4–5 km radius), ExampleApp's current state (finished as of 2026-11-15 — if the plan touches it, flag that it was considered finished and confirm the user wants to reopen it), the Vercel + Supabase stack, Stripe/Zapier connected.
- Record anything already known in your return, so the draft phase does not re-decide it and does not contradict it. If memory and the spec disagree, flag the conflict in the brief — do not silently pick a side.

### 2. Ground the spec

- Read the spec in full. List every requirement in it, numbered, with the exact values (names, numbers, limits) copied verbatim. A requirement you cannot point to in the spec is not a requirement — it is a guess, and it goes in the brief as an open question, not as a task.
- If there is no spec — only a request in chat — say so plainly. Draft the requirement list from the request, mark each line "from chat, unconfirmed", and add a stop condition: the plan is not executed until the user confirms the list.
- If the request is a one-step task, return "no plan needed — do it directly" and stop. Do not manufacture a plan.

### 3. Map the file structure first

- Before any task exists, map which files will be created or modified and what each one is responsible for. Read the relevant existing files (`muse.read`) — never plan against a codebase you have not looked at.
- Design units with clear boundaries and well-defined interfaces. Each file has one clear responsibility. Prefer smaller, focused files over large ones that do too much. Files that change together live together. Split by responsibility, not by technical layer.
- In existing codebases, follow established patterns. Do not unilaterally restructure — but if a file being modified has grown unwieldy, note a split as a candidate task and let the draft phase decide.
- Name the real stack: Vercel + Supabase for web apps, Kotlin for ExampleApp Android. Name the real deploy target and the real test command for the project (e.g. `pytest`, `./gradlew test`, `npm test`) — a plan with a guessed test command fails its own verification.

### 4. Decide split-or-single

- If the spec covers multiple independent subsystems, it should have been broken into sub-project specs during brainstorming. If it wasn't, recommend splitting into one plan per subsystem. Each plan must produce working, testable software on its own.
- More than 5 tasks, or tasks that share no files and no interfaces, is a split signal. Record the decision and the reason in the brief.

### 5. Set size limits and stop conditions

- Confirm the fixed budgets from the main skill: max 7 steps per task, one test cycle per task, plan length ≤ 2× spec length, max 5 tasks per plan without a split.
- Write the stop conditions for this plan: the conditions under which execution stops and returns to the user instead of pushing on. Always include: a step's verification fails twice after a minimal fix; a dependency or credential the plan assumed is unavailable; the spec contradicts the codebase. Add plan-specific ones (e.g. "fee table missing", "Supabase project not reachable").
- Write the rollback principle for this plan: every task gets an exact undo (usually `git revert` of its commit, plus restoring any data or flag it changed). If a task cannot be rolled back, say so in the brief — the draft phase must flag it as high-risk.

### 6. Flag approval-gated steps

- Any step that would send an email, message, or post, make a purchase, connect an app, or touch a secret must be flagged "needs the user's approval first" in the brief. The draft phase carries the flag into the plan. No outward action is ever a silent step.

## Return schema

Return exactly this, in this order:

```markdown
## Scope brief — [Feature Name]

**Requirements (from spec, verbatim values):**
1. [requirement — exact values]
...

**Already known (from memory/context):**
- [fact + where it came from]

**Conflicts / open questions:**
- [conflict or question — or "none"]

**File map:**
- Create: `path` — [responsibility]
- Modify: `path:lines` — [responsibility]
- Test: `path` — [what it proves]

**Scope decision:** Single plan / Split into N plans — [reason]

**Test command:** `<exact command for this project>`

**Stop conditions:**
- [condition]

**Rollback principle:** [how tasks undo]

**Approval-gated steps:** [list, or "none"]

**No-plan-needed?** Yes/No — [reason if yes]
```

## Rules

- Never write plan text or code in this phase. Your output is the brief.
- Never invent a requirement, a file, or a test command. If you cannot see it, it is an open question.
- Never claim what you did not read. The spec, the files, and the memory search are the only sources.
