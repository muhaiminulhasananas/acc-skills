---
name: claude-youtube-audit
description: Phase 1 of claude-youtube — run a full channel health audit across SEO, performance, content strategy, and monetization, and interpret supplied analytics into a funnel diagnosis with a prioritized fix list.
---

# Audit (Claude YouTube, Phase 1)

Audit the channel as it is, not as the creator wishes it were. Every score cites a benchmark from `references/benchmarks.md`. Every channel number cites the supplied data or a public source read in full. A number with neither source is written `[data unavailable]`.

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| Channel URL or @handle | Yes | Public channel address |
| Channel niche | Yes | Specific content category |
| Channel size tier | Yes | New (<1K), Growing (1K–10K), Established (10K–100K), Authority (100K+) |
| Primary goal | Yes | Growth, monetization, authority, or engagement |
| Analytics data | For a live channel: yes | Studio screenshots, CSV export, or described metrics for the last 28 days |
| Last 20 video titles + public stats | For a live channel: yes | Titles, views, publish dates from the public channel page |

A concept channel with no videos yet is a valid input: the audit becomes a pre-launch scorecard, every channel metric is `[data unavailable]`, and the output lists the exact data to supply after the first 5 videos.

## References to load

- `references/benchmarks.md` — CTR, AVD, RPM, and health thresholds with sources
- `references/growth-playbook.md` — algorithm signals, SEO rules, retention patterns
- `references/channel-types.md` — the channel's type row for niche-specific benchmarks

## Steps

1. **Collect the data.** Read the supplied analytics first. Then read the public channel page for the last 20 videos (titles, views, dates). Record the source and date for every number. When a metric is missing from both sources, mark it `[data unavailable]` and name the exact input that unblocks it.
2. **Detect the channel type.** Classify the channel from `references/channel-types.md`. Record the type and the secondary type when two fit.
3. **Score Technical SEO (A–F).** Check the last 20 videos: title keyword placement (keyword in first 40 characters), title length (60–100 characters), description structure (keyword in first 25 words, timestamps present), tag relevance, chapter presence (minimum 3, starting 0:00), hashtag count (3–5, never above 15). List the top 5 quick metadata fixes.
4. **Score Performance (A–F).** Build the funnel: impressions → CTR → views → average view duration. Compare CTR against the niche benchmark in `references/benchmarks.md` and AVD against the 40% threshold. Name exactly one primary funnel leak with the evidence for it.
5. **Classify retention patterns.** When retention data is supplied, match each video's curve to one pattern from `references/growth-playbook.md`: cliff (hook failure in first 30 seconds), valley (pacing issue at a specific point), bump (rewatch segment), suspension bridge (strong open and close, dip in middle), sawtooth (repeated engagement spikes), steady decline (normal). Give the timestamp where each issue occurs when the data shows it.
6. **Score Content Strategy (A–F).** Check the last 30–60 days: upload cadence against the tier recommendation, niche consistency against topic drift, series vs standalone ratio, playlist completeness, evergreen vs trending balance, format mix (long-form, Shorts, live).
7. **Score Monetization (A–F).** Determine the YPP tier from `references/policy.md` (none, expanded 500 subs, full 1,000 subs). Count active revenue streams out of 7. Compare RPM against the niche benchmark. Name the top 2 untapped streams. Run `scripts/revenue_estimate.py` for the revenue estimate and paste its output verbatim with the `[estimate]` label it carries.
8. **Check traffic source health.** Calculate the share of Browse, Search, Suggested, External, and Shorts feed. Flag over-reliance on one source above 60%. A single source above 80% is a critical finding.
9. **Synthesize.** Merge the four scores into the output template below. Resolve conflicting recommendations by prioritizing impact on the stated primary goal. Rank every fix by impact (high/medium/low) crossed with effort (quick win/moderate/heavy lift). The 30-day plan puts high-impact quick wins first.
10. **Run the quality gates.** Every letter grade cites a specific benchmark. The executive summary is exactly 3 sentences. Every 30-day action is specific and measurable. Projections are labelled `[projection]` and conservative. No two recommendations contradict each other.

