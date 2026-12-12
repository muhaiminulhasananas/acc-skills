---
name: taste
description: Creative-direction layer for music videos and short-form edits — choose a named visual genre, lock palette, light, texture and motion rules, derive a beat-mapped shot plan, write generation prompts that hold the look, and judge cuts against the brief. Use when a video must feel intentional (music video, lyric video, fancam, moodboard reel, AI b-roll direction) rather than merely functional.
---

# Taste: Direction Before Rendering

Rendering tools answer "how". Taste answers "what should this look like, in
what order, cut to what rhythm" — and it must be decided **first**, because
every generation and cut made before the decision is a guess that later has
to be thrown away or, worse, rationalized. This skill is opinionated on
purpose: a direction you can argue with beats a menu of vibes.

It sits above editing mechanics and renderers. Use editing skills for
cutting/reframing/encoding, composition tools for overlays and sequencing,
generation tools for b-roll — and this skill to constrain all of them.

## The working principles

1. **Coherence beats novelty.** One look executed across thirty shots reads
   as intentional; thirty looks read as a pile of generations. A named genre
   is a constraint that buys coherence cheaply.
2. **Cut to the song, not the footage.** In music-led work the waveform is
   the timeline; hard cuts land on beats and transients.
3. **Generate selectively, edit ruthlessly.** Generation produces options,
   not taste. Expect to discard most of what you make; budget for it.
4. **One accent per shot.** A single dominant color/light idea per frame;
   competing accents cancel each other into mud.
5. **Judge last against the brief you wrote first.** If a shot is beautiful
   but off-brief, it belongs to a different video.

## Step 1 — Write the direction brief

Before any prompt or timeline, fill this in (one page maximum):

```markdown
Project: <title, format 9:16/16:9, duration, platform>
Song/track: <BPM, key, structure with timestamps>
Primary genre family: <one>   Accent family: <at most one>
Palette: base / accent / danger-accent, with hex values
Light: single source or diffuse? hard or soft? bloom/grain/halation?
Texture: film grain, clean gloss, halftone, VHS, none
Subjects & motifs: recurring objects/figures that carry identity
Motion: camera language (drift, push, orbit, locked), speed rules
Editing grammar: cut style, transition policy, caption policy
Avoid list: the five things that would break this look
References: 3–6 clips/stills, each annotated with what to take from it
```

Annotating references matters: "like this" is unusable; "the gold-on-black
macro inserts from this, not its typography" is a direction.

## Step 2 — Pick a genre family (primary + one accent)

Named genres are complete presets: palette, texture, lighting, and subject
matter arrive as a unit. Families to choose from (mixing more than two
families in one piece almost always dissolves the look):

| Family | Character | Typical ingredients |
| --- | --- | --- |
| Ethereal / divine | weightless, holy, glowing | halos, god-rays, clouds, bone white, gold, bloom |
| Hyperpop / Y2K-cyber | glossy, chrome, neon | candy color, liquid metal, iridescent bokeh, blue sky |
| Dark / occult | high contrast, ominous | candlelight, sepia/black, grain, gothic or archival imagery |
| Retro / print | flat, graphic, nostalgic | halftone, riso misregistration, collage, limited palette |
| Organic / textural | tactile, macro, wet | cells, woven fiber, fruit, water, extreme close-up |
| Systemic / data | gridded, schematic | numbers, mazes, node graphs, heatmaps, pixel/8-bit |
| Cultural / kitsch | loud, referential | devotional kitsch, sticker-bomb, trading-card framing |

Worked pairing (the angelcore / cloud-trance brief): primary **ethereal**,
accent **hyperpop**. Palette: near-black void `#05060a` and bone white
`#f4f1ea` as bases; molten gold `#ffb24d` to ember `#ff7a18` as the one warm
light in dark frames; iridescent violet/cyan/magenta (`#8a6bff`, `#4fc3ff`,
`#ff6ad5`) only in bright frames; a single red `#ff2a2a` reserved for one or
two shock cuts. Gold and iridescence never share a shot. Light: darkness
pierced by one warm source, crystalline bokeh and bloom in bright passages,
grain + slight chromatic aberration on dark frames, clean gloss on bright
ones. Motion: slow drift/push/orbit, particles rising; speed only at drops.

Adapt the numbers to the project; keep the structure — bases, one accent per
shot, a reserved danger accent, explicit light and motion rules.

## Step 3 — Map the song and plan shots per section

Mark intro/verse/drop/bridge/outro with timestamps. Assign each section a
genre lean, a grammar, and shot ideas:

| Section | Lean | Grammar | Example shots |
| --- | --- | --- | --- |
| Intro | ethereal, near-black | slow push, no cuts | ember bloom in void, dust rising |
| Verse | dark macro | hard cuts every 2 beats | key, eye, gear, water drop on black |
| Drop | hyperpop bloom | speed-ramp in, cut on the one | chrome figure, iridescent bokeh, ascension |
| Bridge | weightless | one held shot, single color-pop | clouds + halo, red accent once |
| Drop 2 | intensify drop | flash blooms on transients | wings open, glitter burst |
| Outro | cold calm | slow fade | crystal dissolving, ember dying |

