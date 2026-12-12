---
name: video-editing
description: "Edit real footage end to end: organize and transcribe raw capture, make deterministic cuts with FFmpeg, compose overlays and motion graphics programmatically (e.g. Remotion), generate voiceover/music/SFX assets, reframe for social formats, and polish in a timeline editor. Use for vlogs, tutorials, demos, and cutting long recordings into shorts."
---

# Video Editing

This is editing existing footage, not generating video from prompts. The craft is structure first, tools second: decide what the viewer should feel and know at each minute, then let deterministic tools execute the cuts precisely.

## Pipeline overview

1. **Capture/ingest** — gather raw footage, note resolution/frame rate/audio sources.
2. **Organize** — transcribe, log selects, build an edit decision list (EDL).
3. **Deterministic cuts** — FFmpeg executes trims/concats exactly.
4. **Composition** — overlays, captions, motion graphics, reframing.
5. **Generated assets** — voiceover, music, SFX, b-roll where footage has gaps.
6. **Polish** — final pass in a timeline editor (Descript, CapCut, Resolve, Premiere) for feel: pacing, audio mix, color.

Skip stages the project doesn't need; a tutorial may go straight from EDL to captions to export.

## Organize before cutting

Transcribe speech (Whisper or the editor's built-in) and work from the transcript: mark selects by timestamp, find the strongest opening line, note dead air and repeats. An EDL as a simple table — `start, end, label, purpose` — is the contract every later step executes. Editing from the transcript is faster and more ruthless than scrubbing timelines.

## FFmpeg: the deterministic layer

Extract a segment (stream-copy for speed when keyframes allow, re-encode for frame accuracy):

```bash
ffmpeg -ss 00:01:23 -to 00:02:05 -i raw.mp4 -c copy clip1.mp4        # fast, keyframe-bound
ffmpeg -ss 00:01:23 -to 00:02:05 -i raw.mp4 -c:v libx264 -c:a aac clip1.mp4  # frame-accurate
```

Batch-cut from the EDL with a small script reading `start,end,label` rows. Concatenate same-format clips with the concat demuxer and a file list. Make proxies (720p, lower bitrate) for smooth editing of 4K footage, and extract audio (`-vn -c:a pcm_s16le`) for transcription. Normalize loudness to a target (e.g. `loudnorm=I=-14:TP=-1.5:LRA=11` for social platforms) so the final mix isn't a volume rollercoaster.

Detection helpers: scene-change detection (`select='gt(scene,0.3)'`) to find cut points in long recordings; silence detection (`silencedetect=noise=-35dB:d=0.8`) to auto-trim dead air — review its choices, because dramatic pauses are also silence.

## Composition

Programmable composition (Remotion or similar) shines for repeatable graphics: lower thirds, animated captions, data overlays, branded intros — rendered from data, consistent across a series. Use the timeline editor instead for one-off, feel-driven work. Captions are not optional for social: burn in or sidecar (SRT/VTT) depending on platform, styled readable on a phone, timed to speech.

## Generated assets

Voiceover (ElevenLabs etc.) for narration the footage lacks; generated music/SFX for beds and transitions; generated visuals only where they don't pretend to be real footage. Match levels under dialogue (music ~ -18 to -24 LUFS relative), and check licensing/terms for commercial use. Disclose AI-generated elements where platform policy requires it.

## Reframing for social

16:9 → 9:16 by center-crop (`crop=ih*9/16:ih`) works only when the subject is centered. For talking heads off-center or multi-person shots, use subject-aware reframing (tracking crop, or a service like VideoDB's reframe) or a blurred-background pillarbox. Check the crop at several timestamps, not just the first frame — subjects move. Keep captions and faces inside platform safe zones (top/bottom UI overlays eat ~15% each).

## Highlights from long recordings

Transcribe → search the transcript for quotable moments, topic shifts, and energy peaks → cut 3–5 candidate shorts → hook in the first 2 seconds (the payoff line first, context after) → captions → export per platform. A short that needs the long video's context to make sense isn't a short yet.

## Verification gate

- Watch the export end-to-end at delivery size (phone for vertical), sound on.
- Audio: dialogue clear, loudness in platform range, no clipping, music under speech.
- Captions accurate (names, numbers) and in sync.
- No accidental content in frame: notifications, private tabs, bystanders who didn't consent, license plates/screens with personal data.
- Export settings match destination (resolution, frame rate, codec, aspect).

## Pitfalls

- Cutting before structuring: pretty clips, no story.
- Stream-copy trims landing on wrong keyframes, leaving half-seconds of the previous scene.
- Auto-cutting all silence and destroying comedic/dramatic timing.
- Music mixed for headphones that buries dialogue on phone speakers.
- Reframing without checking subject position across the whole clip.

## Reference files

- `references/ffmpeg-recipes.md` — trim/concat/proxy/audio/reframe/detection/export recipes
- `references/composition-and-polish.md` — Remotion-style composition, generated assets, color, Fusion presets, QC
- `references/workflow-examples.md` — shorts pipeline, tutorial, vlog, demo, EDL example

## Tool selection table

| Job | Tool |
|---|---|
| Deterministic cuts/concats | FFmpeg from EDL |
| Transcript-based restructuring | Descript / transcript + EDL |
| Repeatable branded graphics/captions | Remotion-style composition |
| Color, multicam, finishing | Resolve/Premiere |
| Fast social edit | CapCut |
| Voiceover/music/SFX generation | ElevenLabs/fal.ai-class services |
| Subject-aware reframe/search | VideoDB (see videodb skill) |
| Screen demo capture | Playwright recording (see ui-demo skill) |

## More patterns

### Audio editing depth

Dialogue first: intelligibility > music > effects. Room tone under cuts to avoid silence holes. J/L cuts (audio leads/lags picture) for natural conversation. De-essing, EQ (high-pass rumble, presence), compression gentle. Stereo width for music, mono-compatible dialogue centered. Peak ceiling -1.5 dBTP, loudness per platform (-14 LUFS social, -16 podcasts/web, broadcast specs where applicable). Headphone + phone speaker + laptop speaker checks.

### Multicam and sync

Sync by timecode/waveform clap; multicam timeline angle switching on speaker/action; cutaways (hands, screen, audience) to hide edits; matched color/exposure across angles before creative grade. Audio from best mic, others muted (room blend only if intentional).

### Screen recording polish

Zoom to action, cursor emphasis, keystroke overlays where instructive, hide notifications/personal data, consistent window size, 60fps for smooth motion where platform supports. Speed-ramp waits; chapter markers; captions.

### Archival and project hygiene

Project folder: raw/ (untouched), proxies/, assets/ (licensed, with license notes), project files versioned, exports/ dated, EDL/scripts in git where applicable. Backup raw before editing; checksum archive copies. Naming: `YYYY-MM-DD_project_vNN`. Deliverables + project archive handed over per agreement.

### Rights and consent

Music/footage/fonts licensed for the use; people on camera consented (releases for commercial); locations/trademarks considered; AI-generated elements disclosed per policy; captions/accessibility included. Editing skill doesn't override rights — flag unclear assets before publish.
- `references/layers-and-checkpoints.md` — layer discipline, editor/DAW checkpoints, exact FFmpeg forms, generated-asset APIs, platform formats, Fusion bundle provenance
- `references/fusion-presets.md` — building your own Fusion presets
