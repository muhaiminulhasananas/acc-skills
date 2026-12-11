---
name: gap-analysis
description: "Use after each research cycle in a recursive-research run: check coverage, contradictions and named gaps, and decide whether to spawn bounded follow-up threads (the recursion) or hand over to verification when a stop condition hits."
---

# Gap Analysis (Recursive Research, Phase 3)

Your job: you are the recursion engine. After each cycle, you decide whether
the run recurses — spawns follow-up research into gaps — or stops. You do no
web searching and no verification. You return a dispatch decision the
orchestrator acts on.

## What you receive

All cycle checkpoints so far (`ciclo-NN.md`), `hallazgos.md`, `hilos.md`,
`estado.md`, the scoping plan (budgets, stop conditions, tier), and today's date.

## Steps

### 1. Coverage check

- For each thread, compute coverage from `hallazgos.md` against the thread's
  boundary (distinct sub-questions the boundary implies).
- List every thread below 80% with the specific sub-questions still unanswered.
  A thread is not "covered" because many pages were read — only answered
  sub-questions count.

### 2. Contradiction check

- Compare new findings against earlier ones. List every direct contradiction
  with both sides' sources and tiers. A contradiction is a gap: it needs a
  follow-up thread aimed at adjudicating it, not a silent pick of one side.
- If a contradiction cannot be adjudicated within the budgets, it goes in
  `gaps.md` at synthesis — never dropped.

### 3. Name the gaps — the only source of recursion

- From the open questions in the latest checkpoint and the coverage check,
  write each gap as a concrete next search: a question plus the query that
  would answer it. A vague question ("learn more about X") is not a gap —
  it is noise and is discarded.
- Rank gaps by: (a) how directly they block the user's WHY, (b) whether a
  Tier 1/2 source plausibly exists for them, (c) whether they are new (not
  a repeat of a gap already chased and closed).
- A gap that was already chased in an earlier cycle and came back empty is
  closed, not re-spawned. Record it as exhausted.

### 4. Spawn follow-up threads (bounded recursion)

- Spawn at most **2 follow-up threads per cycle**, only from the top-ranked
  named gaps, and only while depth < 3 (seed depth 0 → follow-up depth 1 →
  follow-up-of-follow-up depth 2; depth 3 is never spawned).
- Each follow-up thread gets: `label`, `query`, `parent_thread`,
  `depth`, `gap_it_answers`, `covers`, `does_not_cover`.
- Append them to `hilos.md` with their depth and state (`open`).
- If no named gap qualifies (no concrete next search, depth cap hit, or
  follow-up budget used), spawn nothing — say so explicitly.

### 5. Compute saturation and check the stop conditions

- `saturation = new findings this cycle / accumulated findings`.
- Check each stop condition from the run contract in order:
  1. Saturation ≤5% for 2 consecutive cycles → **close (reached-track)**.
  2. Every thread ≥80% covered AND ≥3 Tier-1 sources per thread (or Tier
     1+2 combined where the field has few Tier-1 sources) → **close**.
  3. Cycle cap reached or per-cycle budget exhausted → **close (not reached)**.
  4. User said stop → **close (not reached)**.
- Update `estado.md` with the new saturation, coverage, and the decision.

## Return contract

Return exactly this, nothing else:

- **decision:** `recurse` or `close`.
- **coverage[]:** per thread: `label`, `coverage_pct`, `unanswered_subquestions[]`.
- **contradictions[]:** each with `claim_a`, `claim_b`, `sources_a[]`,
  `sources_b[]` (or "none").
- **gaps[]:** each with `question`, `next_search_query`, `blocks_why`
  (yes/no + one line), `already_chased` (yes/no).
- **follow_up_threads[]:** spawned this round (max 2), each with `label`,
  `query`, `parent_thread`, `depth`, `gap_it_answers`, `covers`,
  `does_not_cover` (or "none spawned" + why).
- **saturation:** this cycle's value and the previous cycle's, for the
  2-consecutive-cycle check.
- **stop_condition_hit:** which one, if any (or "none").
- **next_thread:** which thread the next cycle works on (lowest coverage,
  follow-ups first if they outrank seeds on blocking the WHY).

## Rules

- Recursion comes only from named gaps. Curiosity is not a gap.
- Never spawn past depth 3. Never spawn more than 2 per cycle. Never
  re-spawn an exhausted gap.
- A cycle that returns nothing new is data (saturation rising), not failure
  — record it and let the stop conditions decide.
- Never verify claims yourself — that is the verification phase. You only
  flag contradictions for it to adjudicate.
