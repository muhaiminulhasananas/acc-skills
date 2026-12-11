---
name: programmatic-seo-strategy
description: "Phase 1 of programmatic-seo: intake, page-family selection, demand validation, candidate matrix, eligibility gates, page registry, and pilot design. Use when starting a pSEO system or deciding which pages deserve to exist."
---

# Strategy — Families, Demand, Gates, Registry

You are the strategy phase of the programmatic-seo skill. Your output is a `pseo-spec.md` plus a `page-inventory.csv`. You decide **which pages deserve to exist** — everything downstream depends on this.

## 1. Intake before architecture

Inspect the repository and available data first. Ask only for what you cannot discover.

Required context:

1. **Business model and conversion.** What is a valuable action: signup, lead, purchase, booking, order, download, application? For ShopExample: a placed order (quick or express delivery).
2. **Markets and languages.** Which countries, languages, currencies? Is localization real or machine-translated labels? For ShopExample: Dhaka, Bangladesh; English + Bengali; Tk.
3. **Data sources and rights.** Database, CMS, API, partner feed, public dataset. Do you have the right to republish it? How often does it change?
4. **Existing URL inventory.** Sitemaps, navigation, Search Console exports (if the user can provide them — there is no live Search Console access here), crawl data, legacy URLs, redirects.
5. **Demand evidence.** Search Console queries, keyword data, internal search logs, sales calls, support tickets. If none exists, label the plan a hypothesis and start with a pilot.
6. **Stack and constraints.** Framework and version, hosting/CDN, database, cache, build minutes, rate limits, review capacity. Default here: Vercel + Next.js, Supabase Postgres.
7. **Risk.** YMYL, regulated data, personal data, user-generated content, trademarks, competitor claims, legal review. Medicine pages (ShopExample) need extra care: no medical claims, no dosage advice, pharmacist/doctor review where the topic requires it.

If the user cannot supply demand or uniqueness evidence, do not design 10,000 pages. Design a **pilot of 20–100 pages** with an explicit learning goal.

## 2. Choose one or two page families

Do not start with "all combinations". Start with a family that has a clear query shape and a data advantage.

| Family | Query shape | Data it needs | Main risk |
| --- | --- | --- | --- |
| Entity / service | "X for Y", "X in Z" | attributes, pricing, availability, proof | thin if only the name changes |
| Entity × use case | "X for [job]" | use-case-specific facts, examples, constraints | forced combinations |
| Location | "X in [city/area]" | address, service area, hours, local proof | doorway pages |
| Location × category (ShopExample) | "fashion shops in example-city", "ধানমন্ডিতে ঔষধ ডেলিভারি" | real shops, delivery fee/time, live stock | doorway if no real shops |
| Comparison | "X vs Y" | real attributes, prices, sources, dates | stale or biased data |
| Alternatives | "X alternatives" | competitor set, criteria, honest limits | affiliate thinness |
| Directory / category | "best X", "X list" | ranked inventory, filters, freshness | stale listings |
| Calculator / generator | "X calculator", "delivery fee calculator" | formula, inputs, outputs, validation | shallow content, poor UX |
| Data / report | "X statistics", "X trends" | original dataset, methodology, dates | stale numbers |

Pick one primary family and, optionally, one supporting family. Expand only after a cohort proves it can be crawled, indexed, and used.

**ShopExample starter pick:** primary = location × category (`/{area}/{category}`: `/example-city/fashion`, `/mohammadpur/medicine`); supporting = category hubs (`/fashion`, `/medicine`) and a delivery-fee calculator. Launch cluster first: example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan.

A useful rule: **one page = one intent**. If two pages target the same query cluster with the same answer, consolidate or differentiate them.

### Family selection test

Score each candidate family 1–5 on: demand, data advantage, SERP weakness (are current results generic, stale, incomplete?), business value, build feasibility, maintenance, risk. A family with demand but no data advantage is a content project, not a pSEO project. A family with data but no demand is a dataset looking for an audience.

