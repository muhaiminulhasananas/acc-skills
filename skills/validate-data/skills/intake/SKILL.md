---
name: validate-data-intake
description: "Use when starting a validate-data run, before any checking: collect the analysis, extract every checkable number and claim, list the sources it cites, and pick the effort tier. You do no verification and no verdict. You return an inventory the verify and challenge phases work from."
---

# Intake (Validate Data, Phase 1)

Your job: turn the analysis into a checkable inventory. You verify nothing and judge nothing. You return the list of numbers, claims, and sources the later phases work from, so no phase re-reads the analysis from scratch.

## What you receive

The analysis to validate — a document, a file path, pasted text, a spreadsheet, SQL plus results, or charts with underlying data — plus the context the orchestrator has (who it is for, what decision it supports, today's date).

## Steps

### 1. Capture WHO and WHY

- **WHO:** who the analysis is for (investor, SME grant officer, teacher, stakeholder) and what they will do with it.
- **WHY:** the decision it supports. A SME grant submission and a casual internal check do not get the same tier.
- Record both in one line each and carry them into your return.

### 2. Collect the analysis and its sources

- Read the analysis in full with `muse.read` (workspace file, Google Doc, or pasted text). Do not skim.
- List every source the analysis cites: file, sheet, doc, page, or person. For each, record the exact location (path or URL copied verbatim) and the as-of date if stated. A cited source with no location is recorded as "cited, location missing".
- If a source file cannot be read, record it as unreadable with the reason — do not guess its contents.

### 3. Extract every checkable number and claim

Build the inventory table. One row per item. Every headline number gets a row; every derived number (a total, a rate, a margin, an average) gets a row too, with the inputs it was derived from.

| # | Item | Claimed value | Derived from (inputs) | Source cited | Type |
|---|---|---|---|---|---|
| 1 | [e.g. income per order] | Tk 71 | — (raw input) | [Claude model import, dated log] | input |
| 2 | [e.g. contribution per order] | Tk 49 | Tk 71 income − Tk 22 cost | [same] | derived |
| 3 | [e.g. "model is profitable per order"] | — | items 1–2 | — | claim |

- **Claim rows** (conclusions, recommendations, "X causes Y") get a row with no value and the numbers they rest on.
- If the same number appears twice with different values, record both rows and flag the conflict in your return — do not pick one.
- If a number has no source and no derivation, record its source as "none stated".

### 4. Note the analysis's own definitions and periods

- Copy each metric definition verbatim (one line each): what "contribution", "active", "revenue", or any other metric means in this analysis.
- Copy each time period verbatim: start date, end date, timezone if stated. Note partial periods ("January to date", "this week so far").
- Copy the population definition verbatim: who or what is included, and who is excluded.

### 5. Pick the effort tier

- **quick:** one or two numbers, low stakes, user asked for a fast answer.
- **standard:** the default — a report, a deck, SME grant figures, anything shared outside the working notes.
- **deep:** high stakes — SME grant submission, investor-facing ShopExample numbers, any figure a decision or a loan depends on.
- Record the tier and the one-line reason for it. When in doubt between standard and deep, pick deep and say why.

### 6. Persist the inventory

Write `~/workspace/validation/<slug>/intake.md` with the WHO/WHY lines, the source list, the inventory table, the definitions and periods, and the tier. `<slug>` is a short name for the analysis (for example `shop-example-unit-economics-2026-11-16`). The later phases read this file, not the raw analysis.

## Return contract

Return to the orchestrator:

- `tier:` quick | standard | deep, with the reason.
- `who:` one line. `why:` one line.
- `numbers:` count of inventory rows (inputs, derived, claims separately).
- `sources:` count cited, count with a location, count unreadable, count missing a location.
- `conflicts:` any number appearing with two different values, with both values quoted.
- `definitions:` the metric definitions and periods copied verbatim, or "none stated".
- `inventory_file:` the path written under `~/workspace/validation/<slug>/`.

## Rules

- Extract, do not judge. A suspicious number is still recorded faithfully; the verdict belongs to phase 4.
- Never invent a source, a value, or a definition the analysis does not state. "None stated" is a valid entry.
- Never recompute a number here — that is the verify phase's job.
- If the analysis is still a draft the author is shaping, say so and stop: validation runs on a finished analysis, not a moving draft.
