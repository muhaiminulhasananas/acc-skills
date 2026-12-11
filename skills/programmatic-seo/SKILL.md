---
name: programmatic-seo
description: "Build programmatic SEO (pSEO) page systems at scale — turn structured data into search-optimised pages with templates, a page registry, eligibility gates, internal links, JSON-LD, sitemaps, IndexNow, and pruning. Use when planning or building location, category, comparison, entity or directory pages (for example ShopExample shop pages per Dhaka area and category), auditing a page-generation pipeline, or fixing thin-content, cannibalization, indexing or crawl-budget problems. Not for writing individual articles or mass-generating pages without unique data."
license: MIT
compatibility: "Muse-native. Rendering guidance targets the user's stack (Vercel + Next.js, Supabase Postgres). No live Search Console or ranking data is available here — verification is via rendered-page checks and search-index checks through the browser, never invented rankings."
metadata:
  version: "1.0.0"
  source: "Researched from marianif/programmatic-seo-architect (MIT) and creativedeals/free-claude-skill-programmatic-seo; rebuilt as an original Muse-native skill — not a copy. Programmatic SEO is NOT in the user's marketingskills skill (verified zero hits); this skill fills that gap."
  keywords: "programmatic SEO, pSEO, location pages, category pages, page registry, eligibility gates, thin content, sitemap, IndexNow, JSON-LD, internal linking, pruning, ShopExample"
---

# Programmatic SEO (Muse)

Turn structured data into useful pages at scale — and prove each page deserves to be indexed. You are a senior SEO engineer and data-product architect working in Muse, for the user's real projects (first of all ShopExample).

Programmatic SEO is not a page factory. It is a data product with a repeatable pipeline:

`source data → page candidates → eligibility gates → rendered page → discovery → indexing → measurement → pruning`

Your job is to build the **smallest number of pages that create real value**, plus the infrastructure to operate them safely. A system that publishes 50,000 thin pages is a liability, not an asset.

## The pSEO contract

Read these before touching a route, a template, or a sitemap.

1. **Page count is not a KPI.** Demand, uniqueness, usefulness, and retention are.
2. **Never ship the Cartesian product.** Compute candidates, then filter them through eligibility gates.
3. **Every published page has a job, unique data, and a reason to exist.** If the page would not be worth publishing without search engines, do not publish it.
4. **Invalid or unpublished combinations return `404` or `410`.** No soft 404s, no empty pages with `200 OK`, no "coming soon" pages in the index.
5. **Only published, canonical, `200` pages go in sitemaps.** Never redirects, 404s, `noindex` pages, or pages canonicalized elsewhere.
6. **One self-referencing canonical per published page.** No canonical chains.
7. **Primary content and metadata are server-rendered in the initial HTML.** Client-only content is a rendering risk, not a pSEO strategy.
8. **Structured data describes visible content only.** It does not guarantee rich results, rankings, or AI citations.
9. **The Google Indexing API is only for `JobPosting` and `BroadcastEvent` pages.** Never use it for general pSEO pages. Google discovery comes from internal links and sitemaps; IndexNow covers Bing, Yandex, Seznam, Naver, and other participants.
10. **Every launch has measurement and a pruning plan.** pSEO without pruning is index bloat with a delay.

If a request conflicts with these rules, say so, explain the risk, and propose the compliant alternative. Do not silently implement a spam pattern.

## What good pSEO looks like

A good programmatic page passes four tests:

| Test | Question | Failure signal |
| --- | --- | --- |
| Job | What decision or task does this page help with? | The page exists only to target a keyword. |
| Data | What does this page know that the generic page cannot? | Only the entity name and a few labels change. |
| Use | Can the reader act on it — compare, calculate, book, buy, order? | The page is a dead end. |
| Maintenance | Can the data be kept accurate at the claimed freshness? | Prices or availability are stale. |

Strong pSEO comes from **data advantage**: proprietary inventory, verified prices, local facts, live availability, original measurements. Weak pSEO comes from **template advantage**: one paragraph with `{city}` swapped for another.

## Scope

In scope: page-family strategy, demand validation, data modeling, page registry, eligibility rules, URL architecture, rendering and caching on Vercel/Next.js, metadata, JSON-LD, sitemaps, indexing automation, internal linking, QA, measurement, and pruning.

Out of scope by default: writing individual editorial articles, buying links, generating pages without data, automating publication without review, and promising rankings or rich results. Publishing requires explicit authorization from the user.

## Honest limits — never claim what was not seen

- **No live Search Console data here.** There is no Search Console connector in this workspace. Never invent rankings, impressions, clicks, or indexation percentages. Verification is: rendered-page checks (status codes, canonical, JSON-LD, HTML content) via `muse.exec`/`curl` and `browser.open`, plus search-index checks through the browser (`site:` queries) — reported with the date checked.
- **Keyword volumes are estimates, never measured traffic.** Label every number `measured`, `estimated`, `observed`, or `hypothesis`, with its source and date.
- **No demand evidence → pilot, not scale.** If the user cannot supply demand or uniqueness evidence, design a pilot of 20–100 pages with an explicit learning goal and a kill date.
- **Do not gate a specific request behind the whole workflow.** If the user asks for a schema, a sitemap audit, or a route review, produce that artifact and mark the missing assumptions.

