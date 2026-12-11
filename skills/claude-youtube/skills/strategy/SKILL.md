---
name: claude-youtube-strategy
description: Phase 3 of claude-youtube — build a 90-day channel strategy with positioning, content pillars, niche viability, upload cadence, and milestones, then turn it into a monthly content calendar with per-video briefs.
---

# Strategy (Claude YouTube, Phase 3)

Give the channel a position it can own, pillars that carry it, and a calendar the creator can execute in the hours they actually have. A strategy that ignores the creator's time budget is a wish list, not a plan.

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| Creator background | Yes | Skills, expertise, personality, on-camera comfort |
| Target audience | Yes | Who to reach — a specific person, not a demographic |
| Niche | Yes | Content category or micro-niche |
| Current channel state | Yes | Subscriber count, video count, monthly views, upload frequency, time creating (or "new channel" with the launch plan) |
| Competitive landscape | No | Known competitors, gaps spotted (phase 2 output when available) |
| Resource level | No | Solo, small team (2–3), or full team (4+). Default: solo |
| Primary goal | No | Growth, monetization, authority, community. Default: growth |
| Month / timeframe | For the calendar: yes | Target month or date range |
| Seasonal events / launches | No | Holidays, product launches, industry events, personal milestones |
| Creator timezone | No | For publish-time optimization. Default: Asia/Dhaka for the user |

## References to load

- `references/benchmarks.md` — cadence data, CPM/RPM ranges, Q4 premium and January slump
- `references/growth-playbook.md` — Hub/Hero/Help model, evergreen vs trending mix, playlist and series rules
- `references/channel-types.md` — the channel's type row

## Steps

1. **Detect the channel type.** Classify from `references/channel-types.md` and load the matching row for archetype-specific cadence and mix.
2. **Write the positioning statement.** One sentence: "[Creator] helps [target viewer] achieve [outcome] through [unique angle/format] that [differentiator from competitors]." Apply micro-niche-then-expand: name the narrow starting point and the expansion path at 10K, 50K, and 100K subscribers.
3. **Build 3–5 content pillars.** Use the Hub/Hero/Help framework. Each pillar gets a name, a purpose, a format, a posting frequency, a target traffic source, and 3 example videos. Run the balance check: for a growth-stage channel the target is about 70% Hub, 15% Help, 15% Hero — record the actual split and justify any deviation from it.
4. **Assess niche viability.** Estimate CPM range, competition density, content lifespan (evergreen vs trend), audience demand direction, months to YPP at the proposed cadence, sponsorship potential, and 2–3 diversification options. Every estimate is labelled `[estimate]` with the reasoning shown; a figure read from a public source names that source.
5. **Set the upload cadence.** Base it on channel size tier, resource level, and the cadence data in `references/benchmarks.md`. State the cadence in videos per week (long-form and Shorts separately) with the specific reasoning. Never recommend a cadence the stated resource level cannot sustain — a solo creator with 6 hours a week gets a plan that fits 6 hours, with the first thing to drop named.
6. **Define 30/60/90-day milestones.** Concrete, measurable targets tied to specific actions. Milestones are labelled `[projection]`, never stated as a promise.
7. **Map the month.** For the calendar: count the publishing weeks, list key dates (holidays, events, launches — provided and standard), and flag CPM windows (Q4 premium, January slump) and holiday lead times.
8. **Distribute pillars across weeks.** Assign video slots by pillar frequency and cadence. Never let one pillar dominate a week. Alternate traffic strategies across the month.
9. **Write per-video entries.** For each slot: pillar, format, traffic strategy, target keyword, hook-type recommendation (shock / problem-agitation / story / curiosity-gap / social proof), estimated production time in hours, publish day and time, 3 working title variants, a one-sentence thumbnail concept, and a 2–3 sentence content brief stating the viewer takeaway.
10. **Generate the Shorts plan.** For each long-form video, identify 2–3 Short clip extraction opportunities with timestamps or moments. Hand the Shorts themselves to phase 5.
11. **Run the balance checks.** Verify the evergreen/trending ratio, the pillar distribution, and the format mix against the targets set in step 3. Record any imbalance and the correction.

