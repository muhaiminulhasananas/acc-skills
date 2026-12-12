---
name: nextjs-turbopack
description: Work with Next.js 16+ and Turbopack — default dev bundler, file-system caching, slow startup/HMR diagnosis, when webpack fallback is justified, production-build differences, bundle analysis, and the middleware.ts to proxy.ts rename. Use when developing or debugging a Next.js 16+ app, chasing slow dev reloads, or reviewing proxy/middleware naming.
---

# Next.js 16+ with Turbopack: what changed, what to check

From Next.js 16, `next dev` runs on Turbopack — an incremental Rust bundler —
unless you opt out. Most "Turbopack problems" reported in the wild are really
version confusion: flags, file conventions, and build behavior differ between
releases, so the first step in any diagnosis is pinning down the exact Next.js
version in `package.json` and reading that version's docs, not the latest
blog post.

## The mental model

- **Dev is incremental.** Turbopack compiles routes on demand and caches work
  on disk (under `.next`), so cold starts and restarts are far cheaper than
  webpack's, and HMR updates only what changed. Deleting `.next` on every
  start throws away the main benefit.
- **Dev ≠ production.** What `next build` uses depends on the release; do not
  assume dev bundler behavior (or dev performance) predicts the production
  build, and do not debug a production bundle problem only in dev mode.
- **Webpack is a fallback, not a preference.** Dropping back (flag name varies
  by version — `--webpack` in current releases) is justified by a reproduced
  Turbopack bug or a webpack-only plugin you genuinely need in dev. Record
  why, so the fallback does not become permanent folklore.

## Diagnosing slow dev

Work in this order; each step is cheap and rules out a class of cause:

1. Confirm Turbopack is actually running (startup banner / version), and that
   no script or config silently forces webpack.
2. Check the cache survives restarts: if CI scripts, Docker layers, or a
   `predev` hook wipe `.next`, fix that before tuning anything else.
3. Separate cold start, first-compile-per-route, and HMR latency — they have
   different causes. A slow first hit on one route often means that route
   imports something enormous (a charting lib, a barrel file re-exporting the
   world) rather than a bundler problem.
4. Look for import patterns that defeat incrementality: giant barrel files,
   importing server-only modules into client components, and `transpilePackages`
   covering half of `node_modules`.
5. Only then reach for bundle analysis (the experimental analyzer in 16.1+,
   per that version's docs) to find heavy dependencies and code-splitting
   opportunities. Prefer dynamic `import()` for rarely used heavy UI, and
   server components where interactivity is not needed — the cheapest bundle
   is the code never sent.

Measure before and after with the same route and a warm cache; "feels faster"
after clearing caches is usually the opposite of what happened.

## The proxy.ts rename (do not "fix" it)

Next.js 16 renamed the middleware file convention from `middleware.ts` to
`proxy.ts` at the project root. This is tied to the Next.js version, not to
the bundler. In a 16+ project, `proxy.ts` is correct and renaming it to
`middleware.ts` breaks the feature; in a pre-16 project, `middleware.ts` is
the convention. When reviewing, check the installed version first and flag a
mismatch only against that version. Reference:
https://nextjs.org/docs/app/getting-started/proxy

## Commands

```bash
next dev      # Turbopack by default on 16+
next build    # production build; bundler depends on version
next start    # serve the production build
```

## Pitfalls

- Applying a flag or config key from a different major version's docs.
- Clearing `.next` reflexively, then concluding Turbopack is slow.
- Renaming `proxy.ts` back to `middleware.ts` in a 16+ app during review.
- Keeping a webpack fallback forever after the original bug is fixed —
  retest on each Next.js upgrade.
- Optimizing bundle size in dev mode, where code-splitting differs from prod.

## Verification gate

For a performance change: same version, same route, warm cache, timed cold
start and HMR before/after. For a naming review: installed version checked
and the file convention matched to it. For a fallback: the bug or plugin is
named, reproduced, and noted for retest on upgrade.
