---
name: honest-numbers
description: What caveman actually saves — the measured numbers, and the rule against claiming what was not measured. Use before claiming any token or cost saving, and whenever the user asks whether caveman is worth it. Do NOT use to quote headline marketing numbers.
---

# Honest Numbers

Caveman saves tokens sometimes. Caveman costs tokens sometimes. This page says which is which, with the real numbers. Source: the original repo's own docs/HONEST-NUMBERS.md (JuliusBrussee/caveman).

## What is actually measured

| What | Number | How measured |
|---|---|---|
| Output reduction vs a plain "Answer concisely" control | caveman 3%, ultracave 35%, megacave 9% at the median (n=10, single run, output length only) | Repo evals on claude-opus-5-5, skill text 3.1.0, not re-run since 3.2.0 rule changes |
| Input reduction from the skill | 0% | It is an output-style instruction |
| Input cost the skill adds | Not measured yet | The rule text itself is injected input on every call |
| `/caveman-compress` on memory files | 33.2% total input reduction across five fixtures (22.8–49.1% per file) | Repo benchmark script; no general quality-equivalence claim |

## The net effect is usually ~zero

Token-count runs measure output length only. They do not prove the bill got smaller, because a run's bill is mostly input and cache re-reads, which an output-style rule cannot touch.

- **LemonCrow** (300 runs per arm): billed output −44.1%, total cost **+0.06%**. Cached context +1,532 tokens per run.
- **edubraqd** (662 sessions): output 0.3% of all tokens; caveman's net effect on the bill within **±0.2%**.
- **JetBrains** (86 real coding tasks, paired A/B): 8.5% fewer output tokens, no measurable quality loss.

## When caveman loses (net-negative)

- Fixed prompt overhead can exceed any output reduction (repo issue #145: user measured a net loss on terse coding Q&A).
- Agents billed per request or credit: a shorter answer is the same request, so caveman cannot lower the cost.
- Rule re-injection, retries, and cache accounting can overwhelm output savings (one Cursor A/B: 4.3M tokens with caveman vs 1M without).

## Rules

1. **Never claim a saving you did not measure.** No headline numbers — there is no published 65% figure; the repo's own page says so.
2. **Compare billed totals, not output length.** Run the same task with and without caveman, compare the provider usage or billing page. That A/B outranks every repo estimate.
3. **If caveman increases billed cost for a workload, turn it off for that workload.**
4. **This version does not compress memory files** (the original's `/caveman-compress`), so never claim input reduction from it.
5. **Ultracave 35% is output length only, median, n=10, single run** — quote it with those limits or not at all.

## Return contract

Either a measured saving with its method and limits quoted, or "not measured" — never a headline saving figure.
