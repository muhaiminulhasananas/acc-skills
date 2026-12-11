---
name: claude-youtube-monetize
description: Phase 6 of claude-youtube — plan monetization across all 7 YouTube revenue streams, build a brand deal rate card, design the external funnel, and set a 90-day activation plan with revenue targets.
---

# Monetize (Claude YouTube, Phase 6)

Turn the channel's audience into revenue in the order that pays first at its current size — not in the order that looks impressive. For a small channel, brand deals and external funnels beat ad revenue; for a large channel, ad revenue is optimised first and memberships and shopping are layered on top.

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| Channel size | Yes | Current subscriber count |
| Niche | Yes | Content category |
| Current revenue streams | Yes | Which monetization methods are currently active (or "none yet") |
| Monthly views | Yes | Approximate total monthly views across all content (or `[data unavailable]` for a new channel) |
| Audience demographics | No | Age range, geography, gender split, interests |
| Existing products or services | No | Anything the creator already sells |
| Average views per video | No | For the brand deal rate card |

## References to load

- `references/benchmarks.md` — RPM by niche, Shorts RPM, CPM ranges, geographic and seasonal factors
- `references/policy.md` — YPP tiers, FTC disclosure rules, inauthentic-content policy

## Steps

1. **Load the references.** Read `references/benchmarks.md` and `references/policy.md` before estimating any revenue.
2. **Determine the YPP tier.** None (below thresholds), expanded (500 subscribers + 3 public uploads in the last 90 days + 3K watch hours in 12 months or 3M Shorts views in 90 days), or full (1,000 subscribers + 4K watch hours in 12 months or 10M Shorts views in 90 days). List exactly which features are unlocked at the channel's tier and what is still locked with the requirement for each.
3. **Estimate current monthly ad revenue.** Run `scripts/revenue_estimate.py` with the monthly views and the niche RPM range from `references/benchmarks.md`. Paste its output verbatim. The formula is monthly views × niche RPM ÷ 1,000. When monthly views are `[data unavailable]`, the revenue estimate is `[data unavailable]` too — never estimate revenue from an estimated view count.
4. **Run the revenue gap analysis across all 7 streams.** AdSense display ads, Shorts ad revenue share, Channel Memberships, Super Chat and Super Thanks, YouTube Shopping affiliate, Brand Deals, External Funnels (courses, communities, digital products, consulting). For each stream record: status (active / available / locked), current revenue per month, potential revenue per month at the current scale, the gap, and the priority. Potential figures are labelled `[estimate]` with the RPM or rate they were built from.
5. **Build the priority activation roadmap.** Rank streams by revenue potential at the current scale, effort to activate, and time to first dollar. Small channels prioritise brand deals and external funnels over ad revenue. Large channels optimise ad revenue while layering memberships and shopping. Streams that need more scale go under "hold for later" with the subscriber or view threshold that unlocks them.
6. **Calculate the brand deal rate card.** Use CPM-equivalent pricing (cost per 1,000 views on a sponsored video) from the niche benchmarks. Set a negotiation floor (minimum acceptable rate), a target rate, and a ceiling (premium placement). Record the rate justification: niche, engagement, and audience. Include the FTC disclosure checklist from `references/policy.md` — verbal disclosure in the first 15–30 seconds, visual text on screen for 10+ seconds, written disclosure in the first 2 lines of the description; the paid-promotion toggle alone is not sufficient.
7. **Design the external funnel.** Recommend the best product type for the niche (course, community, digital download, or consulting). Map the funnel: YouTube video → landing page → email capture → offer. Estimate the conversion rate at each stage from industry benchmarks, labelled `[estimate]`, and show the arithmetic.
8. **Build the 90-day revenue action plan.** Specific milestones and revenue targets for Month 1, Month 2, and Month 3, each labelled `[projection]`. Every target names the stream it comes from and the action that produces it.
9. **Check the policy constraints.** Flag the July 2025 inauthentic-content policy: mass-produced or templated content risks losing monetization — a monetization plan built on templated volume is rejected with the reason recorded. Flag any revenue claim in the plan that the channel's data does not support.

