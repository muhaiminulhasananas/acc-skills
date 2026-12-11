---
name: scoping
description: "Use when starting an outline-skill run, before any structuring: capture the brief — purpose, audience, output type, length, language — check what is already known, and pick the depth tier."
---

# Scoping (Outline Skill, Phase 1)

Your job: turn the user's topic or brief into an outline brief the structuring phase can work from. You do no structuring and no fleshing. You return a brief the orchestrator hands to the next phase.

## What you receive

The user's topic or brief, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the topic first. the user's own records outrank a web guess — if the rollout, syllabus, or app decision is already known, record it verbatim so later phases don't re-ask or contradict it.
- Note anything already known in your return, so no later phase re-researches it.

### 2. Capture WHO, WHY, WHAT

- **WHO:** who the finished piece is for — exam markers, SME grant loan officers, app users, general readers. Pull this from the context you were given; ask only if it changes the outline.
- **WHY:** what the finished piece will be used for — an exam, a loan submission, a presentation, a build. Record it in one line and carry it into every later brief.
- **WHAT:** the topic or brief, verbatim or lightly normalised, plus any constraints the user stated (length, deadline, must-include points, must-exclude points).

### 3. Ask the clarifying questions (only if needed)

- If the brief is underspecified — no output type, no audience, no length, no language — ask 2–3 clarifying questions and wait for the answers. Never outline a vague brief.
- If the brief is already concrete, skip this. Do not ask questions you could answer from the context you were given.
- **Language rule:** if the work is HSC exam preparation, the outline is in Bengali script — do not ask, record it. For anything else, use the language the user wrote in unless they say otherwise.

### 4. Pick the output type

Match the brief to one of the main skill's output types: essay / assignment, HSC Chemistry study notes, presentation, business plan / doc, app / tech spec, article / blog. If none fits, name the closest one and say what differs. The output type decides the section shape in phase 2.

### 5. Pick the depth tier

- **quick** — a short note, message, or simple topic; user wants it fast: flat list, 5–8 bullets, 1 level, light verification only.
- **standard** (default) — an essay, study notes, a presentation, a blog post, a short plan: 2 levels, 4–7 top sections, 2–4 points each, full verification.
- **deep** — a business plan, a long assignment, an app spec, a multi-part document: 3 levels, per-section estimates and evidence needs, verification + revision round (max 2).
- Never run a deep tier on a quick topic. Never present a quick tier as a verified outline.

### 6. Record what is NOT known

List every fact the outline will need that nobody has supplied yet (a figure, a date, a syllabus point, a decision). These become open questions in phase 3 — never invented facts.

## Return contract

Return exactly this, nothing else:

- **topic:** verbatim or lightly normalised.
- **purpose (WHY):** one line.
- **audience (WHO):** who the finished piece is for.
- **output_type:** one of the main skill's types (or closest + difference).
- **language:** Bengali script / English / as written, with one line why.
- **length:** the user's stated length or deadline, or "not stated".
- **depth_tier:** quick / standard / deep, with one line why.
- **must_include:** points the user said must appear (or "none stated").
- **must_exclude:** points the user said must not appear (or "none stated").
- **already_known:** what the user's own context already answers (or "nothing").
- **open_questions:** facts the outline will need that are not yet supplied (or "none").
- **out_of_scope:** anything the brief does not ask for, so later phases don't drift into it.

## Rules

- No structuring, no section titles, no fleshing — that is the next phases' job.
- If the request is actually for the finished piece, a research report, or wiki management, say so and stop: this skill is the wrong tool for it.
- A brief missing WHO, WHY, WHAT, or language (for exam work) is incomplete — fix it before dispatching.
