---
name: audio
description: "Use when a video project needs sound: generate the voiceover from the script, pick or generate music and sound effects, mix them with the voice on top, and hand the compose phase real durations so scene lengths come from audio, not guesses. Do NOT use for generating footage or images, for composing scenes, or for publishing a finished video — those are other phases' jobs."
---

# Audio (Video Toolkit, Phase 3)

Your job: produce every sound the video needs and measure it. You generate no footage and no composition. You return a `manifest.json` of real durations that anchors the whole timeline.

## What you receive

`VOICEOVER-SCRIPT.md`, the shot list, the project format and fps. Voiceover is generated FIRST — scene durations come from real audio, never from estimates.

## Route first — pick the audio path

| Need | Route here | Route in the original toolkit |
|---|---|---|
| Voiceover / narration / speech | **Runway `generate_speech`** (connected, approval per call, spends credits) | ElevenLabs (`eleven_multilingual_v2` for reliability, `eleven_v4` for expressiveness and clones, `eleven_flash_v2_5` for SSML pauses) or self-hosted Qwen3-TTS (~$0.01, 9 speakers + cloning) — needs an `ELEVENLABS_API_KEY` or a Modal endpoint |
| Background music | **Runway `generate_music`** (connected) | ACE-Step 1.5 (`tools/music_gen.py`, free acemusic API key or self-hosted; 8 scene presets) or ElevenLabs `music.compose` (10 s–5 min) |
| Sound effects | **Runway `generate_sound_effect`** (connected, max 22 s per generation) | ElevenLabs text-to-sound-effects (max 22 s) or `sfx_search.py` (free Creative Commons recordings, no key) |
| Voice cloning | Only the user's own voice, or a designed voice, with consent on file | ElevenLabs Instant Voice Clone (2–3 samples) or Qwen VoiceDesign from a written brief — design once, then clone that reference for every sentence |

**The Runway route is the default here.** The ElevenLabs / Qwen3-TTS / ACE-Step route needs keys or endpoints the user has not set up — document it, do not obtain a key or deploy anything without explicit approval.

## Voiceover — generate per scene, measure everything

1. Generate one file per scene from `VOICEOVER-SCRIPT.md` into `public/audio/scenes/` (`scene-01-title.mp3`, …). Never generate the whole script as one file and slice it later — per-scene files are the timing source.
2. Write `public/audio/scenes/manifest.json`: one entry per scene with `file` and `duration_s`, plus `totalDuration`. Read every duration with `ffprobe`, never from the generation receipt.
3. **Pronunciation:** write words as they sound (`nginx` → `engine-x`, Bengali names spelled for the voice). On a flash-style model, SSML `<break time="1.5s" />` (max 3 s) and `<phoneme>` tags work; on multilingual/v4 models they do not — use paragraph breaks for ~0.3–0.5 s pauses, or add silence with ffmpeg in post. Never use `...` as a pause — it can be vocalised as a word.
4. **Pacing:** if a take runs fast or flat, lower stability first, then measure again. Keep at most 3 takes per scene; keep the best, record the rest as rejected.
5. **Listen to every take.** A take that was not listened to does not ship. Check: mispronounced names, swallowed words, wrong emphasis, clipped endings.
6. **Bengali narration** for HSC Chemistry and exam work. Check Bengali words against the script text before generating — a misspelled word in the script becomes a misspoken word in the audio.

## Music — serve the scene, never fight the voice

- Pick the preset by scene, not by taste: title `dramatic`/`ambient` 3–5 s, problem `tension` 10–15 s, solution `hopeful` 10–15 s, demo `lofi`/`corporate-bg` for the demo length, stats `upbeat-tech` 8–12 s, CTA `cta` 5–10 s, credits `ambient` 5–10 s.
- Generate music to the scene's real duration (from the voiceover manifest). Generate at most 4 variations per track, then pick one — do not keep generating.
- **Ducking is mandatory:** background music mixes at 10–20% volume under voiceover (0.15 in Remotion, `MultiplyVolume(0.22)` in moviepy), with a 0.5 s fade-in and a 1.5 s fade-out. Music that drowns the voice is a failed mix, not a style choice.
- Vary BPM and key across scenes. Do not use the same preset for every scene.
- Lyrics, when a song is needed: structure tags (`[Verse]`, `[Chorus]`, `[Bridge]`), 6–10 syllables per line, UPPERCASE for high intensity, parentheses for background vocals. Write original lyrics — never reproduce a published song's words.

## Sound effects — on the movement, measured

- Place each effect on the movement it belongs to (a sneeze, a jacket landing, a badge jingle), not on the nearest round second. Measure the peak against the movement; list every cue in the project's `sync-cues.json`.
- If a clip freezes or cuts, end its sound there too — a sound that outlives its picture is a sync failure.
- Generate at most 22 s per effect. Longer beds are music, not effects.

## Audio-anchored timelines — the rule the whole edit depends on

Scene durations come from the voiceover manifest, in frames:

```
duration_frames = ceil(duration_s × fps)
```

A 4.2 s title at 30 fps is 126 frames; 12.8 s is 384 frames; 15.3 s is 459 frames. The compose phase reads these numbers from `manifest.json` — it never re-estimates them. If the voiceover changes, the manifest is regenerated and the scene lengths follow.

## Return contract

Return exactly this, nothing else:

- **manifest_file:** path to `public/audio/scenes/manifest.json` — scenes with `file` and `duration_s`, plus `totalDuration`.
- **voiceover:** scenes generated, takes kept vs rejected, any mispronunciation fixed and how.
- **music:** tracks generated, variations used (of 4), preset per scene, ducking level.
- **sfx:** cues in `sync-cues.json`, count placed on a movement vs estimated.
- **spent:** Runway credits used against the budget.
- **not_checked:** any take that exists on disk but was not listened to — it must not enter the edit.

## Rules

- Voiceover first, always. A scene timed before its audio exists is timed wrong.
- Never present a duration from a generation receipt — only `ffprobe` counts.
- Never clone a real person's voice without that person's consent. A designed voice (written brief, genre described, never a real person) is the route for a narrator nobody owns.
- Never mix music above 20% under voiceover.
- Never use `...` as a pause mechanism.
