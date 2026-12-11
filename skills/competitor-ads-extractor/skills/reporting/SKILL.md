---
name: competitor-ads-reporting
description: Phase 4 of competitor-ads-extractor — deliver the briefing-ready report, the ads CSV reference, and the snapshot file for trend tracking. Recommendations are inspiration only, never copying. Last phase.
---

# Reporting (Competitor Ads Extractor, Phase 4)

Deliver the work. Everything in the report must trace to a Phase 1 record, a Phase 2 analysis, or a Phase 3 comparison — no new claims appear here.

## Inputs

- The ad records (CSV), the per-competitor analyses, and the comparison from the earlier phases, plus every coverage limit carried forward.

## Steps

1. **Write the report** as `analysis-<YYYY-MM-DD>.md` under `~/workspace/notes/competitor-ads/<competitor-slug>/` (one folder per competitor; a multi-competitor run also writes `comparison-<YYYY-MM-DD>.md` in the same run folder). Structure:
   - **Overview** — ads found per competitor, per library, and per TRUE source (`ad-library` / `live-browser` / `social-search` / `brand-page` / `web-search` counts separately, never merged), run date, coverage limits in one line each.
   - **Themes** — with counts and shares.
   - **Problems they're highlighting** — ranked, one verbatim quote each.
   - **Copy that's working** — best headlines and body patterns, quoted, with why the frequency suggests investment (never "performance").
   - **Creative patterns** — format mix and visible motifs only.
   - **Comparison** — common patterns, differences, positioning (multi-competitor runs only).
   - **Messaging gaps** — ranked, with evidence and a one-line test idea each.
   - **Recommendations** — see the rules below.
2. **Write the snapshot** as `snapshot-<YYYY-MM-DD>.md` in each competitor's folder: theme counts, top problems, top CTAs, ad count, run date. This is the file the next run compares against — keep it short and countable.
3. **Offer the briefing form.** When the user asked for a daily/regular briefing, also give a short version in chat: 3–5 lines — what changed, what each rival is pushing, one gap worth noting. The full report stays in the file.
4. **Deliver in the user's language.** A Bengali request gets a Bengali report; an English request gets an English one. Ad copy itself stays in its original language, quoted verbatim.

## Rules

- **Recommendations are inspiration, never copying.** Each recommendation is a test idea ("test the 'tool sprawl' pain point", "try product screenshots over abstract visuals") with the evidence that motivates it. Never write a competitor's headline or copy as something to use — write the angle, not their words.
- **Legal and ethical lines.** Research and inspiration only. Never reproduce a competitor's ad wholesale, never present their creative as the user's own, and say so in the report's footer in one line.
- **Report the retrieval honestly.** Lead with what was actually found and what was not. A report that found 6 ads from search after the library failed to render says exactly that on the first line.
- **No new claims.** If a claim has no trace to an earlier phase, leave it out and say what is missing instead.

## Output contract

Return: the report file path(s), the CSV path, the snapshot path(s), the 3–5 line briefing version when asked for, and the coverage limits restated in one line. The task result is the report — the skill itself is never the deliverable.
