# Visual Genre Taxonomy (taste reference)

Named genres are prompt-and-grade presets: choosing one inherits palette,
texture, lighting, and subject matter as a unit. Pick **one primary** and
**at most one accent** per piece (or per section, with deliberate contrast).
Names below are working vocabulary, not canonical IDs — spellings vary by
source library; families are the durable layer.

## Families and members

### Ethereal / divine — weightless, holy, glowing, soft
spiritualism (halos, god-rays, devotional iconography) · glacial folk
(cold blue + bone white, crystalline, calm) · beacons (single light in
darkness) · zen core (empty space, stillness) · fairy tale (storybook
enchantment) · cozy blanket (warm tactile soft-focus)

### Hyperpop / Y2K-cyber — glossy, chrome, neon
cyberdelia (saturated melting digital) · acid house (rave graphics, acid
color) · acid-toned painterly warp · neo-aggressano (maximal clashing
hyperpop) · new liquid (wet chrome, liquid metal) · pixel/8-bit (dithered
retro digital) · candy-cyber portrait (pink hair, chrome, blue sky)

### Dark / occult — high contrast, ominous, grain
dark academia (candlelit, sepia, gothic) · smoke nostalgia (hazy faded
memory) · propaganda-poster red/black · abstract tech (cold schematic) ·
micro-organic dark forms · hero-on-black macro (single object, black void)

### Retro / print — flat, graphic, nostalgic
retro surfers (sun-faded 60s–70s) · art deco (geometric gold symmetry) ·
adventure pulp (comic covers) · classic advertising (mid-century) ·
magazine collage (cut-paper editorial) · bumper stickers (sticker-bomb
kitsch) · riso print (limited palette, halftone, misregistration) ·
azulejo tile print · factory pomo (industrial graphic)

### Organic / textural — tactile, macro, wet
microbiology core (cells, petri textures) · weaving patterns (fiber,
interlace) · fruitage retro (glossy still-life) · pacific punk wave (wet
oceanic graphic) · shape design (bold flat forms) · colour fusion
(gradient color-fields)

### Systemic / data — gridded, generative, schematic
numbers (numeric typography) · mazes · code web (node graphs) · heatmap ·
blueprint/builds · multilayer (stacked transparency) · scrapbooking
(layered ephemera)

### Cultural / kitsch — loud, specific, referential
catholic kitsch (gilded devotional) · Latin-American vernacular graphic ·
East-Asian retail pop · battle of culture (clashing motifs) · premium
brands (luxury packaging) · trading-card collectibles · Americana
suburbia/preppy · carnival maximalism · soft-club portrait

## Using a genre as a preset
1. Match genre to the section's emotional job (see shot-plan table in SKILL.md).
2. Translate to a generation prompt: palette + texture + subject + light +
   camera motion + global suffix (aspect, cinematic, grain, no text).
3. One accent color per shot; generate 6–10, keep 2–3.
4. Never mix more than primary + accent in one section.
5. When a measured grade will be applied downstream, strip color language
   from prompts and let the pack supply it (taste-distillation/application).

## Pairings that work (examples)
- Ethereal + hyperpop: holy light and crystalline bloom punctuated by
  chrome/neon — the angelcore/cloud-trance brief.
- Dark/occult + retro/print: candlelit grain with halftone poster graphics.
- Organic + systemic: macro biology under data overlays (heatmap, grids).
- Glacial folk alone: cold minimal outro/ambient pieces.
Pairings fail when both families demand the accent role in the same shot;
assign each family its sections or its layer (subject vs background).

## Reference annotation template
```text
Reference: <clip/still, timestamp>
Take: <palette / light / texture / motion / subject — be specific>
Leave: <typography / UI chrome / subject matter not wanted>
Maps to: <section of the song/piece>
```
Unannotated references produce arguments; annotated ones produce direction.

## Beat-mapped production example (138 BPM track, ~2:05)

Constants: beat 0.4348s; at 30fps 13.04 frames/beat, bar 52.2 frames,
8-bar phrase 13.91s. Structure intro → verse → drop → bridge → drop → outro.

