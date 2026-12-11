---
name: competitor-ads-collecting
description: Phase 1 of competitor-ads-extractor — find a competitor's ads in public ad libraries and record each ad's copy, format, CTA and first-seen date with its library URL. Returns raw ad records only; never analyzes or judges.
---

# Collecting (Competitor Ads Extractor, Phase 1)

Find the ads. This phase gathers records only — no analysis, no verdict. That is the later phases' job.

## Sources and tools

Public ad libraries only — no login, no account, no connected social apps:

- **Facebook Ad Library** (`facebook.com/ads/library`) — public search by advertiser name; filter by country and active status where the page allows.
- **LinkedIn Ad Library** (`linkedin.com/ad-library`) — public search by advertiser.
- **TikTok Creative Center / Ad Library** — public search by advertiser or keyword.
- `browser.search` to find library entries and press coverage of a competitor's campaigns when a library page does not render.
- `browser.open` to read library pages and ad detail pages.

## Honest limits — state them, never work around them

- Library pages are JavaScript-heavy. A text fetch may return little or nothing usable. That is a retrieval limit, not a reason to guess.
- There is no screenshot tool here. Visual/creative analysis is limited to the copy, format label and image URLs the fetched page actually exposes. Never describe a visual you did not see.
- No performance data exists in any ad library. Record reach/frequency only where the library shows it (e.g. "active since", impression ranges); never infer performance.

## Steps

0. **Probe each library once — before collecting anything.** Open each library's advertiser search URL once with `browser.open` and record the result before any ad is collected: `ok` (the page returns searchable results), `blocked` (HTTP 403/429, an empty body, a bot wall, or a login wall), or `unreachable` (network error or timeout). Pick the route per library from the probe: `ok` → collect directly (Step 2); `blocked` → do NOT retry the same fetch — go to the fallback chain (Step 3); `unreachable` → one retry, then the fallback chain. The probe result is written into the run's outcome record first, so a later reader can see why a library has zero records.
1. **Confirm the target.** Competitor name (exact advertiser name as it appears in the library), country/region, and which libraries to check. If the user gave a brand name that matches several advertisers, list the matches and use the one they confirm.
2. **Search each library.** For each library, search the advertiser name and open the advertiser's library page. Record what the page returns: number of active ads shown, and each ad's headline, body copy, CTA, format (image / video / carousel), and "active since" date where shown.
3. **Fall back in order — and keep the labels honest.** A blocked library is never retried with the same fetch, and fallback data is never presented as a library record. Work the chain in order and stop at the first route that returns real ads:
   a. **Live browser.** Write a brief file `browser-check-<competitor-slug>.md` next to the CSV, using the template in the collecting sub-skill (probe evidence, pre-filled library URL with filters, exact extraction list, return format as CSV rows labelled `live-browser`). Hand it to the parent to run `browser.browse`; resume only from the browser's returned result. Records from this route are labelled `Source: live-browser`.
   b. **`social.search`.** Search the brand's public ads and campaign discussion. Records from this route are labelled `Source: social-search`, with the search-result URL as the source URL.
   c. **The brand's own pages and public posts.** The advertiser's public page, website, and public posts. Records labelled `Source: brand-page`.
   d. **Press and deals coverage (`web-search`).** News, deals and press articles about the competitor's campaigns, opened and read in full — a search snippet is not a record. Records labelled `Source: web-search`, with the article URL verbatim as the source URL. This route covers campaign facts (dates, offer windows, voucher values) that social posts alone do not confirm.
   If all four routes fail, write NO ad rows for that library and record the outcome as `source-unavailable` with the evidence of each attempt. A snippet is not a record — open the page before citing its copy as an ad.
4. **Save the records.** Write `ads-<YYYY-MM-DD>.csv` under `~/workspace/notes/competitor-ads/<competitor-slug>/` with columns: `First seen,Headline,Body copy,CTA,Format,Active since,Source,Library,Source URL`. One row per ad, copy verbatim. `Source` is the true label — one of `ad-library`, `live-browser`, `social-search`, `brand-page`, `web-search`. `Library` names the ad library only when `Source` is `ad-library` or `live-browser`; otherwise it names the channel the record actually came from (e.g. "social search", "brand page", "press / web search"). `Source URL` is the verbatim URL that served the record — never a reconstructed library URL.

## Live-browser brief — parent-runnable template

The brief in Step 3a must be complete enough that the parent can run it without asking a question. Every brief contains all eight fields, in this order:

1. **What to do, in one line.** "Open the Facebook Ad Library for advertiser X in country Y and extract its active ads."
2. **Probe evidence that triggered this brief.** The library, the probe date and time, the exact result (e.g. "HTTP 403 on `browser.open`, 16 Nov 2026 17:45 Asia/Dhaka"), and what was returned. A brief without probe evidence is not filed.
3. **Library URL, pre-filled.** The advertiser search URL with the country and active-status filters already applied, copied verbatim from the probe attempt — never reconstructed from a domain name.
4. **Advertiser name as it appears in the library.** The exact name to search if the pre-filled URL does not load, plus the country filter and active-status filter to re-apply by hand.
5. **What to extract per ad.** Headline, body copy (verbatim), CTA, format (image / video / carousel), "active since" date, and the ad's library URL. Copy is transcribed verbatim — never paraphrased, never invented from a thumbnail.
6. **Return format.** CSV rows with the same nine columns as `ads-<YYYY-MM-DD>.csv`, `Source` = `live-browser`, `Library` = the library name, `Source URL` = the verbatim ad URL. Plus one line per library: outcome (`ok` / `no-results` / `blocked` / `unreachable`) with the evidence. If the library still blocks in the live browser, return zero rows and the blocking evidence — never substitute search results for library rows.
7. **Do-not list.** Do not log in (the library is public; a login wall means outcome `blocked`, stop). Do not relabel fallback data as library records. Do not describe a visual you did not see.
8. **Freshness.** The run date and the campaign window it covers (e.g. "Daraz 11.11, Flat 50% days 11 / 17 / 24 Nov 2026 — check the 17 Nov creative and its time window"). A brief older than the campaign window it names is stale: re-probe before running it.

The brief is filed next to the CSV as `browser-check-<competitor-slug>.md`, and the report's first line states whether the live-browser pass has run yet. Until it runs, the report says "live-browser pass not yet run", never implies it did.

## Source outcomes — record every one

For each library, record exactly one outcome: `ok`, `no-results` (checked, nothing matched), `partial` (page rendered but some ads unreadable), `blocked` (the library answered with HTTP 403/429, an empty fetch, or a bot wall — zero records from this source, by rule), `unreachable`, `timeout`, `source-unavailable` (every fallback route failed — zero records), `not-checked` (you did not try it), or `skipped-login-needed` (needs a login — stop, do not work around it). Never silently skip a library — a missing outcome is a hidden gap.

## Evidence rules

- Every ad record needs: verbatim copy, format, first-seen date, the true `Source` label, and the source URL verbatim from the tool result — never guess or reconstruct a URL.
- A 403/429/empty response is evidence of a blocked source, not an ad. Record the status code and what was returned, then stop that source.
- A snippet is not a record — open the page before citing its copy as an ad.
- Duplicates (same ad across libraries) get one row per library, marked as the same ad.

## Output contract

Return: the CSV path + ad count per library + ad count per true Source label + per-library outcomes (including the pre-flight probe result) + any limits hit (e.g. "Facebook library blocked, HTTP 403, fell back to social search: 9 records labelled social-search"). No analysis, no themes, no recommendations.
