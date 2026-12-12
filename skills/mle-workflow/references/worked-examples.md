# Worked Examples and Decision Tables (MLE)

Core workflow: `references/core-workflow.md`.

## Decision: build, buy, rules, or nothing?

| Situation | Likely answer |
|---|---|
| Deterministic rule covers 95% with clear audit needs | Rules; model only for the residual, if at all |
| Vendor API meets latency/cost/privacy with evals passing | Buy, behind your own contract + fallback |
| Proprietary data is the advantage; labels exist | Build |
| No labels, no proxy, no feedback loop | Instrument first; modelling now is guessing |
| Baseline already at ceiling set by label noise | Fix labels/UX, not the model |

## Decision: offline metric by problem shape

| Problem | Start with | Watch out |
|---|---|---|
| Imbalanced classification | PR-AUC, recall at fixed precision/FPR | Accuracy lies; threshold is a product choice |
| Ranking/recommendation | NDCG@k, precision@k, coverage/diversity | Position bias in logs; cold-start slice |
| Forecasting | MAE/RMSE vs seasonal-naive, by horizon | Leakage via future aggregates; regime change |
| Probability consumed downstream | Log loss, calibration curve/ECE | Well-ranked but miscalibrated scores break decisions |
| Generation/LLM | Task eval set + rubric/LLM-judge with human audit sample | Judge bias; eval-set contamination; cost per call |
| Anomaly detection | Precision at alert budget, time-to-detect | Labels scarce; alert fatigue is the real metric |

## Worked example: churn classifier that almost leaked

Contract: weekly score drives retention offers; false positives waste offer
budget, false negatives lose subscribers. Data: features as of score date;
first audit finds "days since last support ticket **resolution**" computed
with resolutions after the score date — leakage, removed; a "cancellation
page visit" feature is legitimate (pre-outcome) but dominates; product
decides offers triggered by it are acceptable and names it in the contract.
Split: time-based (train Jan–Jun, validate Jul, test Aug), grouped by
account. Baseline: tenure+plan rules. Model beats baseline PR-AUC beyond
bootstrap CI overall, but the new-plan slice (cold start) is below baseline
— promotion gate blocks; fix is a slice-specific fallback to rules for
accounts <30 days, documented in serving config. Shadow two weeks, canary
10%, delayed labels (60-day churn window) tracked before full rollout;
rollback = previous artifact + rules fallback, rehearsed in staging.

## Worked example: LLM support-triage feature

Contract: suggest category + draft reply; human sends. Evals: 500-case
labelled set (refreshed monthly, contamination-checked), accuracy per
category, draft-edit distance in shadow, refusal/escalation correctness on
sensitive cases, p95 latency, cost per ticket. Routing: small model first,
escalate low-confidence to large model (cost-aware pipeline); prompts and
eval set versioned together; PII redaction before logging; provider outage
falls back to manual queue, never to silent auto-send. Promotion requires
sensitive-category floor, not just aggregate accuracy.

## Worked example: drift incident

Alert: input drift on a key feature + prediction distribution shift, labels
delayed 30 days. Triage order: pipeline bug? (schema change upstream —
check data contract tests and null rates) → population change? (new market
launch) → concept drift? (behaviour changed). Actions differ: fix pipeline
and backfill; extend slices/retrain with new population; relabel/retrain
with fresh outcomes. Interim: tighten fallback (rules/last-good model) for
affected slice, communicate uncertainty to consumers, add the incident to
the regression eval set. Postmortem updates the observation ledger and the
data contract, not just the model.

## Edge cases

- **Feedback loops:** model influences the data it later trains on
  (recommendations, offers, moderation). Log propensities/exposure; hold out
  a random slice where ethical and practical.
- **Delayed labels:** optimising a proxy metric drifts from the real one;
  schedule proxy-vs-real reconciliation.
- **Small data:** simpler models, stronger priors, cross-validation with
  grouping, and honest CIs beat deep nets and false precision.
- **Train/serve skew:** same transform code, contract tests on feature
  distributions, shadow comparison of online vs offline features.
- **Artifact security:** signed/versioned artifacts, no untrusted pickle
  loading, dependency scanning for serving images.
- **Fairness/regulatory slices:** define protected/sensitive slices with
  legal/product input; floors in promotion gates, not post-hoc reports.

## Verification gate

- [ ] Decision + baseline + mistake economics written in the compact.
- [ ] Data/label contract, leakage audit, honest splits, slices defined.
- [ ] Reproducible pipeline; transform parity; artifact lineage.
- [ ] Gates: metric beyond noise, slice floors, latency/cost, calibration.
- [ ] Serving fallback + rehearsed rollback; logging PII-safe.
- [ ] Drift/outcome monitoring owned; retraining trigger defined.
