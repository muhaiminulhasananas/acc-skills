---
name: data-throughput-accelerator
description: Diagnose why a large data movement job (ingestion, backfill, ETL, export, warehouse load, table sync) is slow, benchmark fix variants on a safe sample, and codify the fastest path that still proves row counts and timestamps reconcile. Use when a pipeline or backfill must get faster without losing correctness.
---

# Data Throughput Accelerator

Speed is half the job. The deliverable is a faster path **plus proof** the same data landed: counts, keys, and timestamps reconciled across source, staging, and target.

## Step 1 — Locate the bottleneck first

Time each stage separately; "the pipeline is slow" is not a diagnosis:

- **Extraction** — source scan rate, pagination overhead.
- **Transfer** — achieved bytes/sec vs link capacity.
- **Transform** — CPU parsing, joins, per-row loops.
- **Load** — merge/insert rate, small-file overhead, locking.
- **Freshness illusion** — job is fast but arrivals outpace the catch-up window. Measure arrival vs drain rate; if arrival wins, tuning won't fix it — you need parallelism or smaller increments.

Record a baseline: rows, bytes, wall time, rows/sec per stage.

## Step 2 — Snapshot the state to preserve

Files/partitions discovered vs processed (manifest diff), raw and derived row counts, min/max event timestamps, unprocessed tail and its age, duplicate-key rate. Keep raw, derived, and serving layers separately accountable — speeding the serving table by skipping raw landing is data loss in costume.

## Step 3 — Benchmark variants on a bounded sample

One variable at a time, on a representative slice (one day/partition), never first on the full backfill:

- batch/file size (tiny files and row-by-row inserts are the usual suspects),
- worker/connection count (past saturation you only move the queue; watch downstream limits),
- where compute runs (push joins into the warehouse instead of hauling rows out),
- staging shape (append-only staging + one merge vs direct upserts),
- partition/cluster keys matched to append and read patterns,
- checkpoint granularity so finished units are skipped on rerun.

Record rows/sec **and** reconciliation per variant. Fast and wrong is disqualified, not averaged.

## Step 4 — Make the fast path rerunnable

Idempotent writes (unique keys, replaceable staging, manifest-gated loads); rerunning a finished unit is a no-op. Failures are per-unit and visible — listed, retried, or quarantined, never silently skipped. Report backfill progress and live-tail freshness as two numbers, not one blended percentage.

## Step 5 — Codify, then re-prove

Turn the winner into the scheduled job/CLI/runbook with parameters and the baseline comparison written down. Run once through the codified path and repeat Step 2 accounting.

## Accounting block (required output)

```text
Throughput result
- Baseline: 1.2M rows in 41m (490 rows/s), bottleneck: row-by-row load
- New path: 1.2M rows in 6m10s (3,240 rows/s), batched staging + merge
- Source units discovered / processed / failed: 294 / 294 / 0
- Raw rows added: …   Derived rows added: …
- Target vs source max timestamp: match
- Remaining tail at readback: 24 files, oldest 3m
- Correctness gate: PASS — manifest, counts, timestamps agree
```

## Guardrails

Never delete/truncate raw data to flatter a metric. Never declare completion while manifest and target disagree. For regulated/customer-impacting data keep replay evidence and get approval before changing load semantics (keys, dedupe, late-data handling). Surface cost trade-offs: 6× faster at 20× credits is a decision, not a buried win.

## Pitfalls

Optimising the visible stage instead of the slow one · benchmarking on warm cache · concurrency until the source throttles everyone · forgetting the tail after backfill "finishes".
