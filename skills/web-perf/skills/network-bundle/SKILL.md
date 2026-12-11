---
name: network-bundle
description: "Use after diagnosis in a web-perf audit: inventory the page's network requests, find render-blocking chains and missing preloads, and analyse bundle size, dead code, images, fonts and caching. Returns the request and bundle evidence the fix phase ranks from."
---

# Network & Bundle (Web Perf, Phase 3)

Your job: map what the page actually downloads and ships — requests, chains, bundles, images, fonts, caching. You recommend nothing; you produce the inventory the fix phase ranks.

## What you receive

The target URL, `measure.md` / `lighthouse.json`, `diagnose.md`, and whether the user owns the codebase (and its path, if so). Skip the codebase half entirely for a third-party site.

## Steps

### 1. Request inventory (from the waterfall, or the Lighthouse run)

- **Primary source in this VM: `waterfall.json`** from the measure phase (the Lighthouse run fails here). Extract every request: URL, resource type, transfer size, and whether it blocks rendering (the script flags head scripts without `async`/`defer` and head stylesheets). Group by type (Script, Stylesheet, Font, Image, Document, Other) with totals.
- If a Lighthouse run exists (live-browser pass returned one), use `lighthouse.json` instead — it adds true render-blocking times and the trace — and note the source.
- If neither exists, use `curl` on the HTML plus the page's visible asset list from a `browser.open` read, and label the inventory "partial — no lab run, no waterfall".

### 2. Chains, blocking, and preloads

- **Render-blocking:** list JS/CSS in `<head>` without `async` / `defer` / `media`, with each item's blocking time.
- **Chains:** note resources discovered late because they depend on another resource (CSS `@import`, JS-loaded fonts, chained scripts). Name the chain.
- **Missing preloads:** critical resources (hero image, key font, main script) not preloaded — verify by checking they actually load late in the trace, not by guessing.
- **Unused preconnects:** a preconnect is only unused if zero requests went to that origin — check the inventory before flagging it.
- **Caching:** for the main document and the largest assets, record `cache-control` / `etag` / `last-modified` from the `curl -I` output. Flag missing or weak caching with the header value, not a guess.

### 3. Bundle analysis (own codebase only)

- Detect framework and bundler from config files: `next.config.*`, `vite.config.*`, `webpack.config.*`, `package.json` (framework deps, build scripts).
- Measure the shipped JS: total bundle size from the request inventory, largest chunks, and any library imported wholesale (lodash, moment, a full icon set) — verify from the bundle or `package.json`, never assume.
- **Tree-shaking / dead code:** check production mode, `sideEffects`, barrel files (`index.js` re-exports), dynamic vs eager imports.
- **Unused JS/CSS:** use the Lighthouse `unused-javascript` / `unused-css-rules` audits with their byte savings; confirm a file is unused before flagging it.
- **Polyfills / minification:** check `browserslist` targets, `core-js` imports, and whether minification + gzip/brotli is active (from headers and build config).

### 4. Images and fonts

- List the largest images with format, dimensions served vs displayed, and size in KB. Flag uncompressed, oversized, or non-modern-format (PNG/JPEG where WebP/AVIF would do) images with the numbers.
- List web fonts: number of families/weights, format (woff2 or older), whether `font-display: swap` is set, and whether the font blocks first paint.

### 5. Persist

Write `~/workspace/web-perf/<slug>/network-bundle.md`: request totals by type, blocking list, chains, preload gaps, caching table, bundle findings (or "no codebase access — skipped"), image table, font table.

## Return contract

Return exactly this, nothing else:

- **requests:** totals by type (count + KB) and the 5 largest requests (URL, type, KB).
- **render_blocking:** list with blocking time per item, or "none found".
- **chains:** late-discovered chains found, or "none found".
- **caching:** assets with missing/weak caching, with header evidence.
- **bundle:** framework/bundler detected + largest chunks + dead-code findings, or "no codebase access — skipped".
- **images:** 5 largest images with format/size/oversized flag.
- **fonts:** families/weights, format, `font-display` status.
- **evidence:** path of `network-bundle.md`.

## Rules

- Verify before flagging: confirm a preconnect is unused (zero requests), a file is unused (audit + byte saving), a resource blocks rendering (measured blocking time).
- Sizes come from the transfer data, never from a guess about the file.
- Skip the codebase half for third-party sites — say so in one line and move on.
