---
name: dashboard-builder
description: Build operational monitoring dashboards (Grafana, SigNoz, similar) that answer operator questions — health, bottleneck, change, action — instead of displaying every available metric. Use when turning metrics into a dashboard people run systems from.
---

# Dashboard Builder

A dashboard is an incident tool, not a metrics museum. Every panel must help an operator answer one of four questions fast: **Is it healthy? Where is the bottleneck? What changed? What should I do?** Panels that answer none get cut, however interesting the metric.

## Workflow

### 1. Start from operator questions

Interview the use case before touching the platform: Who watches this — on-call at 3 a.m., or a team in a weekly review? What decisions does it drive? What does "bad" look like, and what action follows? Write the top 3–5 questions down; they become the board's structure.

### 2. Learn the platform and the data

Check what's actually available: metric names, labels/tags, retention, scrape/ingest interval, query language (PromQL, platform SQL, etc.), and the dashboard schema format (Grafana JSON, SigNoz panels) if building as code. Verify key metrics exist and have data before designing around them — a beautiful panel on an unemitted metric is a lie. Note label cardinality traps: grouping by user/request ID will melt the metrics backend.

### 3. Build the minimum useful board

Structure top-to-bottom by urgency:

1. **Health row:** the few golden signals for this system — traffic, errors, latency, saturation (or domain equivalents) — as stat/gauge panels with thresholds colored by SLO, readable from across the room.
2. **Diagnosis row:** breakdowns that localize problems — errors by endpoint/instance, latency percentiles (p50/p95/p99, never averages alone), queue depth, resource saturation.
3. **Context row:** deploys/changes annotations, dependency health, capacity trends.

Conventions that pay off: consistent time ranges and units, thresholds drawn on graphs (not just in heads), panel titles as questions or plain statements ("Error rate by endpoint"), links from panels to logs/traces/runbooks, template variables (environment, service, instance) instead of duplicated boards.

### 4. Cut vanity panels

Remove panels nobody acts on: raw counters without rate context, averages hiding tails, duplicated views of the same signal, metrics included "because they exist". If a panel hasn't driven a decision in a month of incidents/reviews, it's decoration consuming attention.

## Example panel sets

- **API service:** request rate, error rate (5xx %), p95 latency by endpoint, saturation (CPU/memory/connections), top erroring routes, deploy annotations.
- **Kafka:** consumer lag by group/topic (the panel), throughput in/out, under-replicated partitions, broker disk, ISR shrink rate.
- **Elasticsearch:** cluster health status, indexing/search latency, JVM heap and GC, shard count per node, rejected thread-pool tasks.
- **Database:** connections vs. limit, query latency percentiles, replication lag, cache hit ratio, disk headroom trend.

Adapt to the system; the pattern (health → localization → context) is the constant.

## Alerting tie-in

Dashboards show; alerts wake. For each health panel, note whether an alert exists on that signal with a threshold tied to user impact (SLO burn), and link the runbook. A red panel nobody is paged for is a tree falling silently.

## Quality checklist

- [ ] Top row answers "healthy?" in under five seconds.
- [ ] Every panel maps to an operator question; vanity panels cut.
- [ ] Percentiles for latency, rates for counters, thresholds visible.
- [ ] Variables for environment/service; no hard-coded single-instance boards.
- [ ] Annotations for deploys/changes; links to logs, traces, runbooks.
- [ ] Verified against live data — panels render real values, empty states understood.
- [ ] Dashboard defined as code / exported JSON where the platform supports it, so it's reviewable and reproducible.

## Pitfalls

- Starting from layout or from the metric list instead of questions.
- Averages for latency; raw counts without denominators for errors.
- Mixing health, throughput, and resource panels in one undifferentiated grid.
- Thresholds invented without SLOs or historical baselines.
- Building for the demo: looks great with synthetic data, useless during a real incident with partial data and weird labels.
