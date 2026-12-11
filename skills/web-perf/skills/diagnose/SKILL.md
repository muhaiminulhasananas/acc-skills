---
name: diagnose
description: "Use after measuring in a web-perf audit: break LCP, INP and CLS down into named culprits, rate each metric against current verified thresholds, and kill non-issues with 0ms impact. Returns a rated diagnosis, not fixes."
---

# Diagnose (Web Perf, Phase 2)

Your job: turn the measured numbers into a diagnosis — which metric is bad, what causes it, and what is not actually a problem. You fix nothing.

## What you receive

`~/workspace/web-perf/<slug>/measure.md` (and `lighthouse.json` when present), the effort tier, and the target URL.

## Steps

### 1. Verify the thresholds before judging anything

- Fetch the current Core Web Vitals thresholds from `https://web.dev/articles/vitals` and the Lighthouse scoring page `https://developer.chrome.com/docs/lighthouse/performance/performance-scoring` with `browser.open`. Retrieval beats pre-training — if the fetch fails, use the thresholds in the main skill file and flag them as "unverified this run".
- Record the thresholds actually used, with the source URL and date, in `diagnose.md`.

### 2. Rate every metric

- Build the table: metric | lab value | field value | rating (good / needs-improvement / poor). Judge Core Web Vitals pass/fail on the **field** 75th percentile; lab values are supporting evidence only.
- If field data is missing, rate on lab data and label the rating "lab-only, provisional".
- **If there is no lab run either (the normal VM outcome — Lighthouse fails here, see the measure phase):** rate only what the waterfall + curl evidence supports — TTFB (good / needs-improvement / poor), total payload, request count, render-blocking asset count, caching. Label the whole rating "waterfall-only, provisional". LCP / INP / CLS / Speed Index are "not measured", never estimated from payload size. List explicitly what cannot be judged without a rendering browser: LCP element and its breakdown, INP long tasks, CLS shifting elements, render-blocking times.

### 3. Break down the bad metrics into culprits

- **LCP:** split into TTFB + resource-load delay + render delay (Lighthouse `lcp` audit / `LCPBreakdown`). Name the LCP element (image, text block, hero) and the phase that dominates. **Without a lab run:** use the waterfall as a proxy — the largest above-the-fold image or font in the inventory is the *suspected* LCP element, labelled "suspected, unconfirmed without a lab run", and the TTFB share of the document time is the only measured split.
- **INP:** find the worst interaction and the long task behind it (Lighthouse `long-tasks` / `mainthread-work-breakdown`). Name the script or handler.
- **CLS:** list the shifting elements and what caused each shift (image without dimensions, web-font swap, injected content, late ad/embed). Name the element and its shift score.
- **TTFB:** if TTFB is poor, note whether it is server, region, or uncached dynamic rendering — do not guess which; say what evidence would settle it (e.g. `x-vercel-cache: MISS`, function logs).

### 4. Kill the non-issues

- For every Lighthouse opportunity or flagged item with 0 ms / 0 KB estimated impact, list it under "not an issue" with its impact value — never carry it into the fix list.
- If a metric is already good (e.g. 200 ms LCP, 0 CLS), say so plainly and stop analysing it.

### 5. Persist

Write `~/workspace/web-perf/<slug>/diagnose.md`: thresholds used + source, the rated table, one culprit section per bad metric, the killed non-issues list.

## Return contract

Return exactly this, nothing else:

- **ratings:** the metric table (metric, lab, field, rating).
- **culprits:** one entry per bad metric — metric, culprit element/file, dominating phase, evidence (audit name or measured value).
- **not_issues:** items killed, each with its 0-impact evidence.
- **thresholds_source:** URL + date, or "unverified this run".
- **evidence:** path of `diagnose.md`.

## Rules

- Never recommend a fix — that is the next phase's job.
- Never claim a culprit you cannot tie to a measured value or a Lighthouse audit.
- Field beats lab when they disagree — say so and give both numbers.
- A metric with no data is "not measured", never "good".
