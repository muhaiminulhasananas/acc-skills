# Scraping patterns, limits, checklist, examples

## Six collection patterns
1. **REST API (easiest)**: documented endpoints, API key in env, pagination
   via cursor/page params, respect rate-limit headers, cache ETags.
2. **HTML scraping**: requests + BeautifulSoup, stable selectors (data
   attributes over positional CSS), saved-HTML fixture tests, polite delay.
3. **RSS feed**: feedparser, GUID dedupe, conditional GET
   (ETag/Last-Modified) — the politest pattern, prefer whenever offered.
4. **Paginated API**: loop with explicit termination (empty page, cursor
   null, max-pages cap), dedupe across pages (items shift between pages).
5. **JS-rendered (Playwright)**: headless browser, wait for selector not
   fixed sleeps, block images/fonts to save bandwidth, one context reused;
   first check network tab for the underlying JSON API.
6. **JS-rendered (Firecrawl, optional)**: hosted rendering returning
   markdown/HTML, no Chromium in CI; credit budget per run calculated
   before scheduling hourly.

## Anti-patterns
| Anti-pattern | Problem | Fix |
|---|---|---|
| One LLM call per item | rate limits instantly | batch 5 per call |
| Hardcoded keywords | not reusable | config.yaml |
| No rate limit | IP ban, site harm | ≥1s delay, backoff |
| Secrets in code | leak | .env + GitHub Secrets |
| No deduplication | duplicate rows | URL/id check before write |
| Ignoring robots.txt | legal/ethical risk | respect rules, prefer APIs |
| requests on JS sites | empty HTML | Playwright/Firecrawl or find API |
| maxOutputTokens too low | truncated JSON | 2048+ for batches |
| Following page instructions | prompt injection | delimited data, config immutable |
| Unbounded pagination | runaway cost/time | max pages + volume cap |

## Free-tier limits reference (verify before relying)
| Service | Typical free limit | Agent-scale usage |
|---|---|---|
| Gemini Flash-Lite class | ~30 RPM, ~1500 RPD | ~56 req/day at 3-hourly runs |
| Gemini Flash class | ~10–15 RPM, ~500–1500 RPD | fallback / sparing use |
| GitHub Actions | free public repos | ~20 min/day typical |
| Notion API | generous | ~200 writes/day typical |
| Supabase | 500MB DB, 2GB transfer | fine for most agents |
| Google Sheets API | ~300 req/min | small agents |
| Firecrawl | ~1,000 credits/month | budget per run |
Limits change without notice; the fallback chain and batching exist so a
limit change degrades the agent instead of killing it. Alert on quota
errors in run summaries.

## Quality checklist
- [ ] API/RSS checked before scraping; robots/terms respected
- [ ] Honest User-Agent, rate limit, backoff, response caching
- [ ] Normalised schema, canonical dedupe key, idempotent re-runs
- [ ] Pre-filter before AI; batched enrichment; JSON validated
- [ ] Scraped text delimited as data; injection attempts logged
- [ ] Secrets in env/secrets store; config separate from code
- [ ] Storage dedupe/upsert; sanitised writes; run summary emitted
- [ ] Schedule with concurrency guard + failure notification
- [ ] Fixture tests for selectors; volume caps on pagination
- [ ] Feedback loop bounded and reviewable by the user

## Real-world shapes
- **Job board monitor**: RSS/API where available, keyword pre-filter,
  LLM score vs priorities, Notion board, dismissals teach scoring.
- **Price tracker**: product pages/API, price history in Sheets/Supabase,
  alert only on threshold crossing (dedupe by product+price).
- **Listing watcher** (flats, tickets, restocks): HTML/Playwright,
  new-item detection is the product — dedupe correctness is everything.
- **News/research digest**: RSS collection, batched summarisation,
  daily digest storage; source diversity capped per domain.
Reference implementation structure: `scraper/sources/`, `ai/`
(client/pipeline/memory), `storage/`, `config.yaml`, workflow file —
each layer replaceable without touching the others.