## Output template

```markdown
## Monetization Strategy: [Niche] Channel

**Channel size**: [N] subscribers | **Monthly views**: [N or data unavailable] | **Current streams**: [list or none yet]

### 1. Current State
| Metric | Value |
|--------|-------|
| YPP tier | [None / Expanded / Full] |
| Active streams | [list] |
| Available (not activated) | [list] |
| Locked (requirements not met) | [list + requirement for each] |
| Estimated monthly ad revenue | $[N] ([N] views × $[RPM] RPM) [estimate] |

### 2. Revenue Gap Analysis [estimate]
| Stream | Status | Current $/mo | Potential $/mo | Gap | Priority |
|--------|--------|-------------|----------------|-----|----------|
| AdSense (long-form) / Shorts ad share / Memberships / Super Chat & Thanks / Shopping affiliate / Brand deals / External funnels | [Active/Available/Locked] | $[N] | $[N] | $[N] | [High/Med/Low] |
| **Total** | | **$[N]** | **$[N]** | **$[N]** | |

### 3. Priority Activation Roadmap
**Activate first** (highest ROI at current scale): 1. **[Stream]** — [why now, what to do, expected revenue timeline]
**Activate second**: 2. **[Stream]** — [why, what, when]
**Activate third**: 3. **[Stream]** — [why, what, when]
**Hold for later**: [Stream] — unlock at [N] subscribers / [N] monthly views

### 4. Brand Deal Rate Card [estimate]
| Metric | Value |
|--------|-------|
| Average views per video | [N] |
| CPM rate (niche benchmark) | $[N] |
| **Negotiation floor** | $[N] per integration |
| **Target rate** | $[N] per integration |
| **Ceiling** (premium placement) | $[N] per integration |
**Rate justification**: [niche, engagement, audience]
**FTC Disclosure Checklist**:
- [ ] Verbal disclosure in first 15–30 seconds
- [ ] Visual text on screen 10+ seconds
- [ ] Written disclosure in first 2 lines of description
- [ ] Paid-promotion toggle set (not sufficient alone)

### 5. External Funnel
**Product type**: [course / community / digital download / consulting — reason]
**Funnel**: Video → Landing page → Email capture → Offer
| Stage | Conversion [estimate] | Arithmetic |
|-------|----------------------|------------|
| Video views → landing page | [X%] | [N views × X% = N visits] |
| Landing page → email | [X%] | [...] |
| Email → purchase | [X%] | [...] |
| **Expected revenue** | | **$[N]/month [projection]** |

### 6. 90-Day Revenue Action Plan [projection]
| Month | Actions | Target revenue | From which streams |
|-------|---------|---------------|-------------------|
| Month 1 / Month 2 / Month 3 | [...] | $[N] | [...] |
**Policy check**: [inauthentic-content risk: none / flagged + reason]
```

## Return contract

Return to the coordinator: the filled output template above, the revenue_estimate.py output pasted verbatim, and the single first stream to activate in one sentence with its expected time to first dollar. Every revenue figure stays labelled `[estimate]` or `[projection]`.

## Quality criteria

- The YPP tier is determined from the thresholds in `references/policy.md`, with locked features named alongside their requirements.
- The revenue estimate comes from `scripts/revenue_estimate.py` output, pasted verbatim, never retyped from memory.
- All 7 streams appear in the gap analysis with a status, a current figure, a potential figure, and a priority.
- The roadmap order follows revenue potential at the current scale, not the order that looks impressive.
- The rate card carries a floor, a target, and a ceiling with a justification, plus the full FTC checklist.
- The funnel shows the conversion arithmetic at each stage.
- The 90-day plan ties every target to a stream and an action, labelled `[projection]`.
- A plan built on templated volume is rejected under the inauthentic-content policy with the reason recorded.
