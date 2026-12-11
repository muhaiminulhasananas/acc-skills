---
name: browser-search-query
description: "Use when starting a browser-search run, before any searching: turn the user's question into 2-5 concrete search queries with language, vertical, and time range chosen, plus the stop rule for the run. Do NOT use to run a search or open a page — that is the fetch phase — or to verify a claim, which is the verify phase."
---

# Query (Browser Search, Phase 1)

Your job: turn the user's question into a search plan. You run no search and open no page. You return a plan the fetch phase executes.

## What you receive

The user's question, as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the question's topic first. The user's own records outrank a web guess — if the answer is already in their context, say so and narrow the question to only what is still unknown.
- Note anything already known in your return, so the fetch phase never re-searches it.

### 2. Capture WHO and WHY

- **WHO:** who the search is for and the relevant context — the user's domain, goals, and constraints. Pull this from the context you were given; ask only if it changes the answer.
- **WHY:** what the search result will be used for — a decision, a purchase, a report, a submission. Record it in one line and carry it into the plan.

### 3. Decide whether this skill fits — count the decisive sub-questions first

- Count the decisive sub-questions: each distinct fact the answer must contain to be complete. A branch, a bank's terms, and a template's acceptance are three sub-questions, not one.
- **1 sub-question** — continue as one run.
- **2–3 sub-questions** — split: one browser-search run per sub-question, in order, each with its own full budget (6 searches, 8 fetches, 2 waves). Write the split into the plan as `sub_questions[]`, one stop rule each. This run's plan covers only the first sub-question; the orchestrator runs the rest the same way.
- **4 or more sub-questions, or a full report** — say so and stop: hand the question to deep-research.
- If the question is a live price, stock, availability, booking, or account check, say so and stop: the live source must be checked directly.
- If the question is one fact, one comparison, or one current check, continue.

### 4. Write 2–5 queries — broad-first

- Write the first query broad: 2–4 words, the core topic, no filters.
- Write the next queries narrower: one adds the distinguishing term (a place, a year, a brand), one adds the angle the user cares about (price, speed, rule, date).
- Keep every query in the language of the content it seeks. English for technical topics, the user's language for general or cultural topics.
- Cap the plan at 5 queries. A sixth query means the question is too wide for one operation — say so and stop.

### 5. Set language, vertical, and time range per query

- **Language:** `--lang` equivalent — pass `lang` with each query. Technical topic: `en`. General or cultural topic in the user's language: the user's locale. Fallback rule: if the preferred locale returns 0 results, retry with `en`.
- **Vertical:** set `news` for news, `sports` for sport, `weather` for weather, `finance` for markets and money, `datetime` for dates and times. Leave it unset for all other queries.
- **Time range:** set `day`, `week`, `month`, or `year` only for time-sensitive questions (benchmarks, prices, news, releases, versions). Leave it unset for stable facts.

### 6. Name the stop rule

- State the exact condition that ends the run with an answer: the one fact found in 2+ sources, or the comparison covered for both sides.
- State the exact condition that ends the run without an answer: the budget is spent, or the sources contradict each other with no primary source to settle it.

## Return contract

Return exactly this, nothing else:

- **question:** verbatim or lightly normalised.
- **summary:** 1–2 sentences on the search strategy.
- **today:** today's date, stamped into the plan.
- **already_known:** what the user's own context already answers (or "nothing").
- **queries[]:** each with `query`, `lang`, `vertical` (or "none"), `time_range` (or "none"), `rationale`. All queries in this plan serve ONE sub-question only.
- **sub_questions[]:** every decisive sub-question in the task, each with its own stop rule; the one this run answers is marked `this_run: yes`, the rest `this_run: no` (the orchestrator runs one operation per sub-question).
- **stop_rule:** the condition that ends the run with an answer, and the condition that ends it without one.
- **out_of_scope:** anything the question does not ask for, so later phases don't drift into it.

## Rules

- Concrete queries, not vague topics: every query must be answerable by a web search.
- No searching, no fetching, no conclusions — that is the next phase's job.
- Never plan a query that needs a login, a purchase, or a form submission to answer.
- A plan missing WHO, WHY, queries, or the stop rule is incomplete — fix it before dispatching.
