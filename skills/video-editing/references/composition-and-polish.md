# Composition, Generated Assets, and Final Polish

## Programmable composition (Remotion-style)

Use for repeatable graphics across a series: lower thirds, animated captions, data overlays, branded intros/outros, countdowns. Components take props (title, name, values) and render deterministically frame-by-frame.

```tsx
// shape: composition with sequences
<Composition id="LowerThird" component={LowerThird} durationInFrames={150} fps={30} width={1920} height={1080} />
```

Render: CLI render to MP4, or render overlay with alpha (ProRes 4444 / WebM alpha) to composite in timeline editor. Caption animation word-by-word from transcript timestamps for shorts. Keep brand tokens (fonts, colors) in one theme file shared with other media.

When not to: one-off feel-driven edits, complex color work, multicam — timeline editor wins.

## Generated assets

- **Voiceover:** ElevenLabs-class TTS; script written for speech (short sentences, numbers spelled for pronunciation), voice licensed/consented, pacing matched to picture, loudness matched to dialogue.
- **Music/SFX:** generated (fal.ai-class) or licensed library; check commercial terms; bed under dialogue -18 to -24 LUFS relative; transitions whooshes sparingly.
- **Generated visuals:** b-roll gaps, backgrounds, illustrations; disclose AI elements per platform policy; never fabricate real-event footage.
- **VideoDB generative audio** where already in that pipeline (see videodb skill).

## Timeline polish (Descript/CapCut/Resolve/Premiere)

Descript: transcript-based cutting, filler-word removal (review each — some fillers are natural), studio sound. CapCut: fast social edits, captions, effects — watch template clichés. Resolve: color grading, Fusion effects, Fairlight audio. Premiere: ecosystem/plugins, team workflows. Polish pass order: structure lock → audio mix → color → captions final check → export QC.

## Color basics

Correct before grade: exposure, white balance, skin tones. Match cameras with reference frames. LUTs as starting points at partial strength, not one-click looks. HDR sources tone-mapped deliberately for SDR delivery. Check on calibrated-ish display + phone.

## Fusion/effects presets (Resolve)

Node-based effects (bloom, RGB fringe, halo/glow) as reusable presets: build restrained starting points, tune per shot, render-check stills + motion. Provenance/licensing: only use presets you created or are licensed for; document parameters. Blown highlights, channel remapping artifacts, and translated borders are typical preset failure modes — visual review at 100% before production use. Installers/scripts for presets run only from trusted sources, reviewed before execution.

## Social reframing detail

Subject-aware crop/tracking over center crop; captions inside safe zones (avoid top/bottom 15% UI areas); hook frame/first 2 seconds designed, not accidental; loop point for shorts where relevant. Export per platform spec; check muted autoplay comprehension (captions carry meaning).

## QC checklist

Watch full export at delivery size with sound · dialogue intelligible on phone speaker · loudness in range, no clipping · captions accurate/synced/in safe zone · no private content in frame · color consistent across cuts · export codec/resolution/fps correct · thumbnail/poster chosen · metadata/title/description ready.

## Caption craft

Timing to speech (not fixed durations), line breaks at phrase boundaries, ≤42 chars/line, two lines max, speaker identification where needed, sound cues for accessibility captions ([laughter], [door slams]) in SDH track. Styled captions for social: high contrast, safe zones, word-highlight animation optional. Proof names/numbers/technical terms against transcript + audio.

## Thumbnail and title

Thumbnail: one subject, expressive frame or composed graphic, 3–4 words max, readable at mobile size, honest to content. Title: specific promise, front-loaded keywords, no clickbait the video doesn't pay off. A/B variants where platform supports.

## Delivery specs matrix

YouTube 16:9 1080p/4K H.264/AV1 upload high bitrate · Shorts/Reels/TikTok 9:16 1080×1920 ≤60s (or platform current) · X/Twitter 16:9 or 1:1, captions burned · LinkedIn 16:9/1:1 captions essential · Podcast video 16:9 + audio-only export loudness -16 LUFS · Archive master ProRes + project files + EDL.

## Review workflow

Rough cut (structure) → fine cut (pacing) → picture lock → audio mix → color → captions → QC export. Review links with timecode comments; change list consolidated before each revision round; version numbers on exports; no silent replacements of approved cuts.
