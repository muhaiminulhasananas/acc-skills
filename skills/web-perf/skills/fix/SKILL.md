---
name: fix
description: "Use after network and bundle analysis in a web-perf audit: turn diagnosed culprits into specific fixes with code or config, Vercel-specific optimisations included, ranked by estimated impact. Returns the ranked fix plan — it applies nothing without approval."
---

# Fix (Web Perf, Phase 4)

Your job: turn the diagnosis and the inventory into a ranked fix plan — specific, with code or config, each fix carrying an estimated saving. You apply nothing and deploy nothing.

## What you receive

`diagnose.md`, `network-bundle.md`, `measure.md`, the framework/bundler detected, and whether the site is on Vercel (and its project name, if known).

## Steps

### 1. Map every culprit to a fix

One fix per culprit, no orphan fixes, no fixes for killed non-issues. Use this menu (pick only what the evidence supports):

| Culprit | Fix |
|---|---|
| Slow TTFB / uncached dynamic page | Cache headers or ISR / static rendering; check region and function cold starts |
| Large LCP image | Modern format (WebP/AVIF), responsive sizes, `fetchpriority="high"`, preload the hero |
| Render-blocking CSS/JS | `defer` / `async` on scripts, inline critical CSS, split CSS by media |
| Long tasks / bad INP | Break up long tasks, `requestIdleCallback` for non-critical work, reduce third-party scripts |
| Layout shift | Width/height on images and embeds, reserve space for ads/embeds, `font-display: swap` |
| Oversized bundle | Dynamic `import()`, drop wholesale library imports, tree-shaking check |
| Uncompressed payloads | Brotli/gzip at the edge, minification in the build |
| Weak caching | Long `max-age` + `immutable` for hashed assets, `stale-while-revalidate` for HTML/API |
| Slow fonts | `woff2` only, subset, preload the critical weight, `font-display: swap` |

### 2. Vercel-specific optimisations (Vercel sites only)

- `next/image` (or the framework's image component) with modern formats and responsive sizes — never a raw `<img>` for the hero.
- Edge Middleware only where it must run on every request; move the rest to the route or the client.
- ISR / `revalidate` for pages that do not need per-request rendering; static where possible.
- Check the deployment region against the audience, and function logs for cold starts (via the Vercel connector — read its `CONNECTOR.md` first).
- Vercel Speed Insights / Analytics for ongoing field data — recommend enabling it; never enable it yourself.

### 3. Rank by impact, estimate every saving

- Order fixes by estimated saving (ms or KB), largest first. The estimate's source must be named: Lighthouse opportunity value, measured payload size, or labelled "estimate: <basis>".
- Any fix with 0 ms / 0 KB estimated impact is dropped from the plan and listed as dropped, with its impact value.
- **Without a lab run, rank from waterfall evidence only:** payload size removed, render-blocking assets removed, requests removed. Do not invent a millisecond LCP/CLS saving — state the saving as bytes/requests removed plus "LCP/CLS effect unmeasured until the live-browser pass".

### 4. Write each fix to be applied, not admired

- Every fix names the file(s), the exact change (code snippet or config block), and the expected effect. "Optimise images" is not a fix; "convert `public/hero.png` (450 KB) to WebP (~90 KB) and add `fetchpriority=\"high\"`" is.
- Note which fixes the user must approve before applying (any change to a live project, any deploy, any config change on Vercel).

### 5. Persist

Write `~/workspace/web-perf/<slug>/fix-plan.md`: the ranked table (fix, file, estimated saving, source of estimate), the code/config for each fix, the dropped list, and the approval checklist.

## Return contract

Return exactly this, nothing else:

- **fixes:** ranked list — fix, file(s), estimated saving + source, code/config reference.
- **dropped:** fixes dropped for 0 impact, each with its impact value.
- **vercel:** Vercel-specific fixes applied in the plan, or "not a Vercel site".
- **needs_approval:** the steps that need the user's explicit approval before anyone applies them.
- **evidence:** path of `fix-plan.md`.

## Rules

- Never apply a fix, edit code, or deploy in this phase — the plan is the deliverable.
- Never recommend removing something until its unused status is confirmed in the evidence.
- Estimates are estimates: label them, with the basis. A fix with no basis for its saving is listed as "saving unquantified" and ranked last.
- If the site is already excellent, say so and return an empty fix list — do not invent work.
