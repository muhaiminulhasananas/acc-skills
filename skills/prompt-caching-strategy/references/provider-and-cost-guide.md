# Prompt Caching — Provider Mechanics and Honest Cost Math

Depth reference: prefix design, per-provider requirements and counters, the
cost calculator, worked numbers, and a verification workflow that separates
measured savings from hoped-for ones. Rates, minimums, and retention change
by provider, model, endpoint, and tier — the provider's current docs for the
exact model are authoritative; nothing here substitutes for checking them.
Caching cuts input cost/latency on reuse; it does **not** reduce context-window
consumption.

## 1. Prefix design (the whole game)

Cache reuse matches a *prefix*. Arrange requests so the reusable part comes
first and stays byte-identical, and the changing part comes last:

```text
Reusable prefix: approved tools, instructions, stable examples/reference
Changing suffix: current question, fresh retrieval results, request metadata
```

- Respect provider serialization order — e.g. Claude assembles tools, then
  system, then messages; a change early invalidates reuse from that point.
- "Identical" includes tool schemas and relevant request settings, not just
  prose. Reordering tools or tweaking a description busts the prefix.
- Keep timestamps, request ids, user names, and retrieved snippets out of the
  prefix; they belong in the suffix. A dynamic suffix can itself be cached
  later if reused unchanged.
- Choose only relevant context. Padding a prompt to reach an eligibility
  minimum, or broadening data access to share a prefix, needs its own cost
  and quality justification — padding can cost more than it saves.

## 2. Boundaries: caching is not authorization

Authorize access before cache lookup or reuse. Scope application-managed cache
handles and accounting keys to the approved user, workspace, provider account,
model, and content revision; share only material explicitly approved for that
scope. A cache key is a routing/accounting hint, not an authorization gate or
sandbox, and provider-side isolation does not replace your access checks.
Invalidate app references when permissions or content change; follow provider
retention/deletion controls; avoid logging private prompt contents. Context
selection, capabilities, sandboxing, and evidence stay independent of cache
optimization.

## 3. Provider requirements and counters to record

Record endpoint/SDK version alongside counters — field names differ.

| Provider | Verify before designing | Counters to record |
|---|---|---|
| OpenAI | Model-specific automatic vs explicit modes, minimum prefix length, retention, write/read prices (older and newer models differ) | Responses: `usage.input_tokens_details.cached_tokens`, `cache_write_tokens` when present, input/output totals. Chat Completions: `prompt_tokens_details.cached_tokens` |
| Claude | Supported platform, per-model minimum, `cache_control` support and TTL; writes may cost more than ordinary input | `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`; split writes by TTL when rates differ |
| Gemini | Model minimum and API surface: Interactions supports implicit caching; explicit cache objects require GenerateContent | Interactions: `usage.total_cached_tokens`. GenerateContent: `usage_metadata` cache/input/output counters, explicit-cache token count, retained duration |

Authoritative sources: OpenAI prompt-caching guide + pricing pages (and the
Chat Completions usage schema); Claude prompt-caching guide; Gemini caching
guide, GenerateContent caching guide, and pricing. Derivation rules: for
OpenAI, ordinary input = total − cached reads − separately reported writes
(never double-count). For Claude, `input_tokens` already counts ordinary
input separately from reads/writes. A prefix below the model minimum yields
zero cache counters even when marked — check counters, don't assume. Gemini
explicit-cache storage is billed by token count × retained duration, separate
from reads/input/output; implicit hits are never guaranteed. Never copy one
provider's rates or categories onto another.

## 4. Cost calculator

Normalize usage into non-overlapping categories; prices in one currency per
million tokens; split write categories when TTL/modality/tier/model prices
differ; storage in million-token-hours; tools/grounding get their own lines.
Include *all* warmup, miss, expiry, refresh, and retry requests in the period.

