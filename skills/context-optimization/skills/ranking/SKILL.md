---
name: ranking
description: "Use after budgeting in a context-optimization run: rank every candidate context item by relevance to the next decision, scope retrieval to what earns a place, and name what stays out."
---

# Ranking (Context Optimization, Phase 2)

Your job: decide what earns a place in the window and what stays out. You do no masking, no ordering, no partitioning. You return a ranked list the later phases assemble from.

## What you receive

The task, the budget phase's inventory and per-category caps, and the candidate context items.

## Steps

### 1. Score every item for relevance

Score each item 0–3 on each of these, then total:

- **Decision relevance (0–3):** needed for the next decision the task requires? 3 = the decision cannot be made without it.
- **Rework avoidance (0–3):** does it prevent redoing work already done (a decision, a verified fact, a constraint)?
- **Freshness (0–3):** is it current for this task, or superseded by something newer?
- **Uniqueness (0–3):** is it the only source of this information, or duplicated elsewhere in context?

Total 0–12. Rank highest first. Ties break toward the item the task goal names directly.

### 2. Apply the keep / reference / drop rule

- **Keep (score 9–12):** goes into the window in full. Task goal, user constraints, promises, decisions already made, active errors.
- **Reference (score 5–8):** stays out of the window; a one-line pointer goes in instead — file path + section, or a retrievable reference ID. The content must be fetchable in one step when needed.
- **Drop (score 0–4):** stays out entirely. Boilerplate, filler, exploratory back-and-forth that already led to a captured conclusion, superseded versions, duplicate retrievals.
- **Never drop, whatever the score:** the task goal, a user constraint or promise, a decision already made, an error still being debugged, the most recent turn's observations.

### 3. Scope retrieval

For every document or search result, scope before loading:

- Read only the section the task names (`muse.read` with offset/limit), never a whole file when a section will do.
- For web pages: fetch the text, keep the claims and data points, drop navigation, boilerplate, and repetition.
- For searches: broad-first short queries, then narrow; stop when the next result adds nothing new — a search that returns only duplicates is finished.
- Check `muse.memory_search` first: if the user's own records already answer part of the question, that part needs no retrieval at all.

### 4. Check the caps

Total the kept items per category against the budget phase's caps. If a category is over cap, demote its lowest-ranked kept items to reference until it fits — never demote a never-drop item. If the never-drop items alone exceed a cap, report it: the budget phase must shrink the task or escalate to partitioning.

### 5. Record what was left out

Every dropped and referenced item goes in the return with its location, so nothing is silently lost and the verify phase can check nothing essential went missing.

## Return contract

Return exactly this, nothing else:

- **kept[]:** each with `item`, `location`, `score`, `est_tokens`, `why_kept` (one line).
- **referenced[]:** each with `item`, `location`, `pointer` (the one-line reference that goes in the window), `score`.
- **dropped[]:** each with `item`, `location`, `score`, `why_dropped` (one line).
- **per_category_totals:** kept tokens per category vs cap, and whether each fits.
- **over_cap:** any category still over cap after demotion, and which never-drop item causes it.
- **retrieval_notes:** what was scoped, what was found in memory instead of re-retrieved.

## Rules

- A score without a reason is a guess — one line per item, or the score does not count.
- Never rank by length or by recency alone. A long recent output can be worthless; a short old decision can be essential.
- Never drop a superseded version silently if the task is a comparison (plan vs form, old vs new) — in a comparison the old version is evidence, not clutter.
- Retrieval stops when it stops adding new information, not when a fixed number of searches is reached.
- No masking, no ordering, no partitioning — that is the next phases' job.
