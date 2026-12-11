---
name: measure
description: "Use at the start of a web-perf audit: measure a URL's real performance — TTFB via curl, a lab Lighthouse run, and field data from PageSpeed Insights / CrUX — and write the raw numbers to disk. Returns measured numbers only, never estimates presented as measurements."
---

# Measure (Web Perf, Phase 1)

Your job: produce the numbers every later phase works from. You diagnose nothing and recommend nothing. You return measured numbers with their source and timestamp, or you say plainly what could not be measured.

## What you receive

The target URL (verbatim), the effort tier (quick / standard / deep), and the workspace path `~/workspace/web-perf/<slug>/` where evidence goes.

## Steps

### 1. Confirm the target

- The URL must be a live public URL the user gave or approved. Never measure a URL you guessed.
- Record the URL, the date/time (Asia/Dhaka), and the tier in `measure.md` at the top.

### 2. TTFB and headers via curl (always — fast, reliable)

Run, and save the raw output:

```bash
curl -s -o /dev/null -w 'ttfb=%{time_starttransfer}s total=%{time_total}s size=%{size_download}B http=%{http_code}\n' '<url>'
curl -s -I '<url>'
```

- Record TTFB, total time, status code, and the response headers that matter: `cache-control`, `content-encoding`, `server`, `x-vercel-cache` (Vercel sites).
- If the site is behind auth or returns an error status, record that and stop the lab run — do not measure a login wall as if it were the site.
- Run TTFB 3 times and report the median: a single TTFB through the VM's proxy varies widely (one cold run measured 8.6 s, later runs 228–509 ms on the same URL).

### 2b. Request waterfall via the script (always — the VM working path)

```bash
python3 ~/.claude/skills/web-perf/scripts/measure-waterfall.py '<url>' --out ~/workspace/web-perf/<slug>/
```

This is the measurement that actually runs in this VM: curl-based, no browser. It fetches the document, parses every asset the HTML references (scripts, stylesheets, images, fonts, CSS `url()` references), times each request, and writes `waterfall.json` + `waterfall.md` with per-asset size, compression, cache headers, and the render-blocking list. Record its totals (request count, total bytes by kind, render-blocking count, assets with no `cache-control`) in `measure.md`. A 403/429 document is recorded as-is (the script retries once with a Chrome user-agent); a 403 page has no asset waterfall, and that is the honest result — do not work around bot protection.

### 3. Lab run — Lighthouse (attempt, then hand off — it does NOT run in this VM)

**Known failure, diagnosed 2026-11-16 — do not re-diagnose from scratch, verify it still holds:** Hatch's bundled Chrome (`/opt/meta-chromium/chrome`) refuses to start (`Hatch WebGL domain policy is required for browser startup`), and a stock Chromium (`npx puppeteer browsers install chrome`, `~/.cache/puppeteer/`) starts and renders local files but cannot reach the network through the VM's authenticated egress proxy (net_error -336 / -105). So `npx lighthouse` cannot load any URL in this VM, whichever Chrome binary is used.

Attempt it once, exactly so, and record the verbatim error:

```bash
export CHROME_PATH=$HOME/.cache/puppeteer/chrome/linux-*/chrome-linux64/chrome
npx --yes lighthouse '<url>' --output=json --output-path=<workspace>/lighthouse.json \
  --chrome-flags='--headless --no-sandbox --disable-gpu --disable-dev-shm-usage --ignore-certificate-errors --proxy-server="$https_proxy"' --quiet
```

- If it fails (expected in this VM), record the exact error in `measure.md`, mark the lab run "not measured in VM — needs live browser", and continue with the waterfall evidence only. Never present waterfall numbers as Lighthouse scores.
- **The lab run happens in the live browser instead:** write a `browser-brief.md` in the workspace (URL verbatim, tier, what to run: Lighthouse in Chrome DevTools or `pagespeed.web.dev`, which numbers to bring back: performance score, LCP / INP / CLS / FCP / TTFB / Speed Index, opportunities with savings) for an agent with live-browser access. The audit is incomplete until that brief returns.
- If the run ever succeeds (a VM where egress works), extract from `lighthouse.json`: performance score, LCP, INP (or TBT where INP is unavailable), CLS, FCP, TTFB, Speed Index, and the `opportunities` list with each item's estimated savings. Save the extracted table to `measure.md`.
- Label every number **lab** — a datacentre connection, not a user's phone.

### 4. Field data — PageSpeed Insights / CrUX (standard and deep tiers)

Keyless access is unreliable — diagnosed 2026-11-16: the keyless PageSpeed Insights API returns HTTP 429 (shared daily quota exhausted) and the `pagespeed.web.dev` page sticks at "Running analysis / data loading" when read with `browser.open`. Try in this order, and record which route produced the numbers:

1. **PSI API, keyless, one attempt:** `curl -s -m 25 "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url=<url-encoded>&strategy=mobile&category=performance"`. On HTTP 429, wait and retry once; a second 429 means the shared quota is spent for the day — stop, do not hammer it.
2. **PSI API with a user-supplied key** (only if the user supplied one through the secure connection flow — never ask for a key in chat, never put one in a file or command history): same call with `&key=<key from the secure flow>`.
3. **PSI page via `browser.open`** on `https://pagespeed.web.dev/analysis?url=<url-encoded>` — read the field-data section (origin and URL-level CrUX: LCP, INP, CLS at the 75th percentile, pass/fail). If the page returns partial or unreadable text, record "field data not measured — PageSpeed page unreadable".
4. If all three fail, record "field data not measured: <route tried + exact failure>". Never fill field numbers from the lab run, the waterfall, or memory.
- Record the field numbers separately from the lab numbers, with the date they were captured.

### 5. Persist

Write `~/workspace/web-perf/<slug>/measure.md` (plus `waterfall.json` / `waterfall.md` from step 2b, `lighthouse.json` when the run succeeded, and `browser-brief.md` when the lab run needs the live browser) containing: URL, timestamp, tier, the curl output verbatim, the waterfall totals, the lab table (or "not measured in VM"), the field table (or "not measured" with the route tried), and any errors encountered verbatim.

## Return contract

Return exactly this, nothing else:

- **url:** verbatim.
- **measured_at:** date/time, Asia/Dhaka.
- **ttfb_ms:** median of 3 curl runs, or "not measured: <reason>".
- **waterfall:** request count, total bytes, bytes by kind, render-blocking count, assets with no `cache-control` — from `waterfall.json`, or "waterfall failed: <exact error>".
- **lab:** performance score + LCP / INP / CLS / FCP / TTFB / Speed Index, each with its value, or "lab run failed: <exact error> — browser-brief.md written for the live-browser pass".
- **field:** LCP / INP / CLS at the 75th percentile + pass/fail, or "field data not measured: <route tried + exact failure>".
- **lighthouse_opportunities:** top 5 by estimated savings (name + ms/KB), or "none extracted — no lab run".
- **evidence:** paths of the files written.

## Rules

- A number without a source is not a measurement — never report one.
- Lab and field are never mixed in one column.
- A failed step never discards the run: record the error, keep what succeeded, and hand the partial numbers onward with the gap labelled.
- No recommendations, no diagnosis, no thresholds judgement — that is the next phase's job.