```text
baseline = (ordinary + written + read) * ordinary_input_rate / 1e6
           + output * output_rate / 1e6
actual   = ordinary * ordinary_input_rate / 1e6
           + written * cache_write_rate / 1e6
           + read * cache_read_rate / 1e6
           + output * output_rate / 1e6
           + storage_token_hours * storage_rate / 1e6
savings  = baseline - actual
```

The counterfactual holds prompt and output volumes fixed; if warmup traffic
or outputs differ between periods, compare invoices separately. Never apply a
cache discount to the total bill or to output tokens.

```js
function compareCacheCost(usage, rates) {
  const counts = ['uncached', 'written', 'read', 'output', 'storageTokenHours'];
  const prices = ['input', 'write', 'read', 'output', 'storage'];
  for (const [values, keys] of [[usage, counts], [rates, prices]])
    for (const key of keys)
      if (!Number.isFinite(values[key]) || values[key] < 0)
        throw new Error(`${key} must be a finite nonnegative number`);
  const outputCost = usage.output * rates.output / 1e6;
  const storageCost = usage.storageTokenHours * rates.storage / 1e6;
  const baseline = (usage.uncached + usage.written + usage.read)
    * rates.input / 1e6 + outputCost;
  const actual = (usage.uncached * rates.input + usage.written * rates.write
    + usage.read * rates.read) / 1e6 + outputCost + storageCost;
  return { baseline, actual, savings: baseline - actual, outputCost, storageCost };
}
```

Validate inputs (finite, non-negative) — a calculator that accepts NaN will
happily "prove" any savings.

## 5. Worked numbers (hypothetical prices, not quotes)

Ten calls, each a 10,000-token stable prefix + 2,000-token changing suffix +
2,000 output tokens; one prefix write, nine full reads. Rates per million:
input $3.00, write $3.75, read $0.30, output $15.00.

| Category | Tokens | Cost |
|---|---:|---:|
| Ordinary input | 20,000 | $0.0600 |
| Cache write | 10,000 | $0.0375 |
| Cache read | 90,000 | $0.0270 |
| Output | 20,000 | $0.3000 |
| Storage | 0 token-hours | $0.0000 |

Baseline $0.6600 → cached $0.4245, saving $0.2355, write premium included,
output bill unchanged. Output-heavy workloads keep the same absolute input
saving but a smaller share of total. Explicit-cache variant: retaining 10,000
tokens for 2 hours at a hypothetical $1 per million-token-hour adds $0.0200
storage → $0.4445. One-off call: the write costs $0.0375 vs $0.0300 ordinary
— $0.0075 *more*, no reads to recover it. A 500-token prefix under the model
minimum is simply uncached; claiming future hits without counters overstates
savings. Repeated expiry or churning prefixes likewise turn expected savings
into extra cost — break-even needs enough reads per write within retention.

## 6. Decision table

| Workload shape | Verdict |
|---|---|
| Many calls, large stable prefix, small suffix | Cache; measure hit rate |
| Few calls or one-off | Skip; write premium unrecovered |
| Prefix below model minimum | Restructure only if genuinely reusable content exists; don't pad |
| Prefix changes every call (timestamps, per-user data up front) | Fix ordering first; caching second |
| Output-dominated cost | Caching helps little; look at model routing/output limits |
| Long-lived explicit cache, sparse reads | Storage rent may exceed read savings; compute token-hours |

## 7. Verification workflow

1. Capture eligible prefix size and model/platform requirements from current docs.
2. Run offline arithmetic checks (worked example + edge cases: zero reads,
   below-minimum prefix, storage-heavy) before any provider traffic.
3. If traffic is authorized, compare matched requests; aggregate cached
   tokens, all input categories, output, storage, latency, and realized cost
   per approved user/workspace — misses and rewrites included.
4. Report token hit rate (cached reads ÷ total input tokens) and request hit
   rate separately, with denominators and sampling period explicit.
5. No measured traffic → label hit rate, latency gain, and savings
   **unmeasured**. Offline arithmetic proves nothing about runtime behaviour.

Related: prompt-optimizer (quality before reuse), context-budget (caching
still consumes context), cost-aware-llm-pipeline (caching vs routing/retries).
