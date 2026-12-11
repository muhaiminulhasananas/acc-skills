---
name: money-printer-turbo-audio
description: "Use when the money-printer-turbo pipeline needs its audio phase — narrating the script, mixing background music under the voice, and writing the captions file with real measured timestamps. Triggers inside the pipeline only, after phase 1 hands over a script (and phase 2, when footage coverage depends on the narration length). Do NOT use for a voice note with no video attached (use spoken-audio), for multi-voice dialogue (use generate_podcast), or for music alone with no narration (the music still needs a video timeline to mix against)."
---

# Audio (money-printer-turbo phase 3)

Narrate the script, mix the music under the voice, and write captions from measured time. Output is audio plus a captions file — never a guess at the duration.

## Inputs

- `<run>/script.md` from phase 1.
- The user's own audio file, when he supplied one (it replaces TTS and still gets a captions pass).
- The user's own music file, when he supplied one.

## Steps

1. Generate the narration from the script text with spoken-audio, in the video language and the channel voice; refuse to continue when no usable narration exists, unless the user confirms intentional silence in writing with a reason.
2. Measure the real narration file with `ffprobe` and record the measured duration in `<run>/audio.md`. The measured duration — never the phase-1 estimate — sets the footage coverage target for phase 2 and the clip count for phase 4.
3. Write the captions in `<run>/captions.srt`: one cue per script section, start and end from the measured narration timing (section boundaries from the narration segments, or word timings when the TTS provider returns them). A cue that does not match the spoken words is rewritten, not shipped.
4. Pick the music: the user's own file first; otherwise a CC0/CC-BY track with its licence, creator, and source URL recorded in `<run>/audio.md`. Never use the original's bundled songs — they carry a rights warning. When no licensed track is available, record `no music` and continue without it.
5. Mix the music under the narration: music at 0.2 volume (20%) under the voice, looped to the narration length, 3 s fade-out at the end. Verify the mixed file plays end to end and the voice stays audible in every section.
6. Write `<run>/narration.mp3` (or the user's audio file path), `<run>/bgm.mp3` (or `no music`), `<run>/captions.srt`, and `<run>/audio.md` (voice, measured duration, music source and licence, mix settings).

## Composition

- spoken-audio owns narration files and voice notes; generate_podcast owns multi-voice narration.
- claude-code-video-toolkit owns the voiceover budgets (takes per scene, re-roll caps) and routes paid voices through approval first.

## Return contract

- `narration.mp3`: a real file; measured duration recorded in `audio.md`.
- `captions.srt`: cues synced to the measured narration, in the video language, one cue per script section at minimum.
- `bgm.mp3`: a real file with licence recorded, or `no music` recorded with the reason.
- `audio.md`: voice used, measured narration duration, music source and licence, mix settings (music 0.2, fade-out 3 s).
- `status`: `ready` only for real files with measured durations; otherwise `blocked` with the exact missing piece named.

## Rules that never bend

- Never assemble audio without usable narration, unless the user confirmed intentional silence in writing.
- Never present an estimated duration as measured. Measure with `ffprobe`, then record the number.
- Never mix music above 0.2 under narration, and never skip the fade-out.
- Never use music without a recorded licence. A track with no licence is not used.
- Never write captions from the script's word count. Captions come from the measured audio.

## Example

Input: ShopExample medicine script, 4 sections, Bengali. Output: `narration.mp3` (30.8 s measured), `captions.srt` (4 cues, Bengali, synced to the measured section boundaries), `bgm.mp3` (CC0 ambient track from Freesound via Openverse, creator and licence URL recorded), `audio.md` (voice: spoken-audio Bengali narration; music 0.2, fade-out 3 s; voice audible in all 4 sections). A second run with no licensed music available returns `no music` with the reason and a video that still ships with narration only.
