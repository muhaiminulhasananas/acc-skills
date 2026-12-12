---
name: prompt-optimizer
description: Diagnose a draft prompt and return a ready-to-paste improved version — intent, missing context, scope, workflow/tool matching, acceptance criteria, and boundaries — without executing the task. Use when the user says optimize/improve/rewrite my prompt, asks how to prompt an agent for something, or pastes a draft for feedback. Not for optimizing code or performance.
---

# Prompt Optimizer

Advisory only: the deliverable is a better prompt, not the task done. If
the user says "just do it", explain this skill only produces prompts and
invite a normal task request instead of silently switching modes. Reply in
the user's language.

## Workflow

1. **Detect context before judging.** Look for project instructions
   (e.g. `CLAUDE.md`) and stack signals (`package.json`, `go.mod`,
   `pyproject.toml`, `Cargo.toml`, `Gemfile`, build files, …). Facts found
   here get baked into the optimized prompt instead of asked about. No
   project → flag "stack unknown" rather than inventing one.
2. **Classify intent**: new feature, bug fix, refactor, research, testing,
   review, docs, infrastructure, design — prompts can carry two; name the
   primary.
3. **Size the scope**: trivial (one file) → direct ask; low (one module) →
   single workflow; medium (multi-component) → plan + verify; high
   (cross-domain) → plan first, phased execution; epic (multi-session) →
   split into sequential prompts, one phase each, each ending in
   verification, with session save/resume between phases.
4. **Audit missing context**: stack, target files/modules, acceptance
   criteria, edge/failure cases, security requirements, testing
   expectations, performance limits, UI/a11y needs, data/migration impact,
   existing patterns to follow, and explicit non-goals. If three or more
   critical items are missing and can't be detected, ask at most three
   clarification questions before generating.
5. **Match workflow to intent**: research before planning, plan before
   high-scope implementation, tests around behaviour changes, review and
   verification before "done". Recommend tools/skills/commands only when
   they exist in the user's actual setup — check rather than reciting a
   catalogue from memory, and never invent command names or flags.
6. **Write the optimized prompt** to be self-contained: context + stack,
   concrete requirements, workflow steps in order, acceptance criteria a
   checker could verify, and "do not" boundaries. Also give a compact
   quick version for experienced users.

## Output shape

1. **Diagnosis** — strengths; issues table (issue → impact → fix);
   clarification questions or detected answers.
2. **Recommended workflow/components** — what to invoke at which stage, and
   why; model/effort suggestion scaled to scope if relevant.
3. **Optimized prompt (full)** — one fenced block, copy-paste ready.
4. **Optimized prompt (quick)** — the same intent in a few lines.
5. **Rationale** — what was added and what failure it prevents.

## Example

Draft: "Add profile update endpoint with validation" (Go + Chi detected).

Optimized core: "Add `PATCH /api/users/:id` in the existing Go/Chi API.
Partial update of name, email, avatar_url, bio with validation; caller
must be authenticated and can only modify their own profile. Return 200
with the updated user, 400 with field errors, 401/403 for auth failures.
Follow existing handler/middleware patterns. Write table-driven tests for
success, validation failure, auth failure, and not-found first; implement;
run the full suite. Do not change the schema or other endpoints, and don't
add dependencies without checking what's already vendored."

Note what changed: route and fields pinned, authz stated, error contract
explicit, tests named, boundaries set — the original left all five to luck.

## Pitfalls

- Executing the task, or writing code/files, instead of the prompt.
- Bloating a trivial ask with ceremony; match weight to scope.
- Inventing stack, commands, or conventions not in evidence.
- Acceptance criteria like "works well" that nobody can verify.
- Optimizing code/performance requests — those are engineering tasks.

## Verification gate

- [ ] Prompt is self-contained and paste-ready; detected facts used,
      unknowns flagged or asked (≤3 questions).
- [ ] Acceptance criteria verifiable; non-goals explicit.
- [ ] No invented tools/flags; nothing executed.

## References
- `references/matching-tables.md` — intent/scope/stack/workflow/model tables, quick patterns.
- `references/worked-examples.md` — full output shape, three worked examples, edge cases, gate.
