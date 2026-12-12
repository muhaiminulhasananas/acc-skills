---
name: recsys-pipeline-architect
description: Design recommendation, ranking, and feed systems as a composable six-stage pipeline — source, hydrate, filter, score, select, side effects — for feeds, search reranking, RAG rerankers, notification triage, task prioritization, and ad ranking. Use whenever a system must pick the top K items for a user in a context.
---

# Recommendation Pipeline Architect

## When this fits — and when it does not
Fits: "choose the best K of N for this user/context, repeatedly, with rules." Does not fit: a static sort, a single SQL `ORDER BY` that already satisfies users, or pure retrieval with no ranking decision. Do not build a pipeline to sort ten items.

## The six stages (keep them separate; each is testable alone)
1. **Source** — gather candidates from one or more generators (follow graph, embeddings/ANN, trending, rules, recency). Over-generate: recall here caps everything downstream. Record which source produced each candidate.
2. **Hydrate** — attach the features scoring and filtering need (author, age, embeddings, counts, user state). Batch fetches; a per-candidate query is a latency bug.
3. **Filter** — hard constraints only: blocked/muted, already seen, policy, eligibility, dedupe, freshness floor. If it can be outweighed by a high score, it is not a filter.
4. **Score** — estimate value. Prefer predicting several outcomes (click, dwell, share, hide, report) and combining them with explicit weights over one opaque number; weights are product policy and should be tunable without retraining.
5. **Select** — pick top K with diversity and constraints: cap per author/topic, mix sources, reserve exploration slots, apply position-aware rules.
6. **Side effects** — log impressions with full context (candidate set, scores, weights, model version), mark seen, update counters. Logging is a stage, not an afterthought: no logs, no offline evaluation, no debugging.

Order matters: filtering before scoring saves compute and prevents ineligible items winning; selection after scoring is where diversity lives — do not bake diversity into the score.

## Design workflow
1. Define the objective in user terms and the guardrail metrics that must not regress (hide rate, reports, latency p95, cost per request).
2. Inventory candidate sources and their recall/latency; set a candidate budget per source.
3. List features, their freshness, and where they are computed (online vs precomputed). Check for leakage: a feature must exist at serving time exactly as in training.
4. Decide scoring: heuristic, learned model, or hybrid; single vs multi-action; whether candidates are scored independently (parallelizable, cacheable) or with cross-candidate context (better diversity, harder to scale).
5. Specify selection constraints and exploration policy (epsilon, bandit, or fixed slots) with a kill switch.
6. Define logging schema and offline evaluation (replay, interleaving, or holdout) before launch; plan the online A/B with guardrails and a rollback trigger.

## Trade-offs to surface explicitly
- Freshness vs latency vs cost: real-time features and large candidate pools are expensive.
- Exploitation vs exploration: never exploring freezes the system around early winners.
- Personalization vs privacy: which signals are used, retained, and explainable to the user.
- Engagement vs satisfaction: optimizing clicks alone reliably degrades trust; include negative signals.

## Pitfalls
- Training-serving skew from features computed differently offline and online.
- Feedback loops: the system only learns about what it already shows; log propensities and keep exploration.
- Scoring before filtering, then "fixing" ineligible winners downstream.
- No candidate-source attribution, so recall problems are invisible.

## Verification gate
- Each stage has unit tests and its own metrics (source recall, filter drop reasons, score distribution, selection diversity).
- Offline replay on logged data reproduces serving decisions for a sampled request.
- Shadow or canary run shows latency/cost within budget and guardrails flat before full rollout.

## Deep-dive reference

See [`references/stage-cookbook-and-tradeoffs.md`](references/stage-cookbook-and-tradeoffs.md) for six-stage rationale, eight-step workflow, filter/scorer cookbooks, three trade-offs, hard rules, worked example.
