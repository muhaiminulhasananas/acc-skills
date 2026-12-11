---
name: claude-youtube-shorts
description: Phase 5 of claude-youtube — build a Shorts optimization package (hook, script outline, SEO metadata, performance prediction) and a cross-platform repurposing plan from one long-form video.
---

# Shorts (Claude YouTube, Phase 5)

Turn one long-form video into Shorts that earn their own audience — and turn that video into native content for every other platform the creator uses. A Short is a new piece of content with its own hook, not a trimmed clip with the original opening left on.

## Inputs

| Input | Required | Description |
|-------|----------|-------------|
| Channel niche | Yes | Content category |
| Content idea OR existing long-form video | Yes | A new concept, or a video title plus description/script/transcript to repurpose from |
| Shorts goal | Yes | Growth, monetization, or long-form funnel |
| Target audience | No | Demographic or viewer persona |
| Target platforms | For repurposing: yes | Which platforms to generate content for (default: Shorts, blog, LinkedIn, X, email, podcast outline, community post) |
| Video duration | No | Total length for timestamp calculations |
| Video chapters | No | Existing chapter markers |

## References to load

- `references/benchmarks.md` — Shorts signals, length sweet spots, Shorts RPM, music revenue-share rule
- `references/growth-playbook.md` — Shorts hook formulas, loop setup, repurposing workflows, Hub/Hero/Help model

## Steps

1. **Load the references.** Read the Shorts and repurposing sections of `references/benchmarks.md` and `references/growth-playbook.md` before writing anything.
2. **Decide the format.** When repurposing from a long-form video, identify the moments with the highest density of value or emotion inside 60 seconds — a self-contained "aha" moment that works without the full video. When starting from a new concept, design it as a standalone Short. Record the choice and the reason.
3. **Design the hook first.** The first 1–3 seconds carry the whole Short. The hook creates an open loop, a pattern interrupt, or an immediate curiosity gap. When the Short is repurposed, rewrite the hook for vertical scroll-stop format — never keep the long-form opening.
4. **Write the script outline.** Structure: hook (1–3s), value bomb (remaining time), loop setup (final 1–2s that mirrors or callbacks to the opening frame for seamless replay). Mark a visual change at least every 3 seconds. Choose the length from the playbook sweet spots: 13 seconds for punchy hooks and reveals, 60 seconds for tutorials and storytelling; avoid the 30–45 second dead zone unless the content demands it.
5. **Write the SEO metadata.** Title of 4–6 words and 20–40 characters with the keyword first. Description with all critical information in the first 125 characters. 3–5 hashtags. Note that thumbnails do not matter in the Shorts feed (auto-play), so no thumbnail brief is written for a Short.
6. **Predict performance.** Score the Short against the Viewed vs Swiped Away framework: 75%+ viewed is good, below 50% is a broken hook. Flag any Short predicted below 60% viewed and write the specific fix. Justify the prediction with the hook strength, the visual-change cadence, and the loop setup — never with an arbitrary number.
7. **Calculate the monetization context.** State the niche Shorts RPM from `references/benchmarks.md` and the estimated revenue per 1M views, labelled `[estimate]`. When music is suggested, always include the revenue-share warning: 1 licensed track halves the creator's share, 2 tracks cut it to one third.
8. **Build the long-form funnel bridge (only when the goal is long-form funnel).** Design one bridge element — verbal CTA, pinned comment, or visual teaser — that drives viewers to a specific long-form video. Write the exact CTA words and the pinned comment text. Note the honest baseline: related-video linking converts under 1%, so the bridge is a bonus, not the plan.
9. **Extract 3–5 Shorts candidates (repurposing).** For each candidate: timestamp range, hook quality (strong/medium/weak), a Shorts-native title (20–40 characters), the rewritten hook, the loop setup, and the posting order by hook strength. Space the posts 2–3 days apart, strongest hook first.
10. **Write the cross-platform package.** Adapt the video's core message to each requested platform in its native format — never copy-paste the transcript:
    - **Blog:** outline with H2/H3 headings mapped from chapters, target keyword, embed placement with `?t=` timestamps for Key Moments.
    - **LinkedIn:** 150-word hook paragraph plus 3 key takeaways, insight-driven tone, no clickbait.
    - **X thread:** hook tweet plus 4–6 insight tweets, each under 280 characters and independently valuable, plus a CTA tweet linking back.
    - **Email:** 2 subject-line A/B variants, preview text of 40–90 characters, a 200-word distillation, a link CTA.
    - **Podcast outline:** audio-only restructure — remove visual-dependent segments, add verbal context where the video relied on screen content.
    - **Community post:** image concept (poll, behind-the-scenes, or key frame), caption, CTA driving views — same-day as the video.