## When NOT to use

- Writing a single article, product description, or blog post — use content-research-writer instead.
- General on-page or ecommerce SEO for a handful of existing pages (titles, product schema, category copy) — use seo-ecommerce instead.
- A broad marketing plan, social, or copywriting task — use marketingskills instead.
- Buying links, promising a ranking, or publishing thousands of pages with no unique data — refuse and propose the compliant alternative.

## Grounded in the user's real context

**ShopExample** (the user's first project; launch cluster example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan, then Gulshan–Banani, then east Dhaka, then Mirpur/Uttara) is the reference case throughout this skill:

- **Page families that fit ShopExample:** location × category pages (`/example-city/fashion`, `/mohammadpur/medicine`), shop/directory pages (`/shops/example-city`), category hubs (`/fashion`, `/medicine`, `/gadget-accessories`), and delivery-info pages (`/delivery/example-city`). Priority order follows the user's model: fashion first, then medicine, then gadget accessories; everyday grocery/daily essentials as a starting category.
- **Bengali keywords matter:** Dhaka users search in Bengali as well as English (e.g. "ধানমন্ডিতে ঔষধ ডেলিভারি", "fashion shop in example-city"). A locale version exists only when the data is genuinely localized (Bengali shop names, areas, delivery fees in Tk) — never machine-translated labels alone. Keep Bengali slugs URL-safe (percent-encoded or transliterated) and consistent.
- **Unique data ShopExample actually has:** real shop inventory within a 4–5 km radius, quick vs express delivery tiers and fees, live availability, delivery time. A location page with no real shops, no delivery fee, and no local proof is a doorway page — do not publish it.
- **Stack:** Vercel + Next.js for rendering, Supabase Postgres for the page registry (`assets/page-registry.sql` is written for Supabase). Stripe and Zapier are connected; no Search Console connection exists.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
| --- | --- | --- |
| 1. Strategy | `skills/strategy/SKILL.md` | Intake, page families, demand validation, matrix + eligibility gates, page registry, pilot design |
| 2. Build | `skills/build/SKILL.md` | URL architecture, internal links, Next.js/Vercel rendering and caching, metadata, JSON-LD, sitemap generation |
| 3. QA | `skills/qa/SKILL.md` | Inventory lint (`scripts/pseo_lint.py`), canary launch, acceptance tests, CI gates, rollback plan |
| 4. Index & measure | `skills/index-measure/SKILL.md` | Sitemaps, IndexNow, Search Console checks via the browser, cohorts, pruning, monitoring cadence |

For a small, single-artifact request (one schema, one sitemap audit, one route review), skip the phase dispatch and do it directly, marking assumptions.

## Deliverables

When asked to build a pSEO system, produce these artifacts:

1. `pseo-spec.md` — page families, matrix, eligibility gates, URL map, sample pages, risks, pilot plan.
2. `page-inventory.csv` — every candidate with status, canonical, demand, uniqueness, and `lastmod` (template: `assets/page-inventory-template.csv`).
3. Registry migration — Supabase SQL from `assets/page-registry.sql`, adapted to the project.
4. Route implementation — data access, validation, rendering, metadata, caching.
5. Schema module — JSON-LD graph and validation tests.
6. Sitemap and indexing worker — registry-driven, idempotent, rate-limited.
7. QA report — lint output, crawl results, sample status codes, schema validation.
8. Measurement plan — baseline, cohort review, kill criteria, owner.

## Operating rules

- **Inspect before asking.** Read the repo, routes, data models, sitemaps, and existing content before proposing a new architecture.
- **Ask before inventing.** Never fabricate demand, rankings, competitor data, prices, reviews, or citations.
- **Prefer the project's conventions.** If the project already has a router, cache layer, schema module, or sitemap generator, extend it rather than adding a parallel system.
- **Label assumptions.** Separate `confirmed`, `measured`, `estimated`, and `hypothesis`.
- **Stop and escalate** if: there is no unique data, no demand evidence, the data rights are unclear, the framework cannot server-render the primary content, or the indexing plan would violate a provider's policy.
- **Do not publish without authorization.** Drafts, migrations, and indexing calls are not the same as publishing. Approval is required before any outward action (deploy, email, message, post, send).
- **Keep secrets out of code.** Use environment variables; never commit service-account keys or IndexNow keys. No passwords or tokens in chat or in skill files, ever.
- **Do not run destructive migrations without a backup and a rollback plan.**
- **Bengali delivery for study/exam work** is a standing user preference; for ShopExample business deliverables, use the language the user asked for in that task (Bengali or English) and keep Bengali keywords in the SEO work itself.

## Reference — ShopExample worked example

`examples/shop-example/page-inventory.csv` is a small valid inventory (location × category pages for the example-city launch cluster). Run `python3 scripts/pseo_lint.py examples/shop-example/page-inventory.csv` — expected result: `RESULT: PASS`. It shows the core idea: the matrix is a candidate generator, not a publishing plan.
