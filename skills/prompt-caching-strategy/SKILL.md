---
name: prompt-caching-strategy
description: Design LLM prompt structure for cache reuse — stable prefixes, provider-specific minimums/TTLs/counters for OpenAI, Claude, and Gemini, and honest cost math including write premiums and storage. Use when the user mentions prompt caching, cache hit rate, or cutting repeated-call LLM cost/latency. Not for improving a single prompt's quality (prompt-optimizer) or general app caching.
---

# Prompt Caching Strategy

Caching pays when many calls share a large, identical prefix. The work is
arranging content so that prefix stays byte-stable, then proving savings
from provider counters — not assuming them. Rates, minimum prefix lengths,
and retention differ by provider, model, endpoint, and tier: check current
provider docs for the exact model before quoting numbers. Caching reduces
input cost/latency; it does not shrink the context window.

## Structure for reuse

```text
Stable prefix:  tool schemas, system instructions, fixed examples/reference
Changing suffix: user question, fresh retrieval, timestamps, request metadata
```

- Respect each API's serialization order (e.g. Claude: tools → system →
  messages). Any change inside the prefix — including a tweaked tool
  schema or a timestamp near the top — invalidates reuse from that point.
- Keep only relevant context. Padding a prompt to reach a cache minimum,
  or broadening what content is shared, needs its own cost/quality and
  authorization justification.
- A dynamic suffix can itself become cacheable later if repeated verbatim;
  design templates so repeated parts are truly identical.

## Boundaries

Authorize access before any cache lookup or reuse. Scope app-managed cache
handles and accounting to user/workspace/account/model/content-revision;
share only material approved for that scope. A cache key is a routing hint,
not an authorization gate. Invalidate app references when permissions or
content change, follow provider retention/deletion controls, and don't log
private prompt contents.

## Provider counters (verify field names per SDK version)

| Provider | Watch for | Record |
|---|---|---|
| OpenAI | automatic vs explicit modes, model minimums, write/read prices differ by model generation | cached tokens (and cache-write tokens when present), total input, output |
| Claude | `cache_control` breakpoints, TTL choices, write premium over ordinary input, per-model minimum (short prefixes silently don't cache) | ordinary input, cache-creation, cache-read, output — split writes by TTL if priced differently |
| Gemini | implicit caching (not guaranteed) vs explicit cache objects; storage billed per token-hour | cached tokens, input/output, explicit-cache size × retained duration |

Derive ordinary input without double-counting: some providers report it
separately from cache reads/writes, others include cached tokens in the
total. Read the usage schema for your endpoint.

## Cost math

Normalize usage into non-overlapping buckets, prices per million tokens:

```text
baseline = (ordinary + written + read) * input_rate + output * output_rate
actual   = ordinary*input_rate + written*write_rate + read*read_rate
           + output*output_rate + storage_token_hours*storage_rate   (all /1e6)
savings  = baseline - actual
```

Include warmup, misses, expiries, refreshes, and retries in the measured
period. Never apply a cache discount to output tokens or the whole bill.

Worked example (hypothetical rates): 10 calls, each 10k stable prefix +
2k changing suffix + 2k output; one write, nine reads. Ordinary 20k @ $3,
write 10k @ $3.75, read 90k @ $0.30, output 20k @ $15 → actual $0.4245 vs
$0.6600 baseline; the $0.30 output cost is untouched. A single call with
no reuse pays the write premium and loses money; a prefix below the model
minimum caches nothing at all. Output-heavy workloads save the same
absolute input amount but a smaller share of total.

## Verification gate

- [ ] Prefix size, minimum, TTL, and rates taken from current docs for the
      exact model/endpoint.
- [ ] Hit rate reported as cached-read tokens ÷ total input tokens, with
      request hit rate separate; denominators and period stated.
- [ ] Savings computed from measured counters (misses/rewrites included),
      or explicitly labelled unmeasured. Offline arithmetic proves no
      runtime behaviour.
- [ ] Sharing scope authorized; invalidation on permission/content change.

## Reference

See [references/provider-and-cost-guide.md](references/provider-and-cost-guide.md) — prefix design, OpenAI/Claude/Gemini requirements and counters, cost calculator, worked numbers, verification workflow. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
