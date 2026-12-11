---
name: youtube-automation-research
description: "Use when the youtube-automation pipeline needs its research phase — picking what video to make next: topic research, trend and competitor scans, keyword scoring, audience fit, and a ranked topic brief with evidence for one channel. Triggers inside the pipeline only, after the user names a channel, a niche, or a topic area. Do NOT use for a single quick fact (answer with a web search directly), for a full market report with no video attached (use deep-research), for reading a competitor's ads (use competitor-ads-extractor), or for a transcript of one video (use video-transcript-downloader)."
---

# Research (youtube-automation phase 1)

Pick what to make, with evidence. Output is a ranked topic brief — never a bare idea list.

## Inputs

- Channel: name, niche, audience, language, content pillars, cadence (videos per week).
- Topic area or "what should I post next".
- Competitor channel IDs or names (optional; public data only).
- Channel history: past video topics and their results (from the learn phase, when it exists).

## Steps

1. Search the topic area with deep-research for trends, questions people ask, and recent coverage, keeping only sources read in full.
2. Scan competitors with competitor-ads-extractor and video-transcript-downloader, recording public titles, view counts, and angles — never log in, never copy.
3. Score each candidate topic on audience fit, evidence strength, freshness, and distance from the last 90 days of the channel's own topics.
4. Drop any topic that repeats a video from the last 90 days, any topic with no verifiable source, and any topic the channel has no right to cover.
5. Write the brief to `<run>/brief.md` with the ranked topics, the evidence behind each, the chosen angle, and the sources.

## Composition

- deep-research owns the multi-source trend research and adversarial verification.
- content-research-writer owns turning research into a structured brief with citations.
- competitor-ads-extractor owns the competitor ad and messaging scan.
- video-transcript-downloader owns competitor transcripts for angle analysis.
- brainstorming owns idea expansion when the brief has fewer than 3 strong topics.

## Return contract

- `brief.md`: ranked topics (1–5), each with angle, audience fit, evidence summary, and source URLs.
- `sources`: every factual claim in the brief links to a source read in full; a claim with no source is cut, not kept.
- `blocked_topics`: topics dropped, with the reason for each.
- `cadence`: the next publish date from the channel's cadence, never sooner than the channel can sustain.

## Rules that never bend

- Never invent trend data, statistics, or view counts — a number without a source is not a number.
- Never present an estimate as a measured result; label estimates as estimates.
- Never research a topic by downloading or re-uploading a competitor's video.

## Example

Input: ShopExample channel, niche "Dhaka delivery startup", audience "Dhaka online shoppers", topic area "10-minute delivery". Output: `brief.md` ranks (1) "Quick vs express: what 10 minutes really costs in example-city" (angle: quick vs express tiers; evidence: launch-cluster plan, Foodi 15-minute claim; sources: 3 URLs), (2) "Why fashion first, not grocery" (evidence: 70.3% clothing/footwear share), (3) "COD in Dhaka: why cash still wins" (evidence: 86.8% COD share). Dropped: "example-region launch" (city dropped from the plan; reason recorded).
