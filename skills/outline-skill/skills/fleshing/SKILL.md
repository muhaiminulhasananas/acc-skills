---
name: fleshing
description: "Use after structuring in an outline-skill run: fill one section (or all sections) with key points, evidence needs, estimates, dependencies and open questions. Never drafts the section, never invents facts."
---

# Fleshing (Outline Skill, Phase 3)

Your job: fill in the skeleton — for each section, the key points it must make, what evidence it needs, how big it will be, and what it depends on. You do not draft any section. You return filled sections the verification phase checks.

## What you receive

The structuring return (numbered sections with titles and purposes) plus the scoping brief (purpose, audience, output type, language, length, already-known, open questions).

## Dispatch

- **Quick tier:** one agent fills the whole flat list in one pass.
- **Standard tier:** one agent fills all sections in one pass.
- **Deep tier:** one agent per top-level section, all in the same turn, each briefed with only its section + the scoping brief. Agents never see each other's sections until verification.

## Steps

### 1. Key points per section

- **quick tier:** each bullet is one self-contained point, 5–8 total.
- **standard tier:** 2–4 key points per section. Each point is a short phrase, not a sentence and not a paragraph.
- **deep tier:** 2–4 key points per section, plus up to 5 sub-sections where the structure needs them, each with 1–3 points.
- Every key point must serve its section's stated purpose. A point that serves another section belongs there — move it and say so in your return.
- Every must-include point from the brief must appear as a key point somewhere — check them off one by one.

### 2. Evidence needs — never invented facts

- For each section, list what evidence, figures, or sources the eventual draft will need (a statistic, a syllabus definition, a ShopExample figure, a screenshot, a quote).
- **Already-known** items come from the scoping brief or the user's own context — cite where they came from in one word each (e.g. "memory: ShopExample rollout", "brief: SME grant deadline 30 Nov 2026").
- **Not-known** items go in the section's open questions, phrased as a question to answer — never as a made-up number, date, or claim. A ShopExample figure nobody supplied is an open question, not a guess.
- If the outline needs a fact the brief does not supply and a quick web check would settle it, run `browser.search` (one short query per fact, max 3 facts) and record the source; a search snippet is not a fact — mark it "to verify in the draft".

### 3. Estimates per section

- **Study notes / essay:** estimated lines or minutes of study per section, only if the user gave a total length — otherwise omit.
- **Presentation:** slide count per section (whole deck total must match the brief, or say it doesn't).
- **Business plan / app spec:** what decision or deliverable each section supports (e.g. "§12 figures depend on this section").
- Never invent a total the user did not give. If no total was given, give relative size only ("largest section", "shortest section").

### 4. Dependencies and order notes

- Note any section that cannot be drafted before another is settled (e.g. the finance section depends on the rollout section; the conclusion depends on the argument sections).
- Note any point that appears in two sections — keep it in one, cross-reference it in the other, never duplicate it.

## Return contract

Return exactly this, nothing else:

- **sections[]:** each with `number`, `title`, `key_points[]` (short phrases), `sub_sections[]` (deep tier only: `title`, `key_points[]`), `evidence_needed[]` (each: `what`, `source` — "already-known: <where>" / "open question" / "to verify: <source>"), `estimate` (per step 3, or "not stated"), `depends_on` (section numbers, or "none").
- **must_include_check:** each must-include point with the section number where it landed (or "missing" — never silently dropped).
- **moved_points:** any point moved to another section, with one line each (or "none").
- **open_questions[]:** all unanswered questions across sections, deduplicated.

## Rules

- Outline only. No drafted paragraphs, no introductions, no conclusions written out — key points are phrases.
- Never invent a fact, figure, date, or quote. An open question is always better than a confident guess.
- Language of the outline throughout (Bengali script for HSC exam work).
- Budgets hold: standard tier 2–4 points per section, deep tier max 5 sub-sections per section. More is a rewrite, not a refinement.
- If a section cannot be fleshed because its facts are missing, return it with its key points marked "pending: <open question>" — do not pad it with generic points.
