---
name: seo
description: Audit and improve search visibility through technical SEO, intent-mapped content, truthful structured data, internal linking, and Core Web Vitals work, with page-specific fixes and measurement. Use for crawl or indexation problems, ranking drops, schema markup, sitemap and robots changes, or planning keyword-to-URL mapping.
---

# SEO

Search engines reward pages that are crawlable, fast, and unambiguously the
best answer to one query intent. Work in that order: a brilliant page that is
blocked, duplicated, or slow will not rank, and no schema trick compensates.

## Workflow

### 1. Diagnose before prescribing

Establish the baseline from evidence, not vibes: Search Console coverage and
queries, analytics landing pages, a crawl of the real site (or the built
output), and the rendered HTML a crawler sees. Classify the problem first —
not crawled, crawled not indexed, indexed not ranking, ranking not clicked,
or clicked not converting. Each has a different fix; "more keywords" answers
none of them directly.

### 2. Technical foundations

- **Crawlability:** `robots.txt` blocks only genuinely low-value surfaces
  (admin, faceted duplicates, internal search); important pages sit within a
  few clicks of the homepage; no redirect chains over two hops; server errors
  and soft-404s hunted down.
- **Indexability:** one canonical URL per piece of content, self-referencing
  and consistent with sitemap and internal links; `noindex` only where
  intended; parameter, print, and AMP-style variants canonicalized or blocked;
  hreflang pairs reciprocal and pointing at indexable URLs.
- **Sitemaps:** list only canonical, indexable, 200-status URLs; split large
  sitemaps; keep `lastmod` honest (real change dates, not build time).
- **Rendering:** critical content and links present in server-rendered HTML;
  client-only rendering is a risk to verify, not assume away. Mobile layout
  is the indexed layout — content hidden on mobile is effectively absent.

### 3. Performance (Core Web Vitals)

Targets at the 75th percentile of real users: LCP under 2.5s, INP under
200ms, CLS under 0.1. Usual wins: preload the hero image/font, size images
responsively and reserve their space, defer non-critical JS, cut third-party
scripts that block interaction, and cache HTML/assets sanely. Measure with
field data where available; a lab score alone can mislead in both directions.

### 4. Intent mapping and on-page work

- One primary intent per URL. Map queries to pages in a table; where two
  pages chase the same intent (cannibalization), merge, differentiate, or
  canonicalize — do not publish a third.
- Titles: unique per page, primary topic early, roughly 50–60 characters,
  written for the click as much as the crawl. Meta descriptions: unique,
  honest, ~120–160 characters, containing the reason to choose this result.
- One clear `H1`; heading hierarchy mirrors the content's actual structure.
  Body copy answers the query completely before it sells; thin or near-
  duplicate pages get consolidated or genuinely differentiated.
- Internal links: descriptive anchors from strong, relevant pages to the
  pages you want to rank; orphan pages get links or get removed. External
  links go to sources you would defend.

### 5. Structured data — truthful or not at all

Add schema that matches visible content: `Organization`/`LocalBusiness` on
the homepage, `Article` on editorial pages, `Product` + `Offer` where price
and availability are real and current, `BreadcrumbList` for hierarchy,
`FAQPage` only for genuine on-page Q&A. Validate with the search engine's
rich-results test. Markup describing content that is not on the page is a
spam signal, not a shortcut.

## Example audit output

```text
[HIGH] 1,240 product URLs canonicalize to the category page
Evidence: crawl shows rel=canonical to /category/shoes on every product;
Search Console reports them as "Alternate page with proper canonical tag".
Fix: self-referencing canonical per product; keep category canonical only on
filtered variants. Re-crawl and watch coverage for two weeks.
[MEDIUM] /guides/* LCP 3.8s (field, p75) — hero image unpreloaded, 1.9MB.
Fix: responsive sizes, preload the LCP image, compress to modern format.
```

Every recommendation names the page or template, the evidence, the fix, and
how success will be observed.

## Pitfalls

- Changing titles, URLs, and internal links simultaneously, then being unable
  to attribute the movement. Stage changes; log dates.
- Migrating URLs without a one-to-one redirect map and internal-link update.
- Keyword stuffing, doorway pages, bought links, and generated thin content —
  short-term gains with manual-action risk.
- Treating a ranking dip as an SEO problem when the cause is tracking,
  seasonality, or a site outage. Check the boring explanations first.
- Reporting positions without traffic, clicks, or conversions alongside.

## Verification gate

- [ ] Problem classified (crawl / index / rank / click / convert) with evidence
- [ ] Canonicals, robots, sitemaps, and redirects consistent and re-crawled
- [ ] CWV measured on field data; fixes tied to the failing metric
- [ ] Intent map has one owner URL per query; cannibalization resolved
- [ ] Schema matches visible content and passes validation
- [ ] Change log started, with a review date and the metric that decides success

## Reference

Detailed material: `references/audit-playbook.md` — read it when implementing or reviewing in depth.
