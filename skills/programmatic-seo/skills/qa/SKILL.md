---
name: programmatic-seo-qa
description: "Phase 3 of programmatic-seo: inventory lint, canary launch, acceptance tests, CI gates, and rollback plan. Use before any pSEO launch or deploy."
---

# QA — Lint, Canary, Acceptance Tests, Rollback

You are the QA phase of the programmatic-seo skill. Nothing ships until this phase passes. Run a canary, not a big bang.

## 1. Inventory lint (deterministic, run first)

```bash
python3 scripts/pseo_lint.py <page-inventory.csv>
python3 scripts/pseo_lint.py <page-inventory.csv> --json   # CI
python3 scripts/pseo_lint.py <page-inventory.csv> --strict  # warnings become errors
```

The linter (a Muse-native script in this skill, standard library only, no network) checks: duplicate paths; published pages that are not indexable / not `200` / not self-canonical; thin unique-fact counts (default minimum 5); template placeholders (`{`, `}`, `undefined`, `null`, `nan`) in titles, descriptions, and H1s; duplicate content hashes, titles, and descriptions among published pages; canonical/redirect chains, cycles, and self-redirects; `lastmod` in the future or stale; same `primary_query` in one family (cannibalization signal); reserved first path segments; path depth and format. Exit `0` = pass (warnings allowed unless `--strict`); `1` = validation errors; `2` = file/format error.

Expected on the ShopExample example: `python3 scripts/pseo_lint.py examples/shop-example/page-inventory.csv` → `RESULT: PASS`.

## 2. Pre-launch checklist

### Data and eligibility
- [ ] Every published page has a page-family owner.
- [ ] Every published page has at least the minimum number of unique facts, each with a source and retrieval date.
- [ ] Data rights allow republication.
- [ ] No page is a template-only variation of a sibling; no duplicate `content_hash` among published pages.
- [ ] No unresolved cannibalization between siblings.
- [ ] `lastmod` reflects a real change; stale pages refreshed or stripped of the freshness claim.

### Routes and rendering
- [ ] Every published path returns `200`; a random invalid path returns `404`; a retired path returns `410` or a single-hop `301`.
- [ ] The page is server-rendered with JavaScript disabled; no `200` page with an empty template or "not found" body.
- [ ] The canonical is self-referencing and absolute; no redirect chains; no `noindex` on a published page; trailing-slash policy consistent.

### Metadata and structured data
- [ ] Title and description unique; no placeholders; one H1 per page; Open Graph image exists and is relevant.
- [ ] JSON-LD parses and matches visible content; no fake ratings, reviews, prices, or authors; breadcrumb schema matches the visible breadcrumb; `hreflang` clusters complete and self-referencing.

### Discovery
- [ ] Sitemap contains only published, canonical, `200` URLs; under 50,000 URLs and 50 MB per file; sitemap index submitted in Search Console; `robots.txt` references the sitemap.
- [ ] No published page is orphaned; hub pages link to every published child; pagination crawlable; facets canonicalized or `noindex` as planned.

### Performance and UX
- [ ] LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 at p75; primary content works without JavaScript; usable on a mid-range mobile device; no intrusive interstitial; images have width/height and alt text.

### Analytics and legal
- [ ] Conversion events fire correctly; consent respected; privacy policy covers the data shown; regulated topics (e.g. ShopExample medicine pages) have a reviewer and disclaimer; no personal data in URLs or structured data; data-source terms respected.

## 3. Acceptance tests (run on the preview URL before launch)

```bash
# Published page — expect HTTP/2 200, self-canonical, no noindex
curl -sSI https://example.com/example-city/fashion | head -20
curl -s https://example.com/example-city/fashion | grep -o '<link rel="canonical"[^>]*>'
curl -s https://example.com/example-city/fashion | grep -o '<meta name="robots"[^>]*>'

# Invalid page — expect HTTP/2 404
curl -sSI https://example.com/example-city/not-a-real-category | head -5

# Sitemap — only canonical URLs, count matches the registry
curl -s https://example.com/sitemap.xml | head -40
curl -s https://example.com/sitemaps/pseo-1.xml | grep -c '<url>'

# Structured data — extract rendered JSON-LD, paste into the Schema Markup Validator
curl -s https://example.com/example-city/fashion -o page.html
python3 -c "
import re
from pathlib import Path
html = Path('page.html').read_text(encoding='utf-8')
blocks = re.findall(r'<script type=\"application/ld\+json\">(.*?)</script>', html, re.S)
print('\n\n'.join(blocks))
"
```

