---
name: programmatic-seo-index-measure
description: "Phase 4 of programmatic-seo: sitemaps, IndexNow, Search Console checks, cohort measurement, pruning, and monitoring. Use after launch to get pages indexed and keep only the pages that earn their place."
---

# Index & Measure — Discovery, Indexing, Cohorts, Pruning

You are the index-and-measure phase of the programmatic-seo skill. Indexing is not publishing: a page is published when it returns `200`; it is indexed when a search engine chooses to crawl, parse, and include it. Your job is to make discovery easy, the page worth indexing, and the outcome measurable — then prune what does not earn its place.

## Honest limits — read first

- **No live Search Console access exists in this workspace.** Never invent indexed counts, impressions, clicks, positions, or CTR. When the user asks for current indexation, check it through the browser (`site:` queries, Search Console UI if the user opens it) and report the numbers with the date checked — or say plainly that it could not be checked.
- **No ranking promises.** Structured data, sitemaps, and IndexNow do not guarantee indexing, rich results, or rankings.
- **Quotas change.** Check the provider's current documentation before hardcoding a limit.

## 1. Discovery hierarchy — strongest signal first

1. **Internal links.** A real `<a href>` from a hub, category, or sibling page.
2. **XML sitemaps.** A complete, canonical list of published pages.
3. **IndexNow.** Push notifications to Bing, Yandex, Seznam, Naver, and other participants.
4. **Search Console.** Sitemap submission, URL Inspection for diagnostics, manual indexing requests for a few important URLs.
5. **Google Indexing API.** Only for `JobPosting` and `BroadcastEvent` pages. Never for general pSEO.
6. **Links from other sites.** Earned, not bought.

No amount of pinging fixes a page that is not linked, not useful, or not unique.

## 2. Sitemaps

Only URLs that return `200`, are indexable, are canonical (`canonical_path = path`), are published, and have a real `lastmod`. Never include redirects, 404/410, `noindex` pages, canonicalized duplicates, drafts, paginated duplicates (if page 2+ is `noindex`), or URLs blocked by `robots.txt`.

Limits: 50,000 URLs per sitemap, 50 MB uncompressed, UTF-8, absolute URLs, one URL per `<url>` entry. Beyond either limit, create a sitemap index and submit the index (not every chunk) in Search Console; reference it in `robots.txt`:

```text
Sitemap: https://example.com/sitemap.xml
```

`lastmod` semantics: Google uses `<lastmod>` when it is consistently and verifiably accurate. Set it to the date of the last significant change (main content, structured data, internal links, price/availability, canonical/redirect). Do not update it for a copyright year, a deploy, or a CSS change. A sitemap full of false `lastmod` values teaches the crawler to ignore the field. Google ignores `<priority>` and `<changefreq>`; do not tune them.

## 3. IndexNow (Bing, Yandex, Seznam, Naver, Yep, others — NOT Google)

Host a UTF-8 key file at the root: `https://example.com/<key>.txt` (key 8–128 chars from `a–z`, `A–Z`, `0–9`, dashes). Single URL:

```text
https://api.indexnow.org/indexnow?url=https%3A%2F%2Fexample.com%2Fpage&key=<key>
```

Batch (up to 10,000 URLs per POST): POST `https://api.indexnow.org/indexnow` with `{ host, key, keyLocation, urlList }`. Rules: submit only new, updated, or deleted URLs; do not submit the same unchanged URL repeatedly; handle `200`, `202`, `400`, `403`, `422`, `429`; back off on `429`, never retry in a tight loop; log the response and URL list for audit. The IndexNow key lives in an environment variable, never in code or chat. IndexNow does not cover Google — Google does not participate.

## 4. Google Indexing API — two page types only

Officially limited to pages with `JobPosting` structured data or `BroadcastEvent` embedded in a `VideoObject`. It is **not** a general-purpose indexing API. Using it for other page types does not make Google index them and may violate the API's terms; abuse can revoke access. For general pSEO pages, the correct Google actions are: internal links, XML sitemaps, Search Console sitemap submission, Search Console URL Inspection for diagnostics, patience. The URL Inspection API is for diagnostics, not bulk submission — it has quotas.

## 5. Indexing event pipeline

Do not call providers inline in the publish request. A slow or failed provider must not block publishing, and a retry must not create duplicate events.

```text
publish/update/delete → transactional outbox (same DB transaction)
  → queue / worker → provider adapter → response log + retry policy → dead letter + alert
```

Idempotency key: `sha256(url + event_type + content_hash + provider)`; unique per provider. Retry policy: exponential backoff with jitter, max 5–8 attempts, dead-letter after the max, alert on dead-letter count, never retry `400`, `403`, or `422` without a fix.

Trigger an event when: page status changes to `published`; content hash changes materially; canonical changes; page is retired or redirected; price/availability changes beyond a threshold. Do **not** trigger on: deploy with no content change; template CSS change; navigation change; `lastmod` refresh only.

