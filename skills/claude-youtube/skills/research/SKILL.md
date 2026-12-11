---
name: claude-youtube-research
description: Phase 2 of claude-youtube — research up to 3 competitor channels from public sources, build the content gap map, and generate 10 ranked, data-grounded video ideas with hook angles and thumbnail concepts.
---

# Research (Claude YouTube, Phase 2)

Find what competitors have validated with their audience and left open — then turn the gaps into ideas the user can own. All competitor data comes from public pages and search results read in full. No logged-in session, no credentials, no downloaded video.

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| Competitor channels (max 3) | Yes | Channel names or URLs in the same or adjacent niche |
| User's channel niche | Yes | Content category |
| User's channel URL or name | No | For direct comparison |
| User's recent video titles | No | For the keyword gap check |
| Audience pain points | No | Known problems, frustrations, or questions from the target audience |
| Content to avoid | No | Topics or formats to exclude |

## References to load

- `references/benchmarks.md` — CTR by niche, RPM tiers, volume tiers
- `references/growth-playbook.md` — keyword strategy, traffic strategies (search-first / browse-first / trending)

## Steps

1. **Validate the competitors.** Confirm each channel is in the same or adjacent niche as the user. Drop a channel that is not, and record the drop with the reason. Never analyse more than 3 competitors in one run.
2. **Collect public competitor data.** For each competitor, read the public channel page and use `browser.search` for the channel name plus the niche keywords. Record for each: subscriber count, upload frequency, average video length, top 10 videos by views with titles and view counts, and the date each number was read. When a number cannot be read from a public source, write `[data unavailable]` — never estimate a competitor's view count.
3. **Analyse top videos (Agent A work, inline).** Extract title patterns (structures, number usage, bracket usage), thumbnail style patterns (face vs no-face, text overlay, colour), topic clusters that dominate the top content, and the average length of top performers.
4. **Build the keyword gap (Agent B work, inline).** Extract keywords from competitor titles and descriptions. Cross-reference against the user's existing videos. List keywords competitors rank for that the user does not cover, with a competition assessment (Low/Medium/High from the depth and authority of current rankers) and a volume tier (Low <1K, Medium 1K–10K, High 10K+ monthly searches) — both labelled `[estimate]` unless a sourced volume figure was read.
5. **Catalogue the format gap (Agent C work, inline).** List the formats each competitor uses (tutorial, listicle, reaction, review, vlog, comparison, case study, interview, challenge, documentary-style). Compare each format's performance against that competitor's channel average. Flag high-performing formats the user has never attempted.
6. **Mine the audience gap (Agent D work, inline).** Read public comment sections on competitor recent videos (or, when comments are not readable, the video titles and descriptions that answer viewer questions). Extract recurring complaints, unanswered questions, and explicitly requested content. Every audience-gap finding names its source (video title + date read). A gap with no source is not reported.
7. **Flag outliers.** List videos performing 3x or more above their channel average with the multiple shown. Assess which outlier strategies the user can adapt and which were one-time events.
8. **Generate 10 ideas.** Build each idea from the gap map, the audience gap, the user's top performers, or a stated pain point — and record the source for each idea. For each idea: working title (keyword-optimised, under 100 characters), traffic strategy (search-first for how-to, browse-first for opinion, trending for news), keyword, competition, volume tier, trends direction (rising/stable/declining from observable evidence), content length, RPM tier from `references/benchmarks.md`, urgency flag (trending only for genuinely time-sensitive topics, seasonal only with a stated deadline), hook angle (one sentence, curiosity gap or value proposition), thumbnail concept (15 words: subject, emotion, text, colours), and a composite score out of 40 (search demand + CTR potential + production feasibility + niche fit, 10 points each).
9. **Check originality.** Compare every idea title against the competitor titles collected in step 3. Rewrite any title that copies a competitor's title or angle with a stated differentiation angle, or drop it with the reason recorded.
10. **Rank and schedule.** Rank all 10 by composite score. Mark the time-sensitive ideas for this week, the top 2–3 evergreen ideas as next in queue, and the rest as backlog. Draft a 4-week calendar suggestion (one video per week with strategy and rationale).

