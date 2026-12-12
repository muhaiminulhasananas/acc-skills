---
name: ml-adoption-playbook
description: Add a first machine-learning capability to a non-ML codebase — problem framing, heuristic baseline, data contract, decoupled inference with fallback and feature flag, reproducible baseline model, and handoff to production ML operations. Use when a team asks to "add ML/AI" for recommendations, classification, forecasting, or ranking where none exists yet.
---

# ML Adoption Playbook

The first model in a codebase is an architecture decision disguised as an algorithm choice. This playbook sequences it so the team learns whether ML helps before paying for ML infrastructure.

## Phase 1 — Frame the problem, challenge the premise

- **Heuristic first:** could rules, regex, sorting, or a lookup solve 80% of this? If yes, ship that and instrument it — it becomes the baseline any model must beat, and often it is simply the answer.
- **Decision and metric:** what action changes based on the prediction, and which business metric proves improvement (conversion, time saved, error rate)? "Add recommendations" is not a metric.
- **Mistake budget:** what does a wrong prediction cost, who sees it, and what should the system do when unsure — abstain, fall back, or ask a human?

Do not proceed to architecture until these have answers the requester agrees with.

## Phase 2 — Data readiness

- **Audit sources:** where training data lives, how labels are generated, how much history exists, and whether the label means what you think (clicks ≠ satisfaction).
- **Data contract:** required features, types, allowed missing values, freshness. Decide missing-feature behaviour now (impute, default, abstain), not in production.
- **Leakage check:** every feature must be available at prediction time. Split train/test by time for anything temporal; random splits on time-ordered data flatter the model and lie to you.
- **Rights and sensitivity:** confirm the data may be used for training; keep personal/sensitive fields out unless essential and approved.

Deliverable: a written data contract the user approves before model code.

## Phase 3 — Decouple before you train

- Put inference behind a narrow interface (service class or API endpoint) so the model can change without touching business logic.
- **Fallback is mandatory:** timeout, error, or low confidence → the Phase 1 heuristic. The product must never depend on the model being up.
- **Feature flag** the ML path for gradual rollout and instant rollback.
- Log inputs, prediction, model version, and eventual outcome from day one — this log is your future training data and your debugging evidence. Exclude sensitive fields from logs.

Write this interface *before* the training loop; it defines what the model must produce.

## Phase 4 — Baseline model, reproducibly

- Start with the simplest model that could work (logistic regression, gradient-boosted trees, a small embedding lookup) — complexity must be earned by error analysis, not assumed.
- Fixed seeds, pinned dependencies, scripted training that another engineer can rerun to the same artifact. Document input/output shapes explicitly.
- Evaluation script comparing model vs. heuristic baseline on a held-out, time-respecting split, with slice breakdowns for important cohorts. No evaluation, no integration.
- Tests for data transforms and the inference schema (missing fields, wrong types, empty input).

## Phase 5 — Roll out and hand off

- Shadow mode first (predict, log, don't act), compare against the heuristic on live traffic; then flag-gated rollout watching the Phase 1 metric and guardrails (latency, error rate, fallback rate).
- Add the evaluation step to CI so future changes can't silently degrade the model.
- Hand off to production ML operations (experiment tracking, model registry, drift monitoring, retraining criteria) once the baseline proves value — that is the `mle-workflow` territory, not this playbook's.

## Worked example

"Add ML product recommendations." Phase 1: heuristic = bestsellers in the viewed category; metric = click-through to product page; mistake cost low, fallback trivial. Phase 2: 8 months of order history, labels = purchases, features available at view time only (no "eventually bought" leakage). Phase 3: `recommend(product_id) -> list` interface behind a flag, heuristic fallback, prediction logging. Phase 4: item co-occurrence baseline beats bestsellers by 12% CTR offline on a time split. Phase 5: shadow a week, roll to 10%, watch CTR and latency.

## Verification gate

- [ ] Heuristic baseline exists and the model is measured against it.
- [ ] Metric, mistake budget, and fallback behaviour agreed in writing.
- [ ] Data contract approved; leakage and split policy checked.
- [ ] Inference decoupled, flagged, with working non-ML fallback.
- [ ] Training reproducible from script + seed + data snapshot.
- [ ] Prediction/outcome logging live before rollout.

## Pitfalls

- Buying MLOps platform before proving a model beats a heuristic.
- Training on data that won't exist at prediction time (leakage) — the classic first-model failure.
- Coupling model code into request handlers with no timeout or fallback.
- Optimising offline accuracy while the business metric doesn't move.
- No logging, so the second model has no better data than the first.
