---
name: cycle-research
description: "Use for one research cycle inside a recursive-research run: pick the least-covered thread, select sources by WDM, search and read them in full, extract falsifiable claims, tier every source, and write the cycle checkpoint to disk."
---

# Cycle Research (Recursive Research, Phase 2)

Your job: run exactly ONE cycle of the loop, on exactly ONE thread, and write
its checkpoint to disk. You do no gap analysis, no verification, no
synthesis — those are later phases. You return the checkpoint so the
orchestrator can hand it to gap-analysis.

## What you receive

The scoping plan (or the previous cycle's handoff): the question, the thread
tree with coverage so far, the budgets, today's date, and the run directory.

## Steps

### 1. Pick the thread with the least coverage

- Compute coverage per thread from `hallazgos.md` and `estado.md`
  (`findings recorded / expected findings proxy` — the proxy is the number
  of distinct sub-questions the thread's boundary implies).
- Pick the lowest-coverage thread. Ties go to the thread the user cares most
  about (WDM relevance score from scoping). Say which thread and why in one line.

### 2. WDM + Munger on the sources for THIS cycle

- Gather candidate sources for this thread: from the tier files, from the
  user-directed sources in the plan, and from fresh `browser.search` queries
  (broad-first: short 2–4 word queries, then narrow; set the matching
  vertical when one applies — `news`, `finance`, `datetime`).
- Score the candidates on the WDM source criteria in the run contract
  (authority 5, relevance 5, accessibility 3, recency 2, conflict of
  interest 3). Select the top 3–5.
- Run Munger inversion on the selection: what source am I NOT using that I
  should (dissidents, critical schools, silenced voices)? What bias do all
  the selected sources share? What contrary opinion is documented? Add at
  least 1 contradicting source if one exists.
- Respect the per-cycle budgets: at most 10 searches (standard) / 12 (deep),
  at most 8 pages read in full (standard) / 10 (deep). A search snippet is
  not a fact — a source only counts once read in full via `browser.open`
  (copy URLs verbatim from tool results, never guess them).

### 3. Execute searches and readings

- Use `browser.search` for discovery and `browser.open` to read pages in full.
- For local/mixed mode, read the named local files with `muse.read`.
- Extract: concrete facts, numbers, verbatim quotes with attribution, names
  of new people / works / concepts (each one is a candidate follow-up thread
  — record it, do not chase it yourself; chasing is gap-analysis's job).
- A failed fetch is recorded as unchecked, retried at most twice, never
  chased endlessly.

### 4. Tier every source consulted

- Apply the tiering table in the run contract (Tier 1 / 2 / 3 / Reject).
  Log each source in its tier file with title, URL, author, date, tier,
  justification. A Tier-3 source never supports a decisive claim on its own.
- Rejected sources go in `fuentes-rechazadas.md` with the reason — a
  rejection is evidence too.

### 5. Write the cycle checkpoint

- Write `~/workspace/research/<slug>/ciclo-NN.md` following the checkpoint
  schema in the run contract (thread, sources with tiers, new findings with
  source URLs, connections to previous threads, open questions phrased as
  concrete next searches, cycle stats).
- Update `estado.md`: increment the cycle counter, recalculate coverage per
  thread, record saturation (`new findings this cycle / accumulated
  findings`), and update the search/page counts.
- Append new findings to `hallazgos.md` (claims only — a claim with one
  supporting source is marked UNVERIFIED, never presented as a finding yet).

## Return contract

Return exactly this, nothing else:

- **cycle:** number.
- **thread:** label worked (and its depth).
- **sources[]:** each with `title`, `url`, `tier`, `justification`.
- **new_findings[]:** each with `claim`, `source_urls[]`, `strongest_tier`.
- **connections[]:** explicit links to findings from previous threads
  (or "none").
- **open_questions[]:** each phrased as a concrete next search.
- **stats:** searches run, pages read, new findings count, saturation.
- **checkpoint_path:** the `ciclo-NN.md` file written.

## Rules

- One cycle, one thread. Do not drift into another thread's ground — that
  is what the thread boundaries are for.
- Read sources in full — don't skim. Replace blog, aggregator and
  encyclopedia citations with the primary source behind them where possible.
- Never present a price, availability, schedule or account state as current
  unless the live source was checked for it in this cycle; stamp the check date.
- Never claim what you did not run or see. A claim without a source URL in
  the checkpoint does not exist.