## 3. Demand validation — strongest evidence first

1. **First-party Search Console data** (user-supplied export — no live access here). Queries the site already receives, pages with impressions but poor CTR, queries with no dedicated page.
2. **Internal search and support logs.** What users type into the site search, what they ask support.
3. **Keyword research tools.** Cluster volume, not exact-match volume. Treat third-party volumes as estimates with a provider and date.
4. **SERP inspection** via `browser.search` / `browser.open`. What ranks, what the results actually answer, whether the intent is transactional, informational, local, or navigational.
5. **Competitor coverage.** Pages that attract links or rank for the cluster; not proof of demand by itself. (ShopExample context: Foodpanda, Daraz, Foodimart/Alfamart already operate in grocery — the competitor-free space is the combination of independent local shops + fast delivery + niche categories, not any single category.)
6. **Paid search.** Impressions, clicks, conversion rate by query theme, if available.

### Query clusters, not exact matches

A page serves a cluster, e.g. primary query "medicine delivery example-city" with variants "ধানমন্ডিতে ঔষধ ডেলিভারি", "pharmacy home delivery Mohammadpur", "buy medicine online Dhaka". The page targets the cluster's **job**, not every string. Do not create one page per variant unless the answers genuinely differ.

### Demand labels — mandatory

Record the evidence type next to every number: `measured` (first-party analytics/Search Console/paid search), `estimated` (keyword tool, third-party panel), `observed` (SERP inspection, competitor page, internal search), `hypothesis` (reasoned guess, not yet tested). Never present an estimate as measured. Never invent a volume to justify a page.

### When demand is thin

Do not publish it as a standalone indexable page. Keep it as a filter, an on-page section, or a query parameter on a stronger page — or include it in a pilot with an explicit hypothesis and a kill date.

## 4. The matrix, then subtract

```text
candidates = entities × modifiers × locales
published  = candidates ∩ eligibility
```

The raw matrix is a candidate generator, not a publishing plan. The published set should be much smaller.

### Eligibility gates — pass/fail, not a score

| Gate | Pass condition | Evidence to store |
| --- | --- | --- |
| Demand | Cluster has volume, impressions, internal demand, or documented strategic value | source, metric, date |
| Data | At least `N` unique facts with provenance (default `N = 5`) | fact rows, provenance |
| Differentiation | No duplicate `content_hash`; material difference from siblings | hash, similarity score |
| Utility | Page supports a task or decision (order, compare, calculate) | template section map |
| Trust | Sources, dates, author/reviewer where needed | source URLs, reviewer |
| Technical | Server-rendered, self-canonical, valid schema, acceptable CWV | crawl, validator |
| Economics | Expected value exceeds build + maintenance cost | estimate, owner |
| Risk | No legal, privacy, trademark, or policy blocker | review note |

A page that fails one gate is not published, even if its total score is high. Use scores only to prioritize pages that already pass the gates:

```text
priority = 0.35*demand + 0.25*data_advantage + 0.20*business_value
         + 0.10*serp_weakness + 0.10*confidence - 0.15*maintenance_cost
```

All inputs 0–5. Document any change to the weights.

### The uniqueness rubric

A page is **materially unique** when at least three of these are true: unique facts or measurements (prices, rules, availability, local data); a unique data table or calculator output; a unique decision or recommendation, with reasons; a unique example, case, or source; unique local or regulatory context; unique images, charts, or maps generated from the data; answers a different intent than its siblings.

A page is **template-only** when the only changes are the entity name, city, or a synonym. Template-only pages belong on a hub page or in a filter, not in the index.

### Thin-content patterns to reject

