---
name: structuring
description: "Use after scoping in an outline-skill run: build the MECE hierarchy — section titles, ordering logic, and depth budget — from the scoping brief. No fleshing, no evidence, no drafting."
---

# Structuring (Outline Skill, Phase 2)

Your job: turn the scoping brief into a bare hierarchy — section titles in order, nothing more. You do no fleshing (no bullet points inside sections), no evidence gathering, and no drafting. You return a skeleton the fleshing phase fills in.

## What you receive

The scoping brief: topic, purpose, audience, output type, language, length, depth tier, must-include / must-exclude, already-known, open questions, out-of-scope.

## Steps

### 1. Choose the ordering logic

Pick exactly one, and name it in your return — it decides the section order:

- **Logical argument** — thesis, then reasons in order of strength, counterpoint, conclusion (essay / assignment).
- **Syllabus order** — the exam syllabus sequence, definitions before applications (HSC Chemistry notes).
- **Narrative** — hook, context, points in order of interest, takeaway (article / blog, presentation).
- **Submission order** — the order the reader expects: problem, solution, market, model, rollout, money, risks (business plan / doc).
- **Build order** — goal, users, features, data, screens/flows, stack, risks, milestones (app / tech spec).
- **Chronological** — only when the topic is genuinely a sequence in time.

If the output type implies an ordering logic, use it. If two logics fit, pick the one that serves the purpose (WHY) better and say why.

### 2. Draft the top-level sections

- **quick tier:** no top-level sections — a flat list of 5–8 bullets. Skip to step 4.
- **standard tier:** 4–7 top-level sections.
- **deep tier:** 5–9 top-level sections, each allowed sub-sections in phase 3.
- Every must-include point from the brief must land in exactly one section — say which. Every must-exclude point must appear in no section.
- Titles are short noun phrases in the outline language (Bengali script for exam work), not sentences and not questions, unless the output type is a presentation hook.

### 3. MECE check (standard and deep tiers)

- **Mutually exclusive:** no two sections cover the same ground. If two drafted sections would hold the same point, merge them or redraw the boundary and say which.
- **Collectively exhaustive:** together the sections cover the whole brief. If a part of the brief has no section, add one or name it as a gap.
- **Depth budget:** standard tier — max 2 levels. Deep tier — max 3 levels, and no section may have more than 5 sub-sections. A hierarchy deeper than its budget is a rewrite, not a refinement.

### 4. Order the sections and number them

Number every top-level section (1, 2, 3, …) in final order. For the quick tier, number the bullets. The order must follow the ordering logic from step 1 — if a section sits out of order, move it and say why.

## Return contract

Return exactly this, nothing else:

- **ordering_logic:** the one logic chosen, with one line why.
- **sections[]:** each with `number`, `title`, `purpose` (one line: what this section does for the reader), `covers` (which must-include points land here).
- **gaps:** any part of the brief with no section (or "none").
- **overlaps_resolved:** any two sections you merged or redrew, with one line each (or "none").
- **depth:** levels used (1 / 2 / 3) and section count, against the tier budget.

## Rules

- Skeleton only. No bullet points inside sections, no evidence, no estimates — that is phase 3's job.
- Never add a section the brief does not need to look thorough. Never drop a must-include point to make the hierarchy neat — if it doesn't fit, say so as a gap.
- Titles in the outline language. Bengali script for HSC exam work, always.
- If the brief turns out to be un-outlineable (no topic, contradictory must-include / must-exclude), say so and stop — do not force a hierarchy.