11. **Check the platform rules.** No TikTok watermarks on Shorts (suppressed by the algorithm). Every platform version carries the same honest claim set as the video — a claim the video does not support is cut from every version.

## Output template

```markdown
## YouTube Short: [Working Title]

**Format**: [Standalone / Repurposed from: "Video Title"] | **Length**: [Xs — rationale] | **Goal**: [Growth / Monetization / Long-Form Funnel] | **Hook strategy**: [one sentence]

### Script / Outline
| Timestamp | Visual | Audio / Script | Notes |
|-----------|--------|----------------|-------|
| 0:00–0:01 | [HOOK visual] | "[Hook line]" | First frame stops the scroll |
| 0:01–0:03 | [Visual change] | "[Setup]" | Open loop established |
| ... | ... | ... | Visual change at least every 3s |
| 0:XX–0:XX | [LOOP SETUP — mirrors opening] | "[Callback line]" | Seamless replay trigger |
**Total visual changes**: [N]

### SEO Metadata
- **Title**: [4–6 words, 20–40 chars, keyword first]
- **Description** (first 125 chars matter): > [text]
- **Hashtags**: #tag1 #tag2 #tag3

### Performance Prediction
- **Predicted Viewed vs Swiped Away**: [X%] viewed
- **Status**: [PASS: above 60% / WARNING: below 60% — fix recommended]
- **Risk factors**: [...]
- **Suggested fixes** (when below 60%): [specific changes]

### Monetization Context [estimate]
- **Niche Shorts RPM**: $[X.XX] | **Estimated revenue per 1M views**: $[X]
- **Music licensing**: [No music / Original sound / Licensed track — 50% revenue share applies]

### Long-Form Funnel Bridge (only when goal = long-form funnel)
- **Target long-form video**: "[Title]"
- **Bridge method**: [Verbal CTA / Pinned comment / Visual teaser]
- **CTA script**: "[exact words]"
- **Pinned comment text**: "[text]"

## Repurposing Package: "[Video Title]"
### 1. Shorts Extraction (3–5 clips)
| # | Timestamp | Hook quality | Post order | Title |
**Clip 1 — "[Title]"**: hook rewrite "[line]" | why this clip [...] | loop setup [...]
**Posting schedule**: Clip [N] first (strongest hook), remaining clips 2–3 days apart.
### 2. Blog Post — target keyword [...] — estimated [N] words — outline with H2/H3 + embed strategy
### 3. LinkedIn Post — [150-word hook + 3 takeaways]
### 4. X Thread — [hook tweet + 4–6 insight tweets under 280 chars + CTA tweet]
### 5. Email — [2 subject variants + preview text + 200-word distillation + CTA]
### 6. Podcast Outline — [audio-only restructure]
### 7. Community Post — [image concept + caption + CTA, same-day]
```

## Return contract

Return to the coordinator: the filled output template above, the predicted Viewed vs Swiped Away for each Short with its justification, and the single strongest clip in one sentence. Every revenue figure stays labelled `[estimate]`.

## Quality criteria

- The hook is completable in 1–3 seconds and creates a genuine curiosity gap or pattern interrupt.
- Visual change markers appear at least every 3 seconds throughout the script outline.
- The loop setup in the final 1–2 seconds connects back to the opening.
- The title is 4–6 words and 20–40 characters with the keyword first; the description front-loads the first 125 characters.
- The performance prediction is justified with hook strength, visual cadence, and loop setup — never an arbitrary number.
- The RPM estimate is realistic for the stated niche and labelled `[estimate]`; the music revenue-share warning appears whenever music is suggested.
- The funnel bridge appears only when the goal is long-form funnel.
- Every repurposed platform version is native to that platform; no version copy-pastes the transcript.
- No TikTok watermark is ever suggested for a Short.