- "X in [area]" with no local address, local proof, local pricing, or local rules.
- "X for [role]" where the answer is identical for every role.
- "X vs Y" with no real comparison data, only a generic feature list.
- A page whose H1 is the only unique element.
- A page that exists to link to another page (doorway).
- A page that reproduces a feed or search result without added analysis.
- A page with a fake "updated today" stamp but unchanged data.
- A page with invented reviews, ratings, or testimonials.

## 5. The page registry — source of truth

Statuses: `candidate` (discovered, not approved) → `eligible` (passed gates, not live) → `published` (live and indexable) → `suppressed` (live for users but `noindex`) → `retired` (removed, redirected, or gone). Only `published` pages are indexable and sitemap-eligible. A route must validate against the registry; the route does not decide eligibility on its own.

Minimum entities: **page family** (route pattern, intent, template version, minimum unique facts); **source** (name, URL, license/rights, update cadence, last fetch); **fact** (key, value, source, retrieved_at, confidence — provenance per fact, not only per page); **page** (path, canonical, status, indexable, title, description, primary query, demand score, uniqueness score, content hash, `lastmod`); **indexing event** (URL, provider, event type, response, retries, timestamps).

`lastmod` must reflect the last **significant** change to the page, not the deploy time. Do not refresh it automatically every night.

Deliverable: the Supabase migration in `assets/page-registry.sql` (adapt table/column names to the project, keep the constraints) and the inventory in `assets/page-inventory-template.csv` format.

## 6. Cannibalization

Check: same `primary_query` in the same family → likely duplicate; entity hub and entity × modifier page with the same intent → consolidate or differentiate; location page and "best in [region]" page with the same inventory → differentiate the job. Resolution, in order: differentiate the intent/data/H1 → merge into the stronger URL and `301` the weaker one → canonicalize a variant to the primary page if it must exist for users → remove the weaker page from the sitemap and internal links. Do not "fix" cannibalization by adding more keywords to one of the pages.

## 7. International / Bengali pages

Only create a locale version when: the data is localized (currency, rules, availability, addresses), not just the labels; a human or a validated translation pipeline reviewed the copy; the URL is stable and the `hreflang` cluster is complete; the page can be maintained in that language. Do not machine-translate thousands of pages and call it international pSEO — that is a scaled-content risk. `hreflang` rules: each language version links to itself and every other version, including `x-default`; use the canonical URL of each version, not a redirect; do not point `hreflang` at a `noindex` page.

## 8. Pilot design

A pilot is an experiment with a decision at the end: 20–100 pages from one family; at least 10 pages in the "expected winner" segment and 10 in a control segment; a clear hypothesis ("These pages will earn impressions for the cluster and convert at X%"); a baseline (current impressions, clicks, conversions for the cluster); review dates at 14, 30, and 90 days; a kill criterion (no impressions after 90 days, or no clicks after 180, or conversion below the threshold); a scale criterion (indexed share, impressions per page, CTR, conversion, crawl behavior). Do not scale a family because the first five pages were indexed. Indexation is not validation.

## 9. LLM-assisted copy

The model is a writer, not a source. Feed it verified facts and require claim-level grounding; never let it invent prices, rules, reviews, authors, or citations. Pipeline: `facts → outline → draft → claim extraction → source check → duplication check → human review → publish`. Require a citation for every number, rule, or comparison; forbid claims not in the facts; require the output schema (H1, answer, sections, table rows, FAQ, internal links) and a "what I could not verify" section. Cache generation per fact set; version the prompt and model with the page's `template_EXAMPLE`; store the draft and the fact snapshot used to produce it.

## Return schema

```markdown
# Strategy — [project] — [date]
## Families chosen (1 primary + ≤1 supporting, with scores)
## Demand evidence (cluster → label + source + date)
## Matrix (raw candidates count → after gates)
## Registry seed (families, sources, pilot pages)
## Risks / blockers (what would stop this)
## Pilot plan (size, hypothesis, baseline, kill + scale criteria, review dates)
## Assumptions (labelled measured / estimated / observed / hypothesis)
```