## Output template

```markdown
## Channel Audit: [Channel name / @handle]

**Niche**: [niche] | **Type**: [channel type] | **Tier**: [size tier] | **Goal**: [goal]
**Data sources**: [supplied Studio data / public channel page + date read / none — pre-launch]
**Missing data**: [what is unavailable and the exact input that unblocks it]

## Executive Summary
[Exactly 3 sentences. Sentence 1: current position and strongest asset. Sentence 2: the single biggest bottleneck. Sentence 3: the highest-leverage change available now.]

## Score Card
| Dimension | Score | Rationale |
|-----------|-------|-----------|
| Technical SEO | [A-F] | [One line, benchmark cited] |
| Performance | [A-F] | [One line, benchmark cited] |
| Content Strategy | [A-F] | [One line, benchmark cited] |
| Monetization | [A-F] | [One line, benchmark cited] |
| **Overall** | **[A-F]** | **[Weighted average explanation]** |

## Funnel Diagnosis
| Stage | Value | Benchmark | Status |
|-------|-------|-----------|--------|
| Impressions | [N or data unavailable] | — | [Trend] |
| CTR | [X% or data unavailable] | [Niche avg Y%] | [Above/Below/At] |
| Views | [N] | — | [Trend] |
| Avg % viewed | [X% or data unavailable] | [40% threshold] | [Above/Below] |
**Primary funnel leak**: [stage + evidence]

## Retention Patterns
| Video | Pattern | Key moment | Fix |
|-------|---------|------------|-----|
| "[Title]" | [Cliff/Valley/Bump/Bridge/Sawtooth/Steady decline] | [Timestamp or data unavailable] | [Specific action] |

## Traffic Source Health
| Source | Share | Health signal |
|--------|-------|---------------|
| Browse / Search / Suggested / External / Shorts | [X% or data unavailable] | [Algorithm actively recommending / not recommending / over-reliant] |

## Top 3 Critical Fixes
### 1. [Fix title] — Impact: [High/Critical]
- **Problem**: [specific issue with data point]
- **Benchmark gap**: [current metric] vs [benchmark + source]
- **Action**: [exact steps]
- **Expected result**: [projected improvement with timeframe, labelled projection]

## 30-Day Action Plan
### Week 1: Quick Wins — [3 specific actions with measurable outcomes]
### Week 2: Foundation Fixes — [2 actions]
### Week 3: Optimization — [2 actions]
### Week 4: Measurement & Adjustment — [1 action + review metrics and adjust]

## 90-Day Growth Projection [projection]
| Metric | Current | 30-day target | 60-day target | 90-day target |
|--------|---------|---------------|---------------|---------------|
| Monthly views / Subscribers / Avg CTR / Avg % viewed / Est. monthly revenue | [X or data unavailable] | [Y] | [Z] | [W] |
*Projections assume consistent implementation of the action plan and [X uploads/week] cadence.*

## Next Steps
[The logical next phase: strategy for a positioning problem, research for a gap problem, package for an SEO problem — with the reason.]
```

## Return contract

Return to the coordinator: the filled output template above, the list of `[data unavailable]` items with their unblock inputs, and the single highest-leverage fix in one sentence. Never return a score without its benchmark citation.

## Quality criteria

- Every letter grade cites a specific benchmark from `references/benchmarks.md`.
- The executive summary is exactly 3 sentences.
- All 30-day actions are specific and measurable.
- Growth projections are conservative and labelled `[projection]`.
- The top 3 fixes are ranked strictly by impact, not by ease.
- Channel size tier shapes every benchmark comparison; a 5K channel is never judged against 500K benchmarks.
- When data is unavailable or estimated, it is marked `[data unavailable]` or `[estimate]` in the output, never silently filled in.