| Section | Lean | Grammar | Shots |
| --- | --- | --- | --- |
| Intro | ethereal, near-black | slow push, no cuts | ember bloom, gold shaft, dust rising |
| Verse | dark macro hero-on-black | hard cuts every 2 beats | key, eye, gear, water drop, petal |
| Drop | hyperpop crystalline | speed-ramp in, cut on the one | candy-pink figure, chrome, iridescent bokeh, ascension |
| Bridge | spiritualism, weightless | one held shot, color-pop | clouds + halo, single red accent |
| Drop 2 | intensified drop | flash blooms on transients | wings open, glitter burst, light leaks |
| Outro | glacial folk | slow fade to black | crystal dissolving, ember dying |

Prompt presets for this brief (append global suffix: 9:16, vertical,
cinematic, film grain, volumetric light, no text, no watermark):
- Divine void / macro hero / crystalline bloom / candy-cyber portrait /
  winged ascension / cold outro — full texts in SKILL.md step 5.
Generate 6–10 per preset, keep 2–3; animate stills or generate short clips
with slow camera language stated.

## Assembly recipes
```bash
# Reframe landscape/raw to 9:16 center crop
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" v.mp4
# Cut exactly N beats (2 beats at 138 BPM = 0.8696s) — re-encode for accuracy
ffmpeg -i in.mp4 -t 0.8696 -c:v libx264 -c:a aac beat2.mp4
# Concatenate selects (same codec/params required for stream copy)
for f in selects/*.mp4; do echo "file '$f'"; done > concat.txt
ffmpeg -f concat -safe 0 -i concat.txt -c copy verse.mp4
# Strip capture UI chrome (crop top/bottom bands; verify per source)
ffmpeg -i reel.mp4 -vf "crop=iw:ih-300:0:150" clean.mp4
```

## Programmatic composition skeleton (Remotion shape)
```tsx
const FPS = 30, BPM = 138;
const beat = (n: number) => Math.round(n * (60 / BPM) * FPS);
// Verse: macro inserts, hard cut every 2 beats
<Sequence from={beat(0)} durationInFrames={beat(2)}><Video src="/selects/key.mp4" /></Sequence>
<Sequence from={beat(2)} durationInFrames={beat(2)}><Video src="/selects/eye.mp4" /></Sequence>
// Drop: crystalline bloom + flash on the one
<Sequence from={beat(8)} durationInFrames={beat(16)}><Video src="/selects/crystalline.mp4" /></Sequence>
<Sequence from={beat(8)} durationInFrames={beat(1)}><Bloom /></Sequence>
```
Bloom/flash: radial gradient, screen blend, opacity keyframed 0→1→0 over
~12 frames. Render with the composition tool's CLI; bind the audio track;
export per platform with cover frame chosen deliberately.

## Pipeline layering
Direction (this skill) → song structure map → b-roll generation → beat-cut
assembly → composition/overlays/lyrics → motion timing (easing, particles,
transitions) → transition audio (risers/impacts) → grade + pacing → platform
versions/captions/cover. Skipping the direction layer makes every later
layer guess; skipping review against the brief makes taste drift invisible.

## Caption and typography rules by family
- Ethereal/hyperpop lyric sections: all-caps, keyword highlight in accent,
  synced to vocal; pure visualizers carry no captions.
- Retro/print: typography is part of the genre — halftone, poster type,
  collage labels — but generated text garbles; set type in the composer.
- Systemic/data: numeric/mono type as texture; keep real data honest if
  numbers imply facts.
- Dark/occult: sparse serif or archival type, low frequency, high contrast.

## Sound-design pairing
Transition risers/impacts sell beat cuts; bloom flashes pair with transient
hits; bridge holds breathe with pad swells; outro fades audio and image
together. Generated transition audio is an ingredient, not the track; the
track's own arrangement remains the timeline authority. Loudness-normalize
exports per platform and check on phone speakers — sub-heavy mixes vanish.
