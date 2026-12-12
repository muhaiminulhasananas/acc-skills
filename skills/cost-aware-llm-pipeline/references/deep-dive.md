# Cost-aware LLM pipeline deep dive: routing, tracking, retries, pricing

## Detail checklist (all must be handled)

1. Activate: building LLM-API apps (Claude, GPT, similar); batches of varying
   complexity; budget ceilings; cutting cost without sacrificing quality on
   complex tasks; multi-model routing; production budget guardrails.
2. Routing by complexity with explicit thresholds and a force-override.
3. Immutable cost tracking: frozen records, tracker returns new instances,
   never mutates; total and over-budget derived, not stored inconsistently.
4. Narrow retries: transient errors only, exponential backoff, capped;
   auth/validation failures fail fast.
5. Prompt caching of long stable system prompts; variable part last.
6. Composition order: route → budget check → cached call with retry → parse
   → append immutable record (also on failure paths where spend occurred).
7. Pricing known per tier and re-verified; model names in constants/config,
   never scattered literals.
8. Best practices + anti-patterns (below) checked before shipping.

## Routing with thresholds (worked shape)

Deterministic first pass beats a classifier call for many pipelines:
escalate to the stronger model when input length ≥ 10,000 chars **or**
item count ≥ 30; otherwise the cheap tier (roughly 3–4× cheaper) handles
it. A `force_model` override short-circuits selection for debugging and
known-hard inputs. Log every routing decision (features, tier chosen,
outcome quality) so thresholds are tuned from data, not vibes. Escalate on
validation failure: cheap-tier output that fails schema/confidence checks
retries once on the next tier — evidence-based escalation, not blanket
top-tier routing.

## Immutable tracking (worked shape)

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class CostRecord:
    model: str; input_tokens: int; output_tokens: int; cost_usd: float

@dataclass(frozen=True, slots=True)
class CostTracker:
    budget_limit: float = 1.00
    records: tuple[CostRecord, ...] = ()
    def add(self, record):  # returns a NEW tracker
        return CostTracker(self.budget_limit, (*self.records, record))
    @property
    def total_cost(self): return sum(r.cost_usd for r in self.records)
    @property
    def over_budget(self): return self.total_cost > self.budget_limit
```

Composition raises a budget-exceeded error carrying total and limit
**before** the call when already over; per-run/per-day/per-user caps
degrade gracefully (route down, queue, refuse clearly).

## Retries and caching specifics

Retryable: connection errors, rate limits, internal server errors — max 3
attempts, sleep `2 ** attempt` (add jitter in production). Never retry
authentication or bad-request errors; they will fail identically and burn
budget. Caching: mark the stable system-prompt block with ephemeral cache
control and put per-request input after it; worthwhile for system prompts
over ~1024 tokens, saving cost and latency. Keep the cached prefix
byte-identical — a timestamp at the top destroys hit rate; verify hit rate
in logs rather than assuming.

## Pricing reference (2026 snapshot — re-verify before use)

| Model | Input $/1M | Output $/1M | Relative |
|---|---|---|---|
| Haiku 3.5 (legacy) | 0.80 | 4.00 | 0.8× |
| Haiku 4.5 | 1.00 | 5.00 | 1× |
| Sonnet 5 | 2.00 | 10.00 | 2× |
| Sonnet 4.6 | 3.00 | 15.00 | 3× |
| Opus 4.8 | 5.00 | 25.00 | 5× |
| Fable 5 / Mythos 5 | 10.00 | 50.00 | 10× |
| Opus 4.0/4.1 (legacy) | 15.00 | 75.00 | 15× |

Worked estimate: 10k calls/day, 2k input + 500 output tokens each on the
1× tier ≈ 10k × (2000×$1 + 500×$5)/1M = $45/day; routing 80% there and
20% to a 2× tier ≈ $54/day vs $90 all-2× — routing quality, measured on a
sample, decides whether that saving is real.

## Anti-patterns / verification

Most-expensive model for everything; retrying all errors; mutable tracking
state (unauditable); hardcoded model names; ignoring caching for repeated
prompts. Verify: budget cap demonstrably triggers in a test; retry policy
distinguishes transient vs permanent via injected errors; cache hit rate
observed; spend attributable by task type and tier; quality per tier
sampled after any threshold/model/prompt change.
