# SEO Audit Playbook (seo reference)

## Data sources and what each proves
- Search Console: queries, impressions, CTR, average position, coverage
  states, Core Web Vitals field data, manual actions, sitemap status. The
  ground truth for Google; verify property covers all host/protocol variants.
- Analytics: landing-page sessions, engagement, conversions by organic
  channel. Rankings without conversions are vanity.
- Crawl (Screaming Frog / Sitebulb / open-source crawler): status codes,
  titles/metas duplicates and lengths, canonicals, hreflang, redirect chains,
  orphan pages, internal link counts, structured-data presence.
- Rendered HTML check: fetch key templates with JS disabled and compare
  content/links; use URL Inspection's rendered view for disputed pages.
- Log files (large sites): actual crawler behavior, wasted crawl on
  parameters/facets, status-code distribution for bots.

## Coverage-state triage
| State | Likely cause | First check |
| --- | --- | --- |
| Discovered, not indexed | low authority/internal links, crawl budget | internal links, sitemap inclusion |
| Crawled, not indexed | thin/duplicate/low value judgment | content uniqueness vs indexed siblings |
| Alternate page with canonical | canonical points elsewhere (intended?) | canonical target correctness |
| Duplicate without user canonical | near-duplicate URLs competing | consolidate or canonicalize |
| Blocked by robots | rule too broad | robots.txt tester on the exact URL |
| Soft 404 | empty/error page returning 200 | status codes on empty states |
| Server error (5xx) for bots | capacity/timeouts under crawl | logs, response times |

## Technical checks in detail
- Redirects: chains <= 2 hops, no loops, HTTP to HTTPS single hop, trailing
  slash and case variants unified, old URLs from migrations mapped 1:1.
- Canonicals: absolute URLs, self-referencing on indexable pages, consistent
  across sitemap/internal links/og:url; canonical to a noindex or redirecting
  URL is a defect.
- Hreflang: reciprocal pairs, valid language/region codes, x-default,
  targets indexable and canonical to themselves.
- Pagination: crawlable links, self-canonical per page (not all to page 1
  unless content truly duplicates), noindex decisions deliberate.
- Facets/filters: parameter handling strategy — canonical, robots, or
  indexable landing pages for valuable combinations only.
- Structured data validation: rich-results test per template; monitor
  enhancement reports for invalid items after deploys.
- Mobile: viewport, tap targets, content parity with desktop, intrusive
  interstitials absent.

## CWV remediation by metric
- LCP: preload hero image with fetchpriority, responsive sizes/srcset,
  modern formats, server response time, render-blocking CSS/JS removal,
  font display swap with preloaded critical font.
- INP: break long tasks, defer third parties, reduce JS bundle/hydration
  cost, avoid layout thrash in handlers, web workers for heavy compute.
- CLS: width/height or aspect-ratio on media, reserved slots for ads/embeds,
  font fallback metrics matched, no content injected above existing content.
Measure field p75 per template group; lab tests (Lighthouse) for diagnosis,
not as the success metric.

## Keyword/intent mapping template
```text
Query cluster | Intent | Owner URL | Current position | Volume | Value | Action
buy trail shoes | transactional | /category/trail | 8 | ... | high | improve category copy + links
how to clean trail shoes | informational | /guides/cleaning | 3 | ... | med | add FAQ schema (real Q&A)
```
Cannibalization check: same cluster, two URLs alternating in results across
weeks. Fix by merging content into the stronger URL with a redirect, or
re-intenting one page (different query, title, headings, internal anchors).

## Title/meta formulas (starting points, then test)
- Title: `Primary Topic – Specific Modifier | Brand` (~50–60 chars).
- Meta: `Action + topic + value + one supporting detail` (~120–160 chars).
- Rewrite triggers: duplicate titles, truncation hiding the keyword, CTR far
  below position peers in Search Console. Change one template at a time and
  annotate the date; judge after enough impressions, not days.

## JSON-LD skeleton (Article)
```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "Exact visible headline",
  "author": {"@type": "Person", "name": "Real Author"},
  "publisher": {"@type": "Organization", "name": "Brand"},
  "datePublished": "2026-01-15",
  "dateModified": "2026-02-01"
}
```
Every field must match visible page content; dates reflect real updates.

## Reporting
Monthly: organic clicks/impressions/CTR by template group, indexed-page
count vs sitemap, CWV pass rate, top movers with hypothesized cause tied to
the change log, conversions. Separate branded vs non-branded queries —
branded growth can mask non-branded decline.
