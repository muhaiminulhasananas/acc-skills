---
name: cost-aware-llm-pipeline
description: Cut LLM API spend without cutting quality — route by task complexity, cache stable prompt prefixes, track budgets immutably, and retry narrowly. Use when building or optimizing an application that calls LLM APIs at volume.
---

# Cost-Aware LLM Pipeline

Most LLM bills are dominated by easy calls sent to expensive models, repeated context re-billed every request, and retries that multiply both. This skill attacks those three, in that order, while protecting quality where it matters.

## 1. Route by complexity

Classify each task before choosing a model:

| Tier | Tasks | Model class |
|---|---|---|
| Trivial | classification, extraction, formatting, yes/no checks | smallest/cheapest |
| Standard | summarization, drafting, routine Q&A, simple code | mid-tier |
| Hard | multi-step reasoning, ambiguous judgment, high-stakes output | strongest |

Rules that make routing work:

- Route on **task type and input features** (length, ambiguity signals), not on hope. A cheap classifier or even deterministic rules (regex, length, keyword) often suffices to pick the tier.
- **Escalate on failure**: if the cheap model's output fails validation (schema, confidence, sanity checks), retry once on the next tier. Escalation-on-evidence beats sending everything to the top tier "just in case".
- Measure quality per tier on a sample before trusting the routing; re-measure when models or prompts change. Prices and model names change constantly — look up current pricing rather than hard-coding figures from memory.

## 2. Cache the stable prefix

System prompts, instructions, tool definitions, and reference documents that repeat across calls are prime prompt-cache material:

- Order prompts **stable-first, variable-last**: instructions and documents up front, the per-request input at the end. Caches match on prefixes; a timestamp or user name at the top poisons everything after it.
- Keep the stable block byte-identical across calls — no incidental whitespace or ordering changes.
- For repeated identical *requests* (same input, deterministic settings), a result cache keyed by content hash (see `content-hash-cache-pattern`) can skip the call entirely.

## 3. Track spend immutably

- Log every call: model, input/output tokens, cached tokens, cost, task type, latency, success. Append-only; corrections are new records, not edits.
- Aggregate by task type and tier to find where money actually goes — usually one unglamorous high-volume task, not the fancy reasoning calls.
- Set **budgets with teeth**: per-run, per-day, or per-user caps that degrade gracefully (route down a tier, queue, or refuse with a clear message) instead of discovering the overrun on the invoice.
- Alert on anomalies: a retry loop or a prompt change that doubles token counts should page someone the same day.

## 4. Retry narrowly

- Retry only transient failures (rate limits, 5xx, timeouts) with exponential backoff and jitter, capped attempts.
- Never blind-retry validation failures on the same model/prompt — that buys the same wrong answer repeatedly. Escalate tier or fix the prompt instead.
- Make calls idempotent where the provider supports it, so a retry can't double-charge or double-act.

## 5. Shrink the tokens themselves

- Trim context: retrieve only relevant chunks instead of stuffing whole documents; summarize conversation history rather than resending it forever.
- Constrain output: ask for the format and length you need (JSON schema, bullet cap). Output tokens usually cost more than input.
- Batch where latency allows: provider batch APIs are often substantially cheaper for offline work.

## Composition sketch

```
request → classify tier → assemble stable-prefix prompt
        → budget check → call (cache-aware) → validate output
        → fail? escalate tier once : return
        → log usage immutably (always, even on failure)
```

## Pitfalls

- **Routing everything cheap** and paying in quality, rework, and user trust. The goal is right-sizing, not minimizing.
- **Caching with variable data in the prefix** — cache hit rate near zero, savings imaginary. Verify hit rates in logs.
- **No per-task attribution**: a single total bill tells you nothing about what to fix.
- **Retries without caps** turning a provider outage into a self-inflicted invoice.
- **Stale pricing assumptions**: re-check current model prices and cache discounts before optimizing around them.

## Verification gate

- [ ] Spend is attributable by task type and tier from logs.
- [ ] Routing quality measured on samples, escalation path tested.
- [ ] Cache hit rate observed in production logs, not assumed.
- [ ] Budget caps demonstrably trigger (tested, not just configured).
- [ ] Retry policy distinguishes transient errors from bad output.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
