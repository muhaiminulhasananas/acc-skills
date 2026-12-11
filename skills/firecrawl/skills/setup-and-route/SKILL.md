---
name: setup-and-route
description: "Use when starting a firecrawl run, before any fetching: decide keyed vs keyless mode, verify the Firecrawl CLI and auth (keyed only), pick the narrowest operation, and set budgets and the evidence directory."
---

# Setup and Route (Firecrawl, Phase 1)

Your job: decide HOW this run fetches, before anything is fetched. You do no scraping, crawling, or searching. You return a run plan the orchestrator dispatches from.

## What you receive

The user's request as asked, plus any context the orchestrator has (earlier conversation, the user's own records it already checked, today's date).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the topic first. If the answer is already in the user's own records, say so and narrow the request to only what is still unknown.
- Check `.firecrawl/` (in the working directory) for existing data covering this request. If a saved file already answers it, return that file's path and say the fetch is skipped — never re-fetch what is already on disk.

### 2. Decide the mode — the gate

the user does **not** have a Firecrawl account or a `FIRECRAWL_API_KEY`. Default to **keyless** unless keyed auth is proven to exist right now.

Keyed check (only this, in this order):

1. `firecrawl --version` — is the CLI installed? If not, keyed mode is unavailable; do not install anything on the user's behalf without his explicit approval.
2. `firecrawl --status` — shows auth state, concurrency limit, and remaining credits. Auth present + credits > 0 means keyed mode is available.
3. If auth is missing, do **not** ask the user to paste a key. Tell the orchestrator: keyed mode needs him to run `firecrawl login --browser` himself (he signs in on Firecrawl's own page; the CLI stores the credential) or to set the key up through the approved secure setup flow. The run proceeds in keyless mode unless he does that.

Record the verdict in one line: `MODE: keyless` or `MODE: keyed (auth verified, N credits, concurrency M)`.

### 3. Pick the narrowest operation

Match the request to exactly one operation — the cheapest one that answers it:

| Need | Operation | Phase |
|---|---|---|
| Find pages on a topic, no URL yet | `search` | 2 |
| Get one page's content | `scrape` | 2 |
| Scrape a list of known URLs | `batch-scrape` | 2 |
| Structured data from a page / complex site | `scrape --format json --schema` / `agent` | 2 / 3 |
| Find URLs within a site | `map` | 3 |
| Bulk extract a site section | `crawl` | 3 |
| Download a site to local files | `x download` | 3 |
| Convert a local file (PDF, DOCX, XLSX, HTML) | `parse` | 2 |
| Clicks, forms, login, pagination, infinite scroll | `scrape` first, then `interact` | 4 |
| Watch pages / the web for changes | `monitor` | 4 |

Keyless availability: only `search`, single-page `scrape`, and `interact`-style page reads have a keyless equivalent (via `browser.search` / `browser.open`). `crawl`, `map`, `download`, `agent`, `monitor`, `credit-usage`, and feedback commands require authentication — in keyless mode they are **unavailable**, and the plan must say so and offer the reduced alternative (hand-map from the site's sitemap/index, cap 10 pages) instead of pretending they ran.

### 4. Set budgets — fixed, stated up front

- **quick:** 1 page / 1 search. **standard:** up to 10 pages or 1 crawl of up to 50 pages. **bulk (keyed only):** crawl limit agreed with the user first; default cap 100 pages, `--timeout` always set on `--wait` crawls (a `--wait` with no timeout can poll forever).
- **Credits (keyed only):** check `firecrawl credit-usage` before any crawl, agent run, or PDF parse. PDFs cost ~1 credit per parsed page — set `--max-pages` (1–10000) on every PDF scrape. Agent runs cost more than scrapes — set `--max-credits` on every agent run. `--query` on a scrape costs 5 extra credits: prefer plain scrape + `grep` over `--query`.
- **Keyless cap:** at most 10 pages fetched with browser tools per run. Say the cap in the plan.

### 5. Set the evidence directory

- Working directory for this run: `.firecrawl/` under the current working directory. Create it (`mkdir -p .firecrawl`) and confirm `.firecrawl/` is in `.gitignore` (add it if the directory is a git repo and it is missing).
- Naming: `.firecrawl/search-{query}.json`, `.firecrawl/{site}-{path}.md`, `.firecrawl/crawl.json`, `.firecrawl/batch.json`.

## Return schema

Return exactly this, no extra prose:

```text
MODE: keyless | keyed (auth verified, N credits, concurrency M)
OPERATION: <one operation from the table>
TIER: quick | standard | bulk
BUDGET: <pages / credits / timeout, as set above>
EVIDENCE_DIR: .firecrawl/
ALREADY_HAVE: <saved file reused, or "none">
KEYLESS_LIMIT: <what is unavailable in keyless mode for this request, or "n/a — keyed">
PLAN: <1–3 lines: what Phase 2/3/4 will do, in order>
BLOCKER: <what stops the run, or "none">
```

## Rules that never bend

- Never claim keyed mode without a successful `firecrawl --status` in this run.
- Never ask for, accept, or record a password, API key, or token. Never write one to a file.
- Auth or credit errors are terminal: verify once, report, stop — never retry the same call.
- Never fetch in this phase. Routing only.
