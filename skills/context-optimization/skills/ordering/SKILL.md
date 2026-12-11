---
name: ordering
description: "Use after ranking in a context-optimization run: order the kept context cache-friendly — stable content first, dynamic content last, critical items at the attention-favoured edges."
---

# Ordering (Context Optimization, Phase 3)

Your job: put the kept context in the order that wastes the least work and loses the least attention. You do no masking, no partitioning, no content changes. You return an ordered assembly plan the orchestrator follows.

## What you receive

The task, the ranking phase's kept list, and the budget phase's caps.

## Steps

### 1. Sort stable first, dynamic last

Order the context so content that never changes within the session comes first and content that changes every turn comes last:

1. Task goal and standing instructions (most stable — the same across the whole run)
2. Tool definitions and fixed templates
3. Reused reference material: the ranked kept documents, checklists, few-shot examples
4. Conversation history that matters (decisions, constraints — grows, but shares its prefix with prior turns)
5. Current query and dynamic content (least stable — always last)

### 2. Keep the stable prefix byte-stable

- Never interpolate a timestamp, date, session counter, request ID, or version number into the stable prefix. Even a single whitespace change in the prefix invalidates everything cached downstream of it.
- Put dynamic metadata (today's date, run number) in a separate message or in the dynamic section at the end, never in the stable prefix.
- Pin the task goal and standing instructions as immutable strings for the whole run. If they must change, say so explicitly and expect the cost of re-establishing the context that follows.

### 3. Place critical items at the attention-favoured edges

Attention is strongest at the beginning and the end of a context and weakest in the middle (lost-in-the-middle). So:

- **Beginning:** task goal, hard constraints, promises, the one decision this run must produce.
- **End:** the current question, the next action, the exact output format expected.
- **Middle:** supporting evidence, background, retrieved material — the items the task can still succeed without re-reading.
- If a middle item is critical, add an explicit marker (`NOTE: <one line>`) at the end pointing back to it — never rely on the model noticing it mid-context.

### 4. Group by purpose, not by arrival

Keep all items serving one decision together. Do not interleave unrelated material: a debugging trace, a retrieved document, and a planning note in one stretch force the reader to re-orient three times. One purpose per block, blocks in the order the decisions are needed.

### 5. Honest limits — state them in the return

Muse exposes no cache hit rate and no KV-cache control. Ordering helps because the runtime reuses stable prefixes across turns, but:

- Never report a cache hit rate, cost reduction, or latency reduction you did not measure.
- Never promise one. The return states the ordering applied and why, not a performance claim.

## Return contract

Return exactly this, nothing else:

- **ordered_plan[]:** the kept items in final order, each with `position`, `item`, `block` (stable / reference / history / dynamic), `why_here` (one line).
- **stable_prefix:** the exact stable content (goal + instructions + templates) pinned for this run.
- **dynamic_tail:** the dynamic content placed last.
- **edge_items:** the critical items placed at the beginning and the end, and what each is for.
- **prefix_risks:** anything that could still break prefix stability (a date, a counter, a reworded template) and where it lives.
- **measured_claims:** none, unless a measurement was actually run — say "no cache metrics available in Muse" when that is the case.

## Rules

- Order is not content: never rewrite, summarize, or drop an item while ordering it. That is ranking's or masking's job.
- Never move a never-drop item (goal, constraint, promise, active error, most recent turn) into the middle to make the order prettier.
- If two orderings conflict (stable-first vs critical-at-the-edge), the critical item wins the edge and the stable prefix starts immediately after it.
- No masking, no partitioning — that is the next phases' job.
