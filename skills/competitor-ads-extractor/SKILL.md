---
name: competitor-ads-extractor
description: "Use when the user asks to look at a competitor's ads, compare rivals' advertising, find what ad copy or angles are working in a market, or track how a competitor's messaging changes over time. Extracts and analyzes competitors' ads from public ad libraries (Facebook, LinkedIn, TikTok) to learn what messaging, problems and creative are working — for campaign inspiration and market positioning. Do NOT use for running or buying ads, for copying a competitor's ad, or for anything that needs a social-media login."
---

# Competitor Ads Extractor (Muse)

Learn from competitors' ads — what problems they highlight, who they target, and which angles they keep investing in — and turn that into inspiration for your own campaigns. Research only: it reads public ad libraries, never logs in, never copies.

## The loop

1. **Collect** — pre-flight-check each library's reachability once, then find the competitor's ads in the libraries that answer, record each ad's copy, format, CTA and first-seen date with its TRUE source label and the library URL. A blocked library yields zero records from it — fallback data is never relabelled as a library record.
2. **Analyze** — from the collected ads only: problems, value props, audiences, themes with counts, copy formulas, creative patterns.
3. **Compare** — across competitors: common patterns, differences, positioning, and the messaging gaps nobody is using.
4. **Report** — a briefing-ready report, a CSV of the ads, and a snapshot file so the next run can track change.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Collecting runs first; analysis needs its records; comparison needs all competitors' analyses; reporting is last. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Collecting | `skills/collecting/SKILL.md` | Pre-flight reachability probe, find ads in public ad libraries, record ad records with true source labels |
| 2. Analysis | `skills/analysis/SKILL.md` | Messaging, problems, audiences, themes, copy formulas, patterns |
| 3. Comparison | `skills/comparison/SKILL.md` | Common patterns, differences, positioning, messaging gaps, trends |
| 4. Reporting | `skills/reporting/SKILL.md` | Report, CSV, snapshot, recommendations as inspiration |

## Rules that never bend

- **A blocked source yields zero records.** HTTP 403/429, an empty fetch, or a bot wall means outcome `blocked` for that library: stop that source, record the evidence (status code, what was returned), and never fill the gap with other data labelled as that library's records.
- **A record's source label is the source that actually served it.** The CSV `Source` column is one of `ad-library`, `live-browser`, `social-search`, `brand-page`, `web-search`. `web-search` is press and deals coverage opened and read in full (a snippet is not a record). Fallback data keeps its own label forever — relabelling it as an Ad Library record is fabrication.
- **Public ad libraries only. No login, ever.** Facebook Ad Library, LinkedIn Ad Library and TikTok Creative Center are public — no account, no sign-in, no connected social accounts. If a source needs a login, record it as `skipped-login-needed` and move on. Never ask the user for a social login.
- **Never fabricate an ad.** Record only copy actually retrieved from a library page or search result, with the URL verbatim. If a library page does not render, say so and fall back to search — never invent ad copy to fill the gap.
- **Frequency is investment, not performance.** Ad libraries show no performance data. An ad that runs often means the advertiser keeps paying for it — say exactly that. Never call an ad "high-performing", "winning" or "successful" without performance data.
- **Date every claim.** Every ad record carries a first-seen date; every finding carries the run date. An ad from last quarter is not current.
- **Research and inspiration only.** Use insights to inform original creative. Never copy a competitor's copy, headline or design, and never present their work as yours.
- **Evidence first, verdict last.** Collecting gathers records only — no analysis. Analysis judges only the collected records. Comparison judges only the analyses. Reporting delivers.
- **Deep dives go to deep-research.** If a finding needs sourced market context beyond the ads themselves, hand that question to the deep-research skill — do not stretch this skill into general research.

## Worked examples

**Example 1 — a competitor's live ads.** Input: "What are Foodi and foodpanda advertising in Dhaka right now?" Output: the collecting phase finds both advertisers in the Facebook Ad Library plus LinkedIn and TikTok, writes a CSV with 31 rows labelled `Source: ad-library`, then analysis reports themes with counts (e.g. "Free delivery: 11 of 31 ads"), comparison finds the messaging gap (no rival mentions 10-minute delivery), and the report gives three test ideas with the evidence behind each.

**Example 2 — a blocked source.** Input: "What ads is Foodi running on Facebook?" The pre-flight probe of the Facebook Ad Library returns HTTP 403. Output: outcome `blocked` for that library, zero Facebook records, a `browser-check-foodi.md` brief written for the parent to try the live browser; the browser also fails, so the skill falls back to `social.search`, Foodi's public pages and press coverage and writes 9 rows labelled `social-search` / `brand-page` / `web-search`. The report's first line reads: "0 ads from Facebook Ad Library (blocked, HTTP 403); 9 ads from social search, brand pages and press coverage."

## Where things live

- Ad records and reports: `~/workspace/notes/competitor-ads/<competitor-slug>/` — `ads-<YYYY-MM-DD>.csv`, `analysis-<YYYY-MM-DD>.md`, `snapshot-<YYYY-MM-DD>.md`.
- The snapshot is the trend record: the next run compares against the latest snapshot in the same folder.

## Communicating with the user

Explain in plain language, in the user's language. Report how many ads were actually found and from where — never imply more coverage than the retrieval achieved. If a library was unreachable, say which one and what was tried. Recommendations are inspiration ("test this angle"), never instructions to copy.
