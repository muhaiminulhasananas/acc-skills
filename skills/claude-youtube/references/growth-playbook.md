# Growth Playbook (Claude YouTube)

Condensed from the original claude-youtube reference guides (algorithm, SEO, retention scripting, thumbnail CTR, Shorts, repurposing, analytics). Rules first, numbers in `references/benchmarks.md`.

## The algorithm in one paragraph

YouTube runs three recommendation systems with separate signal hierarchies: Browse (home feed, subscriptions — personalisation, satisfaction, freshness), Search (query relevance, metadata, engagement), and Shorts (completion rate, loops, freshness). A video can perform well in one system and poorly in another, so compare CTR only within its traffic source — Browse CTR at 3.5% and Search CTR at 12.5% are different systems, not a good and a bad video. Videos move through a testing cascade (core audience → expanded → broader → high authority) and advance only by performing against predictions at each stage. Satisfaction signals rank: shares first, then repeat viewing, session continuation, saves, surveys, likes, comments weighted for time investment. The working rule from the MrBeast methodology: whenever you hear "algorithm", replace it with "audience" — there is no secret hack, only understanding what the specific audience wants.

## SEO rules

- **Titles:** hard limit 100 characters; desktop truncates at ~60–70, mobile at ~40–50. Front-load the keyword in the first 40–50 characters. 70–100 character titles outperform shorter ones (see benchmarks). Numbers and brackets (`[2025 Update]`, `[Step-by-Step]`) add context and CTR.
- **Descriptions:** maximum 5,000 characters; the first 150–200 characters are visible before "Show more". Primary keyword in the first 25 words. Structure: keyword + hook (lines 1–3), timestamps, 200–350 word body with the keyword 2–4 times, real links only, CTA, 3 hashtags at the bottom.
- **Tags:** vestigial — minimal ranking impact. Limit 500 characters, spend at most 30 seconds on them. Use only for common misspellings, disambiguation, and brand-new channels. Never stuff unrelated tags.
- **Chapters:** minimum 3, starting at 0:00, each at least 10 seconds, keyword-rich labels. Chapters enable Google Key Moments and lift AVD (see benchmarks).
- **Hashtags:** 3–5 for regular videos, 1–5 for Shorts. Exceeding 15 hashtags makes YouTube ignore all of them. The first 3 appear above the video title.
- **Captions:** manual SRT uploads rank better for indexing than auto-captions. Say target keywords naturally on camera — YouTube transcribes audio as an SEO signal.
- **Cards and end screens:** do not directly affect ranking; place cards at ~20% and ~70% of video length, end screen in the final 20 seconds.

## Retention rules

- **Hook structure (first 30 seconds):** 0:00–0:05 grab (pattern break, bold claim, unexpected moment), 0:05–0:15 promise (exactly what the viewer gets), 0:15–0:30 stakes (why it matters, what they miss). Never open with a greeting.
- **Pattern interrupts:** one every 30 seconds for pre-recorded content, every 2–3 minutes for live, every 2–3 seconds for Shorts. Types: camera angle change, sound effect or music shift, text pop-up, unexpected fact, format shift (talking head to B-roll).
- **Energy patterns (AIR Media-Tech):** Gradual Slowdown (short impact pieces); Calm-Burst Oscillation — 15–25s calm then a burst every 2–3 min (educational, tutorials); Anchor Pattern — return to the core thesis every 2–3 min (essays, explainers); Strategic Pauses before key points (storytelling); Progressive Energy — high first 3 min, stabilise, mix variety after minute 8 (vlogs, entertainment).
- **Structure:** strongest points early and late, weaker points in the middle surrounded by pattern interrupts. Soft mid-CTA at ~25%, hard CTA in the outro, retention re-hook at ~60% (a common drop-off cliff — it must feel like a second hook).
- **Retention graph diagnosis:** sharp cliff (20%+ lost in first 15s — hook failure, rebuild 0:00–0:15); steady decline (normal, optimise pacing); mid-video valley (dip at 40–60% — pacing issue, add an interrupt or reorder); spikes/bumps (rewatch moments — create more intentionally); suspension bridge (high retention through open loops — 68% higher completion); sawtooth (zigzag from interrupts — 43% higher completion).

