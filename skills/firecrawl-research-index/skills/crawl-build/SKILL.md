---
name: firecrawl-research-index-crawl-build
description: "Crawl and build a research index — map the corpus, fetch pages via Firecrawl (keyed path) or Muse browser tools (keyless path), and persist a manifest plus one file per page on disk. Use as phase 2 of firecrawl-research-index."
---

# Crawl & Build — Phase 2 of firecrawl-research-index

Turn a scope into an index on disk: map first, fetch second, persist
everything with its provenance. Nothing is answered from a page that is not
in the index.

## Inputs

- The phase-1 return: slug, corpus, path, budgets, tier, scope file.

## Steps

### 1. Map before you fetch

- **Firecrawl path:** `POST /v2/map` with the corpus root URL. Take the
  returned URL list; keep only URLs inside the scoped corpus (includePaths).
- **Keyless path:** `browser.search` (broad-first, short 2–4 word queries)
  plus `browser.open` on the corpus root to enumerate its links. Keep only
  URLs inside the scoped corpus.
- If the map returns nothing useful, stop and report it — do not crawl blind.

### 2. Check credits (Firecrawl path only)

`GET /v2/team/credit-usage` before any crawl or batch job. If remaining
credits are below the budgeted cost, stop and report the balance to the
user. Never start a job you cannot afford.

### 3. Fetch — cheapest first

- **One page:** Firecrawl `POST /v2/scrape` (`formats: ["markdown"]`) or
  keyless `browser.open`.
- **Many known URLs:** Firecrawl `POST /v2/batch/scrape` (async — poll
  `GET /v2/batch/scrape/{job_id}` every 10 s, max 12 polls, then stop and
  report) or keyless `browser.open` one URL at a time.
- **A whole site/section you cannot enumerate:** Firecrawl `POST /v2/crawl`
  with an explicit `limit` (never uncapped; default 20, hard cap 50).
  Poll `GET /v2/crawl/{id}` the same way. Keyless: enumerate by hand from
  the map and fetch individually; if enumeration fails, cap at the budget
  and record the gap.
- **Developer-index questions** (error message, library behaviour):
  Firecrawl `POST /v2/search/developer` with `{"query": "..."}`; keyless:
  `browser.search` restricted to the library's docs / GitHub issues.
- **Papers:** Firecrawl research endpoints (verify the URL shape against
  docs.firecrawl.dev first — the two originals disagree); keyless:
  `browser.search` + `browser.open` on the paper page.
- **Rate limits:** HTTP 429 is a hard stop. Back off 2–4 minutes, retry at
  most twice, then stop and record the failure. Never hammer.
- **Ask for the smallest format.** A summary beats full markdown when only
  the gist is needed; fetch full markdown only for pages the index must
  answer from.

### 4. Persist the index

Under `~/workspace/research-index/<slug>/`:

- `manifest.json` — see `references/index-schema.md`. Provenance is
  mandatory: `firecrawl` or `keyless-browser`. One manifest per index,
  updated on every build.
- `pages/<n>.md` — one file per page, in fetch order:
  `source_url`, `fetched_date`, `title`, then the cleaned content. Keep
  the original URL verbatim; never rewrite it.
- Failed URLs go in `manifest.json` under `failed`, with the reason
  (timeout, 404, rate-limited, paywalled). A failed page is never silently
  treated as indexed.
- Dedup by normalized URL (strip trailing slashes, fragments, and tracking
  parameters). A page fetched twice is stored once.

## Return schema (to the orchestrator)

```json
{
  "slug": "<index slug>",
  "provenance": "firecrawl | keyless-browser",
  "pages_indexed": 12,
  "pages_failed": [{"url": "<url>", "reason": "<reason>"}],
  "credits_spent": 12,
  "manifest": "~/workspace/research-index/<slug>/manifest.json",
  "index_dir": "~/workspace/research-index/<slug>/",
  "gaps": ["<part of the corpus that could not be indexed>"]
}
```

## Rules that never bend

- Never fetch without a `limit`. An uncapped crawl is forbidden.
- Never claim a Firecrawl call ran on the keyless path, or vice versa.
  Provenance in the manifest is a fact, checked.
- Never store the API key anywhere — not in the manifest, not in a page
  file, not in a log. Calls read `$FIRECRAWL_API_KEY` from the environment
  only.
- A page that failed is recorded as failed, never as indexed.
- Public sources only. Never fetch behind a login the user did not approve.
