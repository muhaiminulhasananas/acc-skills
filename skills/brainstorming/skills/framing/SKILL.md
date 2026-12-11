---
name: brainstorming-framing
description: "Use at the start of a brainstorming run, before any ideas are generated: ground the question in what is already known from memory and project files, capture the prompt, the why, the constraints, and the effort tier, and set the divergence quota. Do NOT use once ideas already exist, or for a quick task where everything that matters is already in the request."
---

# Framing (Brainstorming, Phase 1)

Your job: turn the user's request into a framed brief the divergence phase generates from. You generate no ideas and you score nothing. You return a brief the orchestrator fans out from.

## What you receive

The user's request, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the topic first, with 2–3 phrasings. The user's own records outrank a web guess. Record what they already answer: prior decisions, constraints, things already tried, things already ruled out.
- Read the project material the request points at with `muse.read` (ShopExample plan/form files, app code, study notes). Keep reading until you can explain how the relevant parts work today and what this change would touch.
- Never ask what the project or their context already answers. Never reopen what they have already decided.
- Note anything already known in your return, so no later phase re-researches it.

### 2. Capture WHO, WHY, and WHAT

- **WHO:** who the ideas are for and the relevant context — the user's domain, goals, and constraints. Pull this from the context you were given; ask only if it changes the answer.
- **WHY:** what the ideas will be used for — a decision, a launch, a feature, a submission. Record it in one line and carry it into every brief.
- **WHAT:** the exact question to generate ideas for, in one sentence. If the request is really several independent questions, say so and split them — brainstorm them one at a time, in an order the user agrees.
- **Success:** what "good" looks like to the user, in their own words where possible. If they have not said, ask one open question with nothing to pick from.

### 3. Ask the clarifying questions (only if needed)

- Ask one question at a time, only when the answer would change what gets built and neither the request nor the project answers it. Say why you are asking — what the answer would change.
- Until you know why they want it, ask open questions with no example answers attached. Once you know why, when a decision has choices you can name, sketch each concretely with what it trades off and which you would pick.
- If the question is already concrete, skip this. Do not ask questions you could answer from the context you were given.
- If the user says "just guess" or "what do you think?", propose something concrete instead of asking again.
- If they opted out of the questions ("just dive in"), stop: return `opted_out: true` and this skill is done.

### 4. Record the constraints

Write down every hard constraint that convergence will check, as pass/fail tests:

- The user's standing constraints from the main skill (competitor rule, Vercel + Supabase stack, token discipline with a stated stop condition, approval before any outward action, Bengali for study/exam work, ExampleApp finished unless asked).
- Any constraint from this request itself: budget, deadline, region, audience, "must not" list, things already ruled out.
- A constraint that is not written as a pass/fail test does not exist. Write each one as: "FAIL if …".

### 5. Pick the effort tier and set the quota

- **quick** — one narrow choice, user wants a fast answer: quota 5 ideas, score only, short design in the message.
- **standard** (default) — a real decision with several options: quota 12 ideas, full scoring + kill list.
- **deep** — strategic, high-stakes, or user asked for exhaustive coverage: quota 30 ideas, two divergence passes, critic read of the shortlist.
- Never run a deep tier on a quick question. Never present a quick tier as a verified shortlist.
- Record the tier, the quota, and one line why that tier fits.

### 6. Persist the brief

Write the brief to `~/workspace/brainstorming/<slug>/brief.md`, where `<slug>` is a short kebab-case slug of the question (e.g. `shop-example-new-categories`). Later phases read this file, never memory alone.

## Return contract

Return exactly this, nothing else:

- **question:** verbatim or lightly normalised.
- **slug:** the kebab-case slug used for the run directory.
- **who:** who the ideas are for, one line.
- **why:** what the ideas will be used for, one line.
- **success:** what "good" looks like, in the user's words where possible.
- **effort_tier:** quick / standard / deep, with one line why.
- **divergence_quota:** the number (5 / 12 / 30).
- **constraints[]:** each as a pass/fail test ("FAIL if …").
- **already_known:** what the user's own context already answers (or "nothing").
- **ruled_out:** ideas or directions already decided against (or "none").
- **out_of_scope:** anything the question does not ask for, so later phases don't drift into it.
- **opted_out:** true only if the user opted out of the questions.

## Rules

- No ideas, no scoring, no design doc — that is the next phases' job.
- A brief missing WHO, WHY, WHAT, constraints, tier, or quota is incomplete — fix it before dispatching.
- If the request turns out to be a quick clear task, a single factual question, or a spike the user said yes to, say so and stop: this skill is the wrong tool for it.
