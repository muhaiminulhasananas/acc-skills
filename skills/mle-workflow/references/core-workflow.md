# Core MLE Workflow in Detail

## Scope calibration

Use only the lanes that fit: ranking, search, recommendations, classifiers,
forecasting, embeddings, LLM workflows, anomaly detection, batch analytics.
Do not assume supervised labels, online serving, a feature store, PyTorch,
GPUs, human review, A/B tests, or real-time feedback. Do not add heavyweight
MLOps machinery when a data contract, baseline, eval script, and rollback
note make the change reviewable. Make assumptions explicit when labels,
delayed outcomes, slice definitions, production traffic, or monitoring
ownership are missing. Examples are interchangeable scaffolds — replace
metrics, serving mode, stores, and rollout mechanics with project-native
equivalents.

## 1. Define the prediction contract

Who/what action changes because of this output; input schema and freshness;
output semantics (score? probability? ranking? generated text?) and its
consumer; latency/throughput/cost budget; fallback when the model is down,
slow, or unsure; the simple baseline (rules, popularity, last value, current
production model) the new work must beat. A model without a decision it
improves is a science project.

## 2. Lock the data contract

Sources, owners, schemas, label definition and label delay, join keys and
point-in-time correctness (features as of prediction time, never future
data), leakage audit (target-derived fields, post-outcome events, ID
memorisation), split strategy matching deployment (time-based for temporal
problems, grouped for repeated entities, stratified only when i.i.d. is
honest), slice definitions that matter (segment, geography, device, cold
start), data-quality checks (nulls, ranges, duplicates, schema drift) that
fail the pipeline loudly. Version datasets/snapshots; a metric without a
data version is not reproducible.

## 3. Build a reproducible pipeline

Training as code, not notebook state: pinned dependencies, seeds, config in
version control, feature transforms shared between training and serving
(one implementation, imported twice — never re-implemented), experiment
tracking (params, data version, code revision, metrics, artifacts),
artifact registry with lineage. Test transforms, split logic, metric
calculations, artifact loading, and inference schemas with ordinary unit
tests before modelling cleverness.

## 4. Evaluate before promotion

Offline metrics chosen by mistake economics (below), reported overall **and**
per slice, against the baseline, with uncertainty (bootstrap CIs or repeated
splits) — a 0.2% gain inside noise is not a gain. Error analysis on real
failures before more features. Promotion gates automated: metric thresholds,
slice floors, latency/memory budgets, calibration where probabilities are
consumed, regression suite of every past production bug (missing feature,
stale label, bad artifact, schema drift, serving mismatch). Shadow/canary
before full traffic when online; delayed-label plan when outcomes arrive
late — never declare victory on proxy metrics alone without naming the gap.

## 5. Package for serving

Artifact + preprocessing + config versioned together; health/readiness
checks; resource limits; request/response schema validation; timeouts and
fallbacks; idempotent batch/retraining endpoints; prediction logging
(inputs hash/features, model version, output, latency) sufficient to debug
and to build future training data — with PII/secrets excluded. Containerise
reproducibly; unsafe deserialisation of artifacts is a supply-chain hole,
treat model files as code.

## 6. Operate the model

Dashboards: model version mix, traffic, latency p95, cost per prediction,
input drift, prediction drift, slice performance, delayed-label outcomes.
Alerts on drift and error budget, with an owner and a runbook. Rollback is
a rehearsed one-step action (previous artifact still deployable), not a
hope. Retraining cadence/trigger defined (schedule, drift threshold, data
volume) with the same promotion gates as first launch. Incident reviews add
regression tests/evals.

## Metric and mistake economics

Start from who pays for false positives vs false negatives, latency, compute,
opacity, and missed opportunities; derive the metric (precision@k, recall at
fixed FPR, NDCG, calibration error, cost-weighted loss) instead of defaulting
to accuracy/AUC. State the operating threshold and who chose it. Convert
ambiguity into hypotheses: what signal separates outcomes, what evidence
would disprove it, what baseline must be hard to beat. Score options by
(probability, confidence) × (cost, severity, importance, immediacy) when
prioritising. Research prior art/nearby known problems before bespoke
systems.

