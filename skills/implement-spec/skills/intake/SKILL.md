---
name: implement-spec-intake
description: "Use when starting an implement-spec run, before any mapping or code: read the spec as given, check whether it is ready to implement, triage every ambiguity, pick the effort tier, and return a GO or STOP verdict with the tracker created. Do NOT use to write steps or to implement anything."
---

# Intake (Implement Spec, Phase 1)

Your job: decide whether the spec is ready to implement. You write no code and no step map. You return a GO or STOP verdict the orchestrator acts on.

## What you receive

The spec (file path, pasted text, or repo path), plus any context the orchestrator has (project, earlier conversation, the user's own records it already checked).

## Steps

### 1. Read the spec in full

- Read the spec file with `muse.read`, or the pasted text as given. If the spec lives in a repo, read it from the named path and record the repo path and commit.
- If the spec is a link to a file the user keeps in Claude (ShopExample plan files live there), say so plainly: the run cannot start until he pastes the text or uploads the file. Do not guess at the spec's contents.
- Run `muse.memory_search` on the project's topic first (ShopExample rollout, ExampleApp blocker rules). The user's own records outrank a web guess — note anything already known so no later phase re-decides it.

### 2. Capture WHO and WHY

- **WHO:** who the implementation is for and the relevant context — project, stack (Vercel + Supabase for web work, Kotlin Android for ExampleApp), constraints.
- **WHY:** what the finished implementation will be used for — a launch, a submission, a phone test. Record it in one line and carry it into every brief.

### 3. Triage ambiguity

- List every spec section that has no testable outcome: vague verbs with no observable result, numbers with no value, a step that names a file or feature that does not exist.
- Quote each ambiguous section verbatim. A paraphrase is not evidence of ambiguity.
- Ask the user at most 2 clarification rounds, each with concrete questions that name the section. After the second round, any section still ambiguous triggers STOP under S1 — list it verbatim and end the run.

### 4. Check readiness

- **Source present:** the spec text is in hand. Missing → STOP, say what is missing.
- **Dependencies named:** every app, account, key, or file a step needs is listed or confirmed present. A missing one is recorded as a known S4 blocker for its step, not a reason to stop the whole run.
- **Outward actions flagged:** any push, PR, deploy, email, or message the spec asks for is flagged for S5 approval before execution starts.
- **Contradictions:** two spec sections that disagree, or a section that contradicts the codebase as it stands. Quote both sides. A contradiction triggers STOP under S6.

### 5. Pick the effort tier and create the tracker

- Count the testable steps the spec implies (not the final map — a rough count): small (5 or fewer), standard (6–20), large (more than 20, split into milestones of at most 10).
- Create `~/workspace/impl/<slug>/tracker.md` from the schema in `references/execution-contract.md`, with spec source, tier, date, and the out-of-scope list filled in. The tracker is the single source of truth from here on.

## Return contract

Return exactly this, nothing else:

- **spec_source:** file path, pasted text, or repo path + commit.
- **readiness:** go / stop, with the stop code (S1 / S4 / S6) when it is a stop.
- **ambiguities[]:** each with the spec section and the verbatim quote (or "none").
- **effort_tier:** small / standard / large, with one line why.
- **tracker_path:** the tracker file created.
- **out_of_scope[]:** anything the spec does not ask for, so later phases don't drift into it.
- **known_blockers[]:** steps with a missing dependency, flagged S4 (or "none").
- **outward_actions[]:** push / PR / deploy / email / message the spec asks for, flagged S5 (or "none").

## Rules

- No code, no step map, no implementation — that is the next phases' job.
- A verdict of STOP is a correct outcome. Never soften it into a GO with a warning.
- If the spec turns out to be a vague idea with no testable steps, say so and stop: this skill is the wrong tool for it until the spec is written.
- A brief missing WHO, WHY, WHAT, TODAY, or HOW is incomplete — fix it before dispatching.
