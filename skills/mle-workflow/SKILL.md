---
name: mle-workflow
description: "Run production machine learning as engineering — prediction and data contracts, leakage control, reproducible training, promotion gates, serving parity, monitoring, and rollback. Use when building, reviewing, or hardening ML systems beyond notebooks: ranking, recommendations, classifiers, forecasting, embeddings, or LLM pipelines."
---

# ML Engineering Workflow

A model is production-ready when its contracts are explicit, its training is reproducible, its promotion is gated by evidence, and its failure is survivable. Scale the machinery to the system: a batch scorer needs a data contract, a baseline, an eval script, and a rollback note — not necessarily a feature store and a GPU fleet. Don't assume labels, online serving, or A/B infrastructure exist; state assumptions where they don't.

## 1. Prediction contract first

Before model code, write the compact another engineer can challenge:

```text
Decision changed by the prediction / decision owner:
Input entity + output schema (incl. confidence, model version):
Serving mode (batch / online / streaming) + latency budget:
Success metric + guardrail metrics:
Mistake budget — unacceptable vs acceptable errors, who bears them:
Fallback when model/features are unavailable:
Human review/override path (if impact warrants):
Privacy, retention, audit requirements:
Baseline to beat / rollback target:
```

"Improve the model" is not a requirement. Tie the work to observable product behaviour and a measurable gate.

## 2. Data contract and leakage control

- Entity grain and key; label definition, label timestamp, and how late labels arrive.
- Feature timestamps, freshness SLA, and point-in-time join rules: a feature is admissible only if it existed at prediction time.
- Split policy that respects time and entity grouping (random splits leak future and same-entity information).
- Schema: required columns, nulls, ranges, categories, units; sensitive fields excluded from training artifacts and logs.
- Dataset snapshot/version ID so any result can be traced to exact data.

Leakage is the highest-value review target: future-derived features, target encoding computed on full data, preprocessing fit before the split, duplicates across train/test.

## 3. Metrics from mistake economics

Choose metrics by failure cost, not habit: precision when false positives dominate cost, recall when misses do, ranking metrics when ordering matters more than a threshold, calibration when the score is consumed as a probability. Always compare against the current production model *and* a simple baseline, report slice metrics for cohorts that matter (geography, device, language, segment), and track latency/cost as first-class metrics. Delayed feedback labels carry bias and lag — analyse before treating them as truth.

## 4. Reproducible training

- Typed config for hyperparameters/paths; pinned dependencies; fixed seeds with nondeterminism documented.
- Record dataset version, code SHA, config hash, metrics, artifact URI per run.
- Preprocessing ships *inside* the artifact; training and serving transforms are shared code or equivalence-tested, never hand-copied.
- Idempotent steps: retries must not corrupt artifacts or double-count metrics.
- Error analysis loop after each run: cluster mistakes (false pos/neg, abstentions, system failures) by slice, separate model error from label ambiguity and data bugs, and turn each cluster into a falsifiable next experiment or a regression test.

## 5. Promotion gates, declared in advance

```python
GATES = {"auc": ("min", 0.82), "calibration_error": ("max", 0.04), "p95_latency_ms": ("max", 80)}

def assert_promotable(metrics: dict[str, float]) -> None:
    missing = [k for k in GATES if k not in metrics]
    if missing:
        raise ValueError(f"missing gate metrics: {missing}")   # fail closed
    bad = {k: metrics[k] for k, (d, t) in GATES.items()
           if (d == "min" and metrics[k] < t) or (d == "max" and metrics[k] > t)}
    if bad:
        raise ValueError(f"promotion gates failed: {bad}")
```

Gates include guardrails and slice minimums, not just the headline metric, plus explicit do-not-ship thresholds. Offline gates are necessary, not sufficient: behaviour-changing models get shadow evaluation, canary, or A/B before full rollout.

## 6. Serving contract

Artifact carries version, training-data reference, config, and preprocessing. Input schema rejects invalid/stale/out-of-range features; output includes model version and confidence where useful. Timeouts, batching, resource limits, and fallback are defined and tested (missing features, bad types, empty batch, dependency down). Prediction logs avoid PII but retain IDs needed to join delayed labels. Load artifacts safely — no untrusted deserialization formats.

## 7. Operate: monitor quality, not just uptime

- System: availability, errors, timeouts, queue depth, p50/p95/p99 latency, cost per prediction.
- Data: feature null/range/categorical drift, freshness.
- Predictions: distribution and confidence drift per model version.
- Outcomes: delayed-label arrival health and realised quality; business KPI guardrails.
- Rollback: named previous artifact + config + traffic-switch mechanism, rehearsed. Rollback means switching to a known-good artifact, never retraining under pressure.

Keep an observation ledger per iteration (change, why, metric/slice movement, errors found, decision, tradeoff, regression added) so model work compounds instead of restarting each quarter.

## Verification gate

- [ ] Prediction + data contracts written; leakage reviewed against prediction-time availability.
- [ ] Training reproducible from code + config + data version + seed.
- [ ] Promotion gates pre-declared, automated, fail-closed, slice-aware.
- [ ] Train/serve transform parity proven by test.
- [ ] Serving validates input, times out, falls back; logs carry model version without PII.
- [ ] Monitoring covers system, data, prediction, and delayed-outcome signals.
- [ ] Rollback artifact and trigger named and drill-tested.

## Pitfalls

- Notebook state required to reproduce the model.
- Threshold tuned repeatedly on the test set until it stops being a test.
- Headline metric up, important slice down, shipped anyway.
- Monitoring uptime while predictions quietly rot.
- Feedback-loop blindness: the model's own outputs becoming its future training labels unexamined.
- Heavyweight platform adopted before a baseline proves value (see `ml-adoption-playbook` for first-model sequencing).

## References
- `references/core-workflow.md` — contracts, pipeline, evaluation, serving, operations, SWE surface, simulations.
- `references/worked-examples.md` — build/buy/metric decisions, leakage and drift examples, gate.
