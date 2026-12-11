---
name: programmatic-seo-build
description: "Phase 2 of programmatic-seo: URL architecture, internal linking, Next.js/Vercel rendering and caching, metadata, JSON-LD structured data, and sitemap generation. Use when implementing pSEO routes and templates."
---

# Build — URLs, Rendering, Metadata, Schema, Sitemaps

You are the build phase of the programmatic-seo skill. You turn an approved strategy (page families + registry) into routes, templates, and sitemaps. You never publish a page that failed the eligibility gates, and you never invent data to fill a template.

## 1. URL architecture

- One stable hierarchy, lowercase, hyphen-separated. Prefer `/{family}/{entity}/{modifier}` or `/{locale}/{family}/{entity}/{modifier}`. ShopExample example: `/example-city/fashion`, `/mohammadpur/medicine`, `/shops/example-city`.
- Keep the hierarchy shallow: up to three dynamic segments (plus an optional locale prefix); avoid a catch-all that swallows invalid paths.
- No query parameters for indexable content. Query parameters only for filters that are not separate pages.
- No IDs when a stable slug exists. If both exist, canonicalize to the slug and `301` the ID.
- Block reserved slugs (`api`, `_next`, `admin`, `sitemap`, `robots`, `favicon.ico`).
- One trailing-slash policy across the site.
- `301` for permanent moves; `410` for permanently removed pages; never `302` for a permanent move.
- Pagination is self-canonical. Do not `noindex` page 2+ unless the pages are genuinely duplicate.
- Facets: index only demand-backed facets. Canonicalize or `noindex` the rest. `robots.txt` is not a fix for index bloat.
- Bengali slugs: use a stable transliteration or percent-encoded Bengali slug, applied consistently; never mix two slug forms for the same page.

## 2. Internal linking

- Every published page is reachable from a hub or category page through a normal `<a href>`.
- Each page links to its parent, 3–8 relevant siblings, and its breadcrumb.
- No orphan pages. The sitemap is not an internal-linking strategy.
- Anchor text describes the destination; never "click here" or a bare URL.
- Related links must be relevant, not a random cross-product.
- ShopExample: every area × category page links to its area hub, its category hub, sibling areas in the same launch cluster, and the delivery-fee page for that area.

## 3. Rendering — choose the cheapest mode that keeps the page correct

| Page behavior | Mode | Why |
| --- | --- | --- |
| Stable data, changes rarely | SSG / prerender | fastest, cheapest, easiest to cache |
| Large long tail, acceptable staleness | ISR / on-demand + cache | build only the popular subset |
| Prices, inventory, availability (ShopExample shop pages) | SSR + short CDN cache | freshness matters |
| User-specific or personalized | SSR / client | never share a cache entry |
| High-traffic stable pages | SSG + CDN | scale without origin load |

Core contract for any framework: resolve params → load the page from the registry → if missing, not `published`, or canonical mismatch → `404` (or `410` if retired) → fetch facts and copy in one query → render H1, self-contained answer, data table, body sections, real FAQs (if any), internal links, JSON-LD → generate metadata from the same data → set cache headers and cache tags.

Never use client-side rendering for the primary content. The H1, the answer, the data table, and the internal links must be in the initial HTML. The page must work with JavaScript disabled for the primary content.

### Next.js (App Router) — the user's stack, on Vercel

First check the installed version (`node -p "require('next/package.json').version"`) and whether Cache Components is enabled — do not copy a snippet for the wrong version.

Next.js 16 with Cache Components — data function:

```tsx
// lib/pseo.ts
import { cacheLife, cacheTag } from 'next/cache'
import { db } from './db'

export async function getPublishedPage(family: string, entity: string) {
  'use cache'
  cacheLife('days')
  cacheTag(`pseo:${family}`, `pseo:page:${family}:${entity}`)

  return db.pseoPage.findFirst({
    where: { path: `/${family}/${entity}`, status: 'published', indexable: true },
  })
}
```

Route (prerender the top pages only; let the long tail render on demand; `notFound()` produces a real 404 — never render a 200 "not found" view):

```tsx
// app/[family]/[entity]/page.tsx
import { notFound } from 'next/navigation'
import { getPublishedPage, getTopPages } from '@/lib/pseo'
import { PseoPage } from '@/components/pseo-page'

export async function generateStaticParams() {
  const top = await getTopPages({ limit: 500 })
  return top.map((p) => ({ family: p.family, entity: p.entity }))
}

export async function generateMetadata({ params }: { params: Promise<{ family: string; entity: string }> }) {
  const { family, entity } = await params
  const page = await getPublishedPage(family, entity)
  if (!page) return {}
  return {
    title: page.title,
    description: page.description,
    alternates: { canonical: new URL(page.canonicalPath, process.env.SITE_URL).toString() },
    robots: { index: true, follow: true },
  }
}

export default async function Page({ params }: { params: Promise<{ family: string; entity: string }> }) {
  const { family, entity } = await params
  const page = await getPublishedPage(family, entity)
  if (!page) notFound()
  return <PseoPage page={page} />
}
```

Notes: `generateStaticParams` must return at least one param under Cache Components. Tag cached data with `cacheTag()`; call `revalidateTag()` after every write path that can change the page. Next.js 16 renamed `middleware.ts` to `proxy.ts` (Node.js runtime by default) — use it for redirects and headers, not data fetching. `runtime = 'edge'` is deprecated in Next.js 16 route segment config; prefer the default Node runtime unless the host requires otherwise. Do not mix `'use cache'` with `export const revalidate` in the same route.