## Output template

```markdown
## Channel Strategy: [Channel / Niche]

**Positioning**: > [one-sentence positioning statement]
- **Unique angle**: [what makes this creator's perspective different]
- **Target viewer**: [specific person]
- **Differentiation**: [what competitors do not offer]
- **Micro-niche start**: [narrow starting point]
- **Expansion path**: [10K → 50K → 100K]

## Content Pillars (Hub / Hero / Help)
### Pillar 1: [Name] — [Hub/Hero/Help]
- **Purpose / Format / Frequency / Traffic source**: [...]
- **Example videos**: 1. [title + one-line concept] 2. [...] 3. [...]
*(Pillars 2–5 follow the same structure.)*
### Pillar Balance Check
| Pillar | Type | Monthly videos | % of output |
| **Total** | — | **[X]** | **100%** |
**Balance assessment**: [ratio vs the 70/15/15 growth-stage target, with justification]

## Niche Viability [estimate]
| Factor | Assessment | Detail |
|--------|-----------|--------|
| CPM range / Competition / Lifespan / Demand / Months to YPP / Sponsorship / Diversification | [...] | [reasoning or source] |

## Upload Cadence
[Long-form X/week + Shorts Y/week — reasoning tied to tier and resources]
**Hours required per week**: [N] | **First thing to drop when the week goes wrong**: [named item]

## Milestones [projection]
| Milestone | 30 days | 60 days | 90 days |
|-----------|---------|---------|---------|
| Subscribers / Monthly views / Uploads shipped | [targets] | [targets] | [targets] |

## Content Calendar: [Month Year]
**Publishing weeks**: [X] | **Total planned**: [X long-form] + [X Shorts] | **Seasonal factors**: [...] | **Key dates**: [...]
### Monthly Grid
| Week | Mon | Tue | Wed | Thu | Fri | Sat | Sun |
|------|-----|-----|-----|-----|-----|-----|-----|
*(LF = Long-form, SH = Short, LV = Live)*
### Per-Video Entries
#### Video 1 — Week 1, [Day] [Date] [Time] [Timezone]
| Field | Detail |
|-------|--------|
| Pillar / Format / Traffic strategy / Target keyword / Hook type / Production time / Publish time | [...] |
**Working titles**: 1. [...] 2. [...] 3. [...]
**Thumbnail concept**: [one sentence]
**Content brief**: [2–3 sentences, viewer takeaway stated]
*(Remaining videos follow the same structure.)*
### Shorts Supplement Plan
| Long-form video | Clip moments (2–3) | Post order |
### Balance Check
**Evergreen/trending ratio**: [X/Y vs target] | **Pillar distribution**: [per week] | **Imbalance found**: [none or correction]
### Seasonal Notes
[CPM windows, holiday lead times, seasonal adjustments]
```

## Return contract

Return to the coordinator: the filled output template above, the weekly hours the plan costs, and the single riskiest assumption in the strategy in one sentence. Every `[estimate]` and `[projection]` stays labelled in the returned text.

## Quality criteria

- The positioning statement is one sentence with all five elements present.
- Every pillar has a name, purpose, format, frequency, traffic source, and 3 example videos.
- The pillar balance check shows the actual split against the 70/15/15 growth-stage target with a justification for any deviation.
- The cadence fits the stated resource level; the plan names its weekly hours and its first drop.
- Milestones are measurable and labelled `[projection]`.
- No week is dominated by one pillar; traffic strategies alternate across the month.
- Every per-video entry carries 3 title variants, a thumbnail concept, and a content brief with a viewer takeaway.
- Publish times are stated with a timezone; the default for the user is Asia/Dhaka.