## Output template

```markdown
## Competitor Gap Analysis — [Niche] — [Date]

**Competitors analysed**: [1–3 channels] | **Sources**: [public URLs + dates read]

### 1. Competitor Profiles
| Attribute | [Competitor 1] | [Competitor 2] | [Competitor 3] |
|-----------|----------------|----------------|----------------|
| Subscribers | [N or data unavailable] | | |
| Upload frequency | [N/week] | | |
| Avg video length | [M:SS] | | |
| Primary strategy | [Search/Browse/Shorts/Mixed] | | |

### 2. Top Video Patterns
**Title patterns**: [pattern + frequency] | **Thumbnail patterns**: [style + frequency] | **Dominant topic clusters**: [3–5]

### 3. Content Gap Map
| Topic / Keyword | Comp 1 | Comp 2 | Comp 3 | User | Opportunity |
|-----------------|--------|--------|--------|------|-------------|
| [Keyword] | Yes/No | Yes/No | Yes/No | **No** | HIGH/MEDIUM/LOW |

**Top 5 keyword gaps**: [keyword — volume tier, difficulty, relevance]

### 4. Format Gap
| Format | Competitor performance vs their average | User uses? |
|--------|------------------------------------------|------------|
| [Tutorial/Listicle/...] | [Above/At/Below] | [Yes/No] |
**Format opportunities**: [format — why it works, how the user adapts it]

### 5. Audience Gap
**Recurring complaints**: [complaint — source video, frequency]
**Unanswered questions**: [question — video idea it becomes]
**Explicitly requested content**: [request — times seen, competitor response]

### 6. Outlier Videos (3x+ channel average)
| Video | Channel | Views | Channel avg | Multiple | Why it worked | Replicable? |
|-------|---------|-------|-------------|----------|---------------|-------------|

### 7. Quick Win Opportunities (top 5, each validated by 2 data points)
| # | Video idea | Source gap | Difficulty | Expected impact |
|---|-----------|------------|------------|-----------------|

### 8. Differentiation Angles
[3 angles: how to cover the same topics while standing apart — specific, never "be authentic"]

## Video Ideas: [Niche] — ranked by Search Demand x CTR Potential x Feasibility x Niche Fit
### Idea 1: [Working title]
| Attribute | Value |
|-----------|-------|
| Traffic strategy | [Search-first / Browse-first / Trending] |
| Keyword / Competition / Volume tier / Trends | [keyword] / [Low/Med/High] / [Low/Med/High] / [Rising/Stable/Declining] |
| Content length / RPM tier / Urgency / Composite score | [minutes] / [Low/Med/High/Premium] / [flag] / [N/40] |
**Hook angle**: [one sentence] | **Thumbnail concept**: [15 words] | **Why this idea**: [signal it came from] | **Source**: [gap / pain point / trend / competitor]
*(Ideas 2–10 follow the same structure.)*

### Ranking Summary + Production Priority
| Rank | Title | Strategy | Score | Urgency |
**Make this week**: [time-sensitive ideas] | **Next in queue**: [top 2–3 evergreen] | **Backlog**: [rest]
### 4-Week Calendar Suggestion
| Week | Video | Strategy | Rationale |
```

## Return contract

Return to the coordinator: the filled output template above, the count of ideas that survived the originality check (10 minus dropped), and the single highest-value gap in one sentence. Every competitor number carries its source URL and read date.

## Quality criteria

- No more than 3 competitors; a dropped competitor is recorded with the reason.
- Competitor profiles contain no fabricated precision — an unreadable number is `[data unavailable]`.
- The gap map shows clear opportunities where competitors have coverage and the user does not.
- Keyword gaps carry difficulty and volume assessments, not topic names alone.
- Audience-gap findings name their source video; a finding with no source is not reported.
- Outliers qualify only at 3x or more above channel average; the threshold is never lowered.
- All 10 ideas are distinct in topic and angle; every title is under 100 characters and carries its keyword.
- At least 3 different traffic strategies appear across the 10 ideas.
- Quick-win opportunities are validated by at least 2 data points.
- The analysis never recommends copying a competitor; it identifies gaps and a differentiation angle for each.