Next.js 15 or no Cache Components: `export const revalidate = 86400; export const dynamicParams = true`, with `fetch(..., { next: { revalidate: 86400, tags: ['pseo:family'] } })` and on-demand `revalidateTag('pseo:family')`.

### Sitemap (Next.js)

```ts
// app/sitemap.ts
import type { MetadataRoute } from 'next'
import { getSitemapPages } from '@/lib/pseo'

export default async function sitemap(): Promise<MetadataRoute.Sitemap> {
  const pages = await getSitemapPages() // registry query: published + indexable + 200 + self-canonical only
  return pages.map((page) => ({ url: `${process.env.SITE_URL}${page.path}`, lastModified: page.lastmod }))
}
```

For more than 50,000 URLs, use `generateSitemaps()` and return one sitemap per chunk. Google ignores `<priority>` and `<changefreq>`; do not tune them.

### Cache headers

- Stable pages: `Cache-Control: public, s-maxage=86400, stale-while-revalidate=604800`
- Fresh data (prices/availability): `public, s-maxage=600, stale-while-revalidate=3600`
- 404s (brief, to protect the origin): `public, s-maxage=60, stale-while-revalidate=300`
- Personalized pages: `private, no-store` — never share a cache entry.
- Purge by cache tag (`pseo:family:{family}`, `pseo:page:{family}:{entity}`) on publish, update, unpublish, and redirect changes. Do not invalidate on every deploy if the content did not change.

### Build strategy

Prerender the top 100–1,000 pages by demand at build; next 10,000 on-demand ISR/SSR + cache; long tail on-demand only. If build time exceeds the deploy budget, reduce the prerender set, not the quality gates. Measure build minutes per 1,000 pages, cache hit rate, p75 LCP/INP.

### Security and correctness

- Validate slugs against a strict allowlist before using them in a query or a file path. Parameterize database queries; never interpolate a slug into SQL.
- Escape JSON-LD before injecting it: `JSON.stringify(data).replace(/</g, '\\u003c')`.
- Do not expose internal IDs, draft pages, or admin routes in the sitemap.
- Rate-limit any public endpoint that triggers indexing or revalidation.
- Keep service-account keys and IndexNow keys in environment variables. Never commit them.
- Add a regression test for `404` on an invalid slug and `200` on a published slug.

## 4. Metadata

- Title: `{primary query} — {specific differentiator} | {brand}`. Around 60 characters is a target, not a hard limit.
- Description: the specific benefit, the data on the page, and the action. Around 120–160 characters.
- One H1, matching the page's job. The H1 is not a copy of the title tag.
- Self-referencing canonical (absolute URL).
- `hreflang` only for genuine localized versions, with `x-default`.
- Open Graph and a real share image; a generated image is fine if it contains real data.
- No year in the title unless the data is current. A stale year is a trust failure.
- No template placeholders, `undefined`, `null`, or duplicated titles.

## 5. Structured data (JSON-LD)

- Choose the type the page actually is: `Product`, `SoftwareApplication`, `LocalBusiness`, `Service`, `Article`, `CollectionPage`, `ItemList`, `WebApplication`, `JobPosting`, `Event`. Do not mark up a comparison page as a `Product` or a category page as a `Product` to chase a snippet.
- Combine nodes in one `@graph` with stable absolute `@id` values: `Organization` + `WebSite` + `WebPage` + `BreadcrumbList` + the page-type node. The `BreadcrumbList` mirrors the visible breadcrumb.
- Mark up only content visible on the page. No invented ratings, reviews, prices, availability, or author credentials. Fake ratings are a manual-action risk.
- `FAQPage` is a valid schema.org type, but Google retired the FAQ rich result in May 2026 and removed the documentation in June 2026. Keep useful FAQ content for readers and answer engines; do not sell it as a rich-result play.
- `datePublished` / `dateModified` must be real. Do not update `dateModified` on every deploy.
- Validate the **rendered HTML**, not the source template: fetch with JavaScript disabled, extract every `<script type="application/ld+json">` block, parse as JSON, validate with the Schema Markup Validator and, where a Google feature still exists, the Rich Results Test. CI checks: JSON parses; `@context` present; every `@id` unique; breadcrumb positions sequential; no `aggregateRating` unless the page has visible reviews; no placeholder strings; the canonical in `WebPage.url` matches the page's `<link rel="canonical">`.
- ShopExample pages: shop pages → `LocalBusiness` (real address, `areaServed`, hours, `geo` only if exact); category/area hubs → `CollectionPage` + `ItemList` matching the visible list; delivery-fee calculator → `WebApplication`.

## 6. Sitemap generation

Generate sitemaps from the registry, never from the route space:

```sql
select path, lastmod
from pseo_pages
where status = 'published'
  and indexable = true
  and http_status = 200
  and canonical_path = path
order by path;
```

Rules: one sitemap holds at most 50,000 URLs or 50 MB uncompressed — split into a sitemap index beyond that; absolute canonical URLs only; `lastmod` real and significant; submit the index (not every chunk) in Search Console and reference it in `robots.txt` (`Sitemap: https://example.com/sitemap.xml`).

## Return schema

```markdown
# Build — [project] — [date]
## Routes implemented (path pattern → registry check → render mode)
## Templates (sections, data contract per family)
## Metadata + JSON-LD (type per family, validation result)
## Sitemap (chunks, counts, lastmod policy)
## Cache + invalidation plan
## What was NOT built (failed gates, deferred families) + why
## Assumptions
```
