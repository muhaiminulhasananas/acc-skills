---
name: benchmark
description: Measure performance baselines and catch regressions across page experience (Core Web Vitals, page weight), API latency percentiles under load, and build/test feedback times, with before/after comparison against stored baselines. Use when checking page speed, investigating "it feels slow", verifying launch performance targets, or comparing stack alternatives with data.
---

# Benchmark: Baselines, Then Deltas

Performance work without a baseline is opinion. This skill establishes
repeatable measurements, stores them where the team can compare against
them, and turns "did this change make it slower?" into a table instead of
an argument.

## Principles

- **Measure what users feel:** real browser metrics, API latency at
  percentiles (not averages), and developer feedback-loop times.
- **Same conditions every run:** same URLs/endpoints, same data volume,
  same network/CPU throttling, same warm/cold state — or the delta is
  noise wearing a lab coat.
- **Repeat and take medians.** Single runs lie; report median of ≥3 (more
  for noisy environments) and note variance.
- **Store baselines in the repo** (e.g. `.benchmarks/*.json`, git-tracked)
  with date, commit, and conditions, so comparisons survive team memory.

## Mode 1: Page Performance

For each target URL, in a real browser (lab conditions, throttled to a
representative device/network):

| Metric | Target | What it tells you |
|---|---|---|
| LCP (largest contentful paint) | < 2.5s | When main content appears |
| INP (interaction to next paint) | < 200ms | Responsiveness to input |
| CLS (cumulative layout shift) | < 0.1 | Visual stability |
| FCP (first contentful paint) | < 1.8s | First sign of life |
| TTFB (time to first byte) | < 800ms | Server/network responsiveness |

Plus the weight budget: total page weight, JS bundle (gzipped), CSS,
images, third-party scripts, request count, render-blocking resources.
Targets are starting points — set budgets from your audience's devices and
networks, then enforce them. When a metric misses, identify the cause
(largest element for LCP, shifting elements for CLS, long tasks for INP)
rather than reporting the number alone.

## Mode 2: API Performance

For each endpoint that matters:

1. Warm up, then run a fixed request count (e.g. 100+) at realistic
   payloads and auth; record **p50/p95/p99** latency, error rate, and
   response size. Averages hide the tail your users remember.
2. Add concurrency (e.g. 10 parallel) to see behavior under load; watch
   for queueing cliffs, connection-pool exhaustion, and downstream limits.
3. Compare against SLA targets if they exist; if they don't, the baseline
   becomes the target to defend.
4. Use representative data volume — an endpoint fast on 100 rows and slow
   on 1M rows is slow; say which you measured.

Never benchmark against production with load that could harm real users;
use staging with production-like data, or strictly bounded production
probes with approval.

## Mode 3: Build / Feedback-Loop Performance

Developer time is performance too: cold build, incremental build/HMR,
full test suite, typecheck, lint, container build. Measure on a clean
checkout and a warm cache separately. A test suite creeping from 2 to 9
minutes changes how often people run it — that's a quality regression
disguised as a speed one.

## Mode 4: Before/After Comparison

The highest-value mode, around a change:

```
1. baseline   → measure, store with commit + conditions
2. change     → implement
3. compare    → same measurements, delta table, verdict per metric
```

```
| Metric   | Before | After | Delta  | Verdict        |
|----------|--------|-------|--------|----------------|
| LCP      | 1.2s   | 1.4s  | +200ms | regression     |
| Bundle   | 180KB  | 175KB | -5KB   | improvement    |
| p95 API  | 210ms  | 205ms | -5ms   | within noise   |
| Build    | 12s    | 14s   | +2s    | regression     |
```

Define regression thresholds in advance (e.g. >5% or >100ms on key
metrics, beyond run variance) so verdicts aren't negotiated after the
fact. Wire compare into CI for the metrics that matter, with budgets as
failing checks — a benchmark nobody runs is a diary entry.

## Reporting

Every report states: what was measured, conditions (device/network/data/
commit), medians + variance, baseline comparison with verdicts, and the
top identified cause for any regression or missed target. Distinguish
lab results from field data (real-user monitoring) when both exist —
lab catches regressions pre-release; field tells you what users actually
got. Post-deploy, pair with monitoring/canary checks rather than
re-benchmarking by hand.

## Verification Gate

Results are trustworthy when: conditions match the baseline's; medians of
repeated runs are reported with variance; data volume and throttling are
stated; deltas are judged against pre-set thresholds; and baselines are
stored with commit + date. A single run on a developer's fast machine
over office Wi-Fi proves almost nothing — label it as such if that's all
you have.

## Pitfalls

- Averages instead of percentiles; one run instead of medians.
- Benchmarking empty/staging-tiny data and extrapolating to production.
- Comparing runs under different conditions and calling it a regression.
- Optimizing a metric nobody feels while the real bottleneck sits elsewhere.
- Baselines stored only in chat history, lost by next quarter.
- Load-testing production without approval or bounds.
