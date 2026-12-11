---
name: firecrawl-research-index-refresh-maintain
description: "Keep a research index fresh and honest — check staleness, re-crawl changed pages, dedupe, verify the credit balance, and warn when an index is too stale to answer from. Use as phase 4 of firecrawl-research-index."
---

# Refresh & Maintain — Phase 4 of firecrawl-research-index

An index rots. This phase decides whether it is still trustworthy, refreshes
what changed, and says plainly when it is not.

## Inputs

- The phase-3 return and the manifest at
  `~/workspace/research-index/<slug>/manifest.json`.

## Steps

1. **Read the manifest.** Record created date, last-updated date, page
   count, provenance, and credits spent to date.
2. **Judge freshness.**

   | Corpus | Fresh for | Stale after |
   |---|---|---|
   | Stable docs (specs, textbooks) | 90 days | 90 days |
   | Active library / product docs | 30 days | 30 days |
   | Fast-moving topics (pricing, releases, news) | 7 days | 7 days — and never answer live-state questions from the index at all |

   An index past its fresh window is STALE: answers from it carry a stale
   warning, and a refresh is offered before the next query run.
3. **Refresh only what changed (Firecrawl path).** Check the credit balance
   first (`GET /v2/team/credit-usage`). Re-scrape the pages whose source is
   likeliest to have changed (changelog, release notes, homepage first);
   keep the rest. Respect the same budgets as a build (20 pages / 50
   credits default). **Keyless path:** re-fetch the same pages with
   `browser.open` and compare; replace the page file only when the content
   actually changed, and update its fetched date.
4. **Dedupe.** Normalize URLs (strip trailing slashes, fragments, tracking
   parameters) and merge duplicates, keeping the newest fetch. Remove page
   files whose source URL now 404s, and record them in the manifest's
   `failed` list.
5. **Update the manifest**: `updated` date, new page count, credits spent
   this refresh, and a `stale` flag (`true`/`false`). Never edit the
   manifest's provenance — an index built keyless stays keyless even if a
   key appears later; a re-build under a new path gets a new manifest entry,
   not a rewrite of history.
6. **Report** freshness verdict, pages refreshed / removed, credits spent,
   and the next recommended refresh date.

## Return schema (to the orchestrator)

```json
{
  "slug": "<index slug>",
  "fresh": true | false,
  "stale": true | false,
  "pages_refreshed": 3,
  "pages_removed": 1,
  "credits_spent": 3,
  "next_refresh": "2026-12-16",
  "manifest": "~/workspace/research-index/<slug>/manifest.json"
}
```

## Rules that never bend

- Never silently answer from a stale index. A stale index warns first.
- Never refresh past the build budgets without the user's explicit approval.
- Never rewrite provenance history. A path change is a new manifest entry.
- Never spend credits without checking the balance first.
- A removed page is recorded in the manifest, never silently deleted from
  the record.