Rendered-page audit (sample 10–20 URLs per family): fetch with JavaScript disabled; confirm H1, answer, data table, and internal links are in the HTML; confirm the page is not a soft 404; confirm title/description unique; confirm the page is linked from a hub; record response time and HTML size.

## 4. Canary launch

| Phase | Pages | Duration | Decision |
| --- | --- | --- | --- |
| Canary | 20–50 | 14 days | Crawl, index, errors, early impressions |
| Cohort 1 | 100–300 | 30 days | Indexed share, impressions per page, CTR |
| Scale | 1,000+ | 60–90 days | Conversion, crawl budget, duplication, pruning |

At each phase, compare against the baseline and the control group. **Do not scale because pages are indexed.** Indexation is a necessary condition, not proof of value. Scale when the cohort shows impressions, clicks, and a plausible path to conversion.

Launch sequence: freeze the data snapshot → run the inventory lint → deploy to a preview URL → run the acceptance tests on the preview → crawl the preview with a small crawler, check status codes and canonicals → publish the canary pages → submit the sitemap index → notify IndexNow for the canary URLs → monitor 404s, 5xx, crawl requests, and indexing for 48 hours → review at 14 days; decide whether to expand. Do not submit every URL to every provider on day one.

## 5. CI gates (minimum)

```yaml
- name: Validate pSEO inventory
  run: python3 scripts/pseo_lint.py page-inventory.csv
- name: Test invalid route
  run: |
    status=$(curl -s -o /dev/null -w "%{http_code}" "$PREVIEW_URL/example-city/not-a-real-category")
    test "$status" = "404"
```

Minimum CI gates: inventory lint passes; invalid slug returns `404`; published slug returns `200`; canonical is self; sitemap contains no unpublished URLs; JSON-LD parses; no duplicate titles or content hashes.

## 6. Rollback plan

Before launch: back up the registry; back up the redirect map; know how to purge the CDN by tag; know how to disable the indexing worker; know who can approve an emergency rollback.

| Failure | Rollback |
| --- | --- |
| Bad template deployed | Revert the deploy; purge the cache |
| Wrong data in pages | Restore the previous snapshot; purge affected tags |
| Index bloat | Remove from sitemap, `noindex`, fix internal links, then `410` if permanent |
| Manual action | Stop publishing, audit the family, fix, request reconsideration |
| 5xx under crawler load | Scale origin, add cache, reduce crawl rate if necessary |
| Duplicate canonical | Fix the canonical, purge, resubmit the sitemap |
| Bad redirect map | Revert the redirects; test one hop per URL |

## 7. Incident playbook (first steps)

- **Traffic drop after launch:** check manual actions and security issues → `robots.txt`, `noindex`, canonical changes → 5xx and response time → sitemap replaced or emptied → crawl rate and indexed count → deploy changed template/metadata. If the drop is site-wide, roll back the deploy first, then diagnose.
- **Index bloat:** identify URL patterns → remove from sitemaps → fix internal links → `noindex` if they must remain accessible → `410` if permanently gone → confirm the count in Search Console over 2–4 weeks.
- **Soft 404s:** find `200` pages with "not found" or empty content → return a real `404`/`410` → remove from sitemaps and internal links → add a regression test.
- **Duplicate clusters:** group by `content_hash` and near-duplicate score → keep the strongest URL → merge unique facts into the survivor → `301` the others → update internal links and the sitemap.
- **Stale data:** identify pages whose source changed → refresh facts and `lastmod` → if the source is unavailable, remove the freshness claim or suppress the page. Never leave a "last updated today" label on unchanged data.
- **Indexing provider failure:** check provider status and response code → retry `429` and `5xx` with backoff → do not retry `400`, `403`, or `422` without a fix → dead-letter queue → alert the owner. Sitemaps and internal links remain the fallback; a failed ping is not a publishing failure.

## Return schema

```markdown
# QA — [project] — [date]
## Lint result (command, exit code, errors/warnings, file)
## Checklist (pass/fail per section, with evidence)
## Acceptance tests (URL → status → canonical → schema result)
## Canary plan (pages, dates, decision criteria)
## Rollback readiness (backups, purge path, approver)
## Blockers (anything that must stop the launch)
```