### Beat math

```text
seconds_per_beat = 60 / BPM
frames_per_beat  = fps * 60 / BPM
bar (4 beats)    = 4 * 60 / BPM seconds
```

Example at 138 BPM, 30 fps: beat = 0.4348s = 13.04 frames; bar = 1.739s =
52.2 frames; 8-bar phrase = 13.91s. In a programmatic editor, snap every
sequence start to a beat function rather than eyeballing frames:

```ts
const beat = (n: number) => Math.round(n * (60 / BPM) * FPS);
```

Rounding accumulates: compute each cut from its absolute beat number, never
by adding rounded durations.

## Step 4 — Editing grammar

Techniques that recur in strong short-form music edits; pick the subset your
brief uses and apply consistently:

1. **Beat-locked hard cuts** in tempo sections; dissolves only where the
   music breathes (intro/bridge/outro).
2. **Hero-on-black macro inserts:** one sharp object centered in negative
   space, held 1–2 beats. A rhythmic montage of these carries verses.
3. **Bloom/flash reveal:** a white or ember bloom blows out on a transient
   and resolves into the next shot.
4. **Color-pop on monochrome:** a passage in black-and-white, one colored
   element punching through on the downbeat.
5. **Speed-ramp into the drop:** slow to fast across the last bar, hard cut
   to tempo on the one.
6. **Lyric keyword captions** (lyric/talking sections only): all-caps, one
   or two words in the accent color, synced to the vocal.
7. **Reaction picture-in-picture** belongs to commentary/explainer edits,
   not the music video itself.

Do-nots: crossfades in tempo sections; more than one accent per shot; shots
held past their musical phrase; visible platform UI chrome (crop it out —
borrowed footage often carries like buttons and counters); mixed aspect
ratios in one timeline; readable generated text unless typography is the point.

## Step 5 — Generation prompts that hold the look

Write presets per mood, not per shot, so selects cohere. Structure:
`subject + palette/light from the brief + texture + camera motion + global
suffix` (aspect, cinematic, grain, no text, no watermark). Examples in the
angelcore brief:

- Divine void: "single molten-gold ember bloom rising in an infinite
  near-black void, one warm light source, weightless dust, high contrast"
- Macro hero: "extreme macro of an antique brass key centered on pure black
  negative space, razor-sharp, single rim light"
- Crystalline bloom: "iridescent violet-cyan-magenta crystalline bokeh,
  glittering refraction, heavenly glow, soft focus"
- Candy-cyber portrait: "candy-pink-haired figure, glossy chrome accents,
  bright blue sky, clean gloss, saturated"
- Winged ascension: "winged figure ascending into clouds, halo, bone-white
  and gold, volumetric god-rays, soft"

Generate 6–10 per preset, keep 2–3. For motion, animate stills or generate
short clips with the brief's camera language stated explicitly; models
default to a slow push if not told otherwise. Keep color discipline in the
prompt only when generating standalone stills — when a measured grade/LUT
will be applied downstream (see taste-distillation/application), generate
neutral and let the grade supply color.

Rights and honesty: do not imitate a living artist's likeness or a specific
copyrighted video shot-for-shot; genre and mood are fair game, identity is
not. Disclose AI-generated footage where platforms require it.

## Step 6 — Assemble, grade, review

Pipeline order: direction brief → song map → generate selects → beat-cut
assembly (re-encode at exact boundaries; stream-copy cuts snap to keyframes
and destroy sub-second rhythm) → overlays/lyrics/blooms in the composer →
grade to the brief palette → pacing pass → export per platform.

Review rubric, scored per section: palette discipline (one accent?), cut
placement (on beats?), motion language consistent?, motifs recurring?,
anything off-brief that is merely pretty? Fix by replacing shots, not by
adding effects. Export checks: aspect and safe zones, no UI chrome, audio
loudness for platform, cover frame chosen deliberately.

## Pitfalls

- Deciding taste at the end, after generations were already guesses.
- Three genre families and five accents: coherence dissolves.
- Cutting to footage highlights instead of the waveform.
- Keeping every generation because it cost money — sunk cost is not taste.
- Prompts that describe a different video each time (no presets, no suffix).
- Reviewing on a timeline thumbnail instead of full-screen with sound.

## Verification gate

- [ ] One-page brief exists before generation: genre, palette, light, motion, avoid list
- [ ] Primary + at most one accent family; one accent color per shot
- [ ] Song mapped; shot plan per section; cuts snapped to absolute beats
- [ ] Prompt presets derived from the brief; selects ruthlessly culled
- [ ] Review scored against the brief; off-brief shots replaced
- [ ] Export checked full-screen with sound; rights/disclosure handled

## Reference

Detailed material: `references/genre-taxonomy.md` — read it when implementing or reviewing in depth.