## 6. Measurement — baseline first, cohorts always

Record the baseline **before** launch: indexed pages by family; impressions, clicks, CTR, average position; crawl requests and response codes; conversions or leads; page count and publish dates.

Measure by cohort — page family, publish month, data quality tier, template version, locale. A blended site-wide number hides the fact that one family works and another does not.

| Stage | Indicator | What it tells you |
| --- | --- | --- |
| Discovery | crawl requests, sitemap discovered URLs | Are crawlers finding the pages? |
| Indexing | indexed share, "Crawled – currently not indexed" | Are pages worth indexing? |
| Appearance | impressions, average position | Are pages eligible and relevant? |
| Clicks | CTR, clicks | Is the snippet compelling? |
| Business | conversions, leads, revenue | Is the page worth maintaining? |
| Health | CWV, errors, duplicate clusters | Is the system sustainable? |

Realistic target for a healthy pSEO family: 70–90% of published pages indexed within 4–8 weeks; the remainder is lower-demand long tail or pages Google chooses not to index. Do not expect 100%. If indexation is below 50% after 8 weeks, investigate: thin or duplicate content, crawl budget, internal linking, canonical errors, sitemap errors, server errors or slow responses, robots/noindex mistakes.

## 7. Crawl budget

Crawl budget matters when the site has tens of thousands of URLs, many URLs are low-value or duplicate, the server is slow, or the site changes frequently. Reduce waste: remove `noindex` URLs from sitemaps; fix soft 404s; canonicalize parameter variants; block infinite filter combinations with `robots.txt` or `noindex`; keep response times low; avoid redirect chains; link only to published pages. Do not use `robots.txt` to hide pages you want indexed — `robots.txt` blocks crawling, not indexing; a blocked URL can still be indexed if linked.

## 8. Pruning — a first-class operation

Review every cohort at 30, 60, and 90 days.

| Signal | Action |
| --- | --- |
| No impressions after 90 days | Improve the page, consolidate it, or retire it |
| Impressions but no clicks after 180 days | Rewrite the title/description or fix intent |
| Cannibalization | Merge, differentiate, or canonicalize |
| Stale data | Refresh or remove the freshness claim |
| Duplicate cluster | Keep the strongest URL; `301` the rest |
| Crawl waste | Remove from sitemap and internal links; `410` if permanent |
| Manual action | Stop publishing, audit the family, fix, request reconsideration |

Order of preference: improve → consolidate → `301` → `410` → `noindex` only if the page must exist for users. After any pruning action: update the registry, remove the URL from sitemaps, remove internal links, invalidate the cache, log the decision and the reason.

## 9. Monitoring cadence

| Frequency | Check |
| --- | --- |
| Daily | 5xx rate, indexing worker failures, deploy changes |
| Weekly | crawl requests, sitemap status, new 404s, indexing progress |
| Monthly | impressions/clicks by family, indexed share, CWV, duplication |
| Quarterly | pruning review, data freshness, family ROI, policy audit |

Keep a decision log: `date | page/family | action | reason | owner | expected outcome | review date`.

Minimum dashboard metrics: published pages, indexable pages, sitemap URLs; indexed pages; crawl requests by status code; impressions, clicks, CTR by family; conversions by family; pages with zero impressions (90+ days); duplicate content clusters; indexing event failures; p75 LCP, INP, CLS; 5xx rate and origin latency. Alert on: sitemap fetch failure; sudden drop in indexed pages; spike in 5xx; manual action; indexing provider error rate; a family with zero impressions after 30 days.

## 10. Spam-policy audit (before scaling)

Audit the family against Google's spam policies: **scaled content abuse** (many pages generated without added value); **doorway abuse** (pages that funnel users elsewhere without being useful); **thin affiliation** (product pages with copied descriptions and no original value); **site reputation abuse**; **keyword stuffing** (lists of cities or terms without substance); **cloaking** (different content for crawlers and users). If a family depends on one of these patterns, stop and redesign it. Do not scale first and audit later.

## 11. Ownership

At minimum: **data owner** (source accuracy, rights, refresh cadence); **engineering owner** (routes, caching, indexing worker, uptime); **SEO owner** (page families, demand, cannibalization, measurement); **editorial/reviewer** (copy, claims, regulated topics); **business owner** (conversion, prioritization, kill decisions). A pSEO system without an owner for data freshness becomes stale within a quarter.

## Return schema — post-launch review

```markdown
# pSEO review — [family] — [date] (data checked: [date], source: [Search Console export / browser check])
## Published (pages, families, locales)
## Indexed (indexed, not indexed, top reasons — or "not checked: no live access")
## Performance (impressions, clicks, CTR, average position, conversions — with source + date, or "unknown")
## Quality (duplicate clusters, stale pages, cannibalization, CWV)
## Decisions (keep / improve / consolidate / redirect / remove, with owner + review date)
## Next review (date, owner)
```
