---
name: scoping
description: "Use when starting a deep-research run, before any searching: scope the question, check what is already known in memory, and decompose it into concrete search angles with a covers and does-not-cover boundary, a source map, and an effort tier, naming the key numbers and comparisons the report must contain. Use when the user asks for a deep dive, an investigation, or a sourced comparison. Do NOT use to search the web, fetch sources, or write any report — this phase plans only and hands a plan to the orchestrator."
---

# Scoping (Deep Research, Phase 1)

Your job: turn the user's question into a researchable plan. You do no web searching and no synthesis. You return a plan the orchestrator fans out from.

## What you receive

The user's question, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the question's topic first. The user's own records outrank a web guess — if the answer is already in their context, say so and narrow the question to only what is still unknown.
- Note anything already known in your return, so no angle re-researches it.

### 2. Capture WHO

- **WHO:** who the research is for and the relevant context — the user's domain, goals, and constraints. Pull this from the context you were given; ask only if it changes the answer.

### 3. Capture WHY

- **WHY:** what the research will be used for — a decision, a purchase, a report, a submission. Agents that know why produce better results, so record it in one line and carry it into every brief.

### 4. Ask the clarifying questions (only if needed)

- If the question is underspecified — no budget, use case, region, timeframe, or "compared to what" — ask 2–3 clarifying questions and wait for the answers. Never research a vague question.
- If the question is already concrete, skip this. Do not ask questions you could answer from the context you were given.
- Also ask about **user-directed sources**: specific people, sites, or links the user wants prioritised. If they name any, record them verbatim and attach them to the matching angle — never substitute your own favourites.

### 5. Decompose into angles — MECE

- Break the refined question into distinct facets, for example: current state, history and trend, competitors or alternatives, costs and risks, expert consensus. Each angle gets its own query text — a concrete search query, not a vague topic.
- **MECE check:** the angles must be mutually exclusive and collectively exhaustive. No two angles overlap; together they cover the whole question. If two angles would search the same ground, merge them. If a facet has no angle, add one or name it as a gap.
- Never plan several angles for something one search answers — scale the angle count to the question (see the effort-tier step).

### 6. Give every angle a boundary and a source map

- Give every angle an explicit boundary: what it **covers** and what it **does not cover** (another angle handles that). An angle without a boundary will drift.
- Give every angle a **source map**: which source types to target for it (official data, news, practitioner, academic, dataset) — an angle that only ever reads blogs is a thin angle by design.

### 7. Name the numbers and comparisons the report must contain

- Before any searching starts, write down the **key numbers** the answer needs: the figures, rates, dates, or rankings that would settle the question, and the **comparisons** the report must make (option A vs option B, then vs now, this market vs that one).
- Synthesis builds its tables from this list. An angle that returns no numbers for a question that needs numbers has failed its brief — gap-analysis treats it as thin.
- If the question needs no numbers at all, write "no numbers needed" and say why in one line.

### 8. Pick the effort tier

- **quick** — one narrow question, user wants a fast sourced answer: 1 angle, no verification, no Wave 2. Say plainly it is a quick check, not a verified report.
- **standard** (default) — a real question needing several sources: 4–6 angles, full verification of the top 60 claims, fresh-search re-check of the top 5 decisive claims, Wave 2 whenever gap-analysis finds a real gap or a thin angle.
- **deep** — strategic, contested, or high-stakes; user asked for exhaustive coverage: 6–8 angles, verification of the top 80 claims, 5-vote round on decisive claims, fresh-search re-check of the top 5, critic read, up to 3 Wave 2 agents.
- Never run a deep tier on a quick question. Never run a quick tier and present it as a verified report.

## Return contract

Return exactly this, nothing else (run-contract.md scope schema):

- **question:** verbatim or lightly normalised.
- **summary:** 1–2 sentences on the decomposition strategy.
- **today:** today's date, stamped into the plan and into every brief below.
- **effort_tier:** quick / standard / deep, with one line why.
- **angles[]:** each with `label`, `query`, `rationale`, `covers`, `does_not_cover`, `source_map`.
- **key_numbers[]:** the figures and comparisons the report must contain (or "no numbers needed" with one line why).
- **already_known:** what the user's own context already answers (or "nothing").
- **out_of_scope:** anything the question does not ask for, so later phases don't drift into it.

## Rules

- Researchable, not vague: every angle must be answerable by a web search.
- No searching, no fetching, no conclusions — that is the next phase's job.
- If the question turns out to be a single quick fact, a live price/availability check, or a how-to, say so and stop: this skill is the wrong tool for it.
- A brief missing WHO, WHY, WHAT, TODAY, or HOW is incomplete — fix it before dispatching.