## Thumbnail rules

- **Information split:** the thumbnail is the visual and emotional hook; the title is the keyword + promise. Never duplicate text between them. Each element contributes unique information.
- **Design:** maximum 5 words of text overlay (ideally 3), 2–3 primary colours for brand consistency, one clear focal point, 30–40% negative space, viewer decision time under 1 second. 90% of top-performing videos use a custom thumbnail (YouTube Creator Academy).
- **Faces:** faces lift CTR (see benchmarks) only with strong, authentic emotion — neutral expressions underperform, fake surprise is rejected.
- **Specs:** minimum 1280×720, recommended 1920×1080 for TV, 16:9, JPG/PNG/GIF/BMP, maximum 2MB. Design for mobile: 70%+ of views are mobile; test legibility at 168×94px.
- **A/B testing:** YouTube Studio supports up to 3 thumbnail variants, optimised on watch-time share (not CTR alone), up to 2 weeks, desktop-only setup, not available for Shorts or kids content. Title A/B testing was added late 2024.
- **Suppression triggers:** nudity/sexual content, misleading imagery, and graphic content trigger suppression or strikes — the thumbnail must depict what the video actually contains.

## Shorts rules

- **Algorithm:** explore phase (seed audience test) then exploit phase when early engagement past the first 5 seconds is strong. CTR plays almost no role — swipe-away rate is the primary surface signal. A Short can take off as late as day 4.
- **Format:** maximum 3 minutes (since Oct 2024); sweet spots 15–60 seconds with bimodal peaks at 13s and 60s; 9:16, 1080×1920; captions essential; visual change every 3 seconds; hook window 1–3 seconds.
- **Structure:** hook (1–3s) → value bomb → loop setup (final 1–2s mirrors the opening frame for seamless replay). Avoid the 30–45 second dead zone unless the content demands it.
- **SEO:** title 4–6 words, 20–40 characters, keyword first (~40 characters visible before truncation); first 125 characters of the description carry all weight; 3–5 hashtags; thumbnails are irrelevant in the feed (auto-play). Shorts appear in YouTube Search and Google mobile results.
- **Music:** 1 licensed track halves the creator's revenue share; 2 tracks cut it to one third. Content ID music blocks 1–3 minute Shorts worldwide.
- **Long-form relationship:** audience overlap ~10%; related-video linking converts under 1%; channels using both grow 40–60% faster; no cannibalisation found in the US market (Tubefilter/Digital i, Feb 2025). Never put a TikTok watermark on a Short.

## Content strategy rules

- **Hub/Hero/Help:** Hub = recurring series that builds habit; Hero = big tentpole swings; Help = evergreen searchable content that compounds via Search. Growth-stage target: ~70% Hub, 15% Help, 15% Hero — record the actual split and justify deviations.
- **Evergreen vs trending:** education channels target 80%+ evergreen; entertainment runs ~30% evergreen with 20% trending; commentary runs 25–30% trending. Trending content has a short shelf life — 70% of lifetime views land in the first 7 days for commentary.
- **Playlists and series:** playlists drive binge sessions and returning viewers; series create a subscription habit. Every video belongs in a playlist or a series, or the plan names why it stands alone.
- **Micro-niche then expand:** start narrow enough to own, expand at 10K, 50K, 100K subscribers. Topic drift without a plan is a strategy finding, not a creative choice.

## Repurposing rules

- Extract self-contained "aha" moments from long-form — a moment that works without the full video. One 20–30 minute video yields 10–20 Shorts.
- "Hook–value bomb–CTA" structure performs 74% better than continuous clips (see benchmarks).
- Every platform version is native to that platform: blog (H2/H3 outline, embed with `?t=` timestamps for Key Moments), LinkedIn (insight-driven, no clickbait), X (each tweet independently valuable, under 280 characters), email (subject A/B, preview text 40–90 characters), podcast (audio-only restructure), community post (same-day as the video).
- A claim the video does not support is cut from every version.