## Data and feature hypotheses; error analysis loop

Each feature states its hypothesis ("recency of X predicts Y because…") and
its leakage risk. Error loop: sample failures → cluster by mode → quantify
each mode's share of total error → fix the largest mode (data, feature,
label, model, threshold, UX) → re-evaluate slices → repeat. Keep an
observation ledger: dated entries of what was tried, measured, and learned,
so dead ends aren't retried quarterly.

## Iteration compact (one reviewable artifact)

Before touching model code, compress into a PR-description-sized note:
decision changed; baseline; data/label contract; metric + slices + gates;
serving/rollback shape; risks and unknowns; cost/latency budget. If another
engineer cannot challenge the trade-offs from this note, it isn't ready.

## Reuse the SWE surface

MLE is software engineering with stricter failure modes: product-capability/
ADR discipline for contracts and irreversible choices; repo-scan/onboarding
before building a parallel ML stack; plan/feature-dev phasing (data, eval,
serving, rollback); TDD/python-testing for transforms and metrics; code +
MLE-specific review (leakage, reproducibility, promotion, monitoring);
build-fix for CI/eval flakes; quality gates and coverage for contracts;
eval-harness/verification-loop for repeatable gates; ai-regression-testing
for preserved production bugs; api-design for prediction APIs;
database-migrations/postgres/clickhouse for labels, snapshots, prediction
logs, drift analytics; deployment/docker patterns for images; canary-watch/
dashboards for rollout health; security review for artifacts, notebooks,
prompts, datasets, logs (secrets, PII, unsafe deserialisation, supply
chain); e2e/browser/accessibility for consuming flows and fallback UI;
benchmark/performance work for throughput, p95, memory, GPU use, cost;
cost-aware LLM routing instead of defaulting to the largest model;
documentation-lookup/search-first before coding against changing libraries;
git/GitHub hygiene (generated artifacts excluded, reproducible evidence);
strategic-compact/dmux to split data/eval/serving/monitoring/docs tracks.
Install shape where applicable: minimal core plus machine-learning
capability, pairing this skill with an MLE reviewer agent in limited
harnesses. Neighbours: python-patterns/testing, pytorch-patterns,
eval-harness, ai-regression-testing, database-migrations, postgres-patterns,
clickhouse-io, deployment/docker patterns, security-review.

## Ten task simulations (coverage checks)

A strong workflow reduces each to contracts + reusable SWE surface +
automated evidence + reviewable artifact: (1) new classifier launch;
(2) ranking tweak; (3) recommender cold start; (4) forecasting refresh;
(5) embedding/search upgrade; (6) LLM feature with evals and cost routing;
(7) notebook-to-pipeline conversion; (8) drift incident response;
(9) label-definition change; (10) model rollback under deadline. If a plan
can't state its baseline, gates, and rollback for the relevant simulation,
it is not ready.

## Review checklist and anti-patterns

Checklist: contract explicit · leakage audited · splits honest · baseline
beaten beyond noise · slices pass floors · train/serve transform parity ·
artifact lineage · promotion gates automated · logging debuggable and
PII-safe · drift/latency/cost monitored with owner · rollback rehearsed ·
regressions preserved. Anti-patterns: accuracy on imbalanced data; random
split on temporal data; feature computed differently offline/online;
notebook-only training; metric without data version; promoting on aggregate
while a key slice collapses; silent fallback to stale predictions;
retraining without gates; dashboards nobody owns.

## Output expectations

Plans/reviews state: decision, baseline, contracts, metric/gates, serving
and rollback shape, monitoring owner, top risks, and the evidence that will
exist when done. Numbers carry versions (data, code, artifact) or are
labelled estimates.
