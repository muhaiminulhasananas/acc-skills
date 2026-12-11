---
name: remotion-best-practices-media
description: Use when a Remotion video needs images, video clips, audio, music, voiceover, fonts, or captions — Phase 3 of remotion-best-practices: assets in public/ via staticFile(), Remotion media components, font loading, audio trimming and volume, and captions. Do NOT use for animation timing (use the animate phase) or for rendering (use the render phase).
---

# Media (Remotion Best Practices, Phase 3)

Put pictures, clips, music, and words into the video — loaded the way Remotion's frame-by-frame renderer needs them, so no frame is ever blank or flickering.

## Inputs

- The scene list and composition registrations from the create phase.
- The assets the user has: images, video clips, audio/music files, fonts, subtitle files. Each asset's path and what it is for. Missing assets are flagged `[NEED: ...]`, never invented.
- The audio plan: music, voiceover, sound effects, and where each starts, ends, and ducks under speech.

## Steps

1. **Put every file in `public/` and reference it with `staticFile()`.** `staticFile("logo.png")` resolves to `public/logo.png`. Never use relative import paths or absolute filesystem paths for media — they break when the project renders on another machine. Remote URLs may be passed directly, but prefer local files for anything the render must not wait on. Preload remote assets with `@remotion/preload` (`preloadVideo`, `preloadAudio`) for smoother playback.
2. **Use Remotion's media components, never bare HTML tags.** Bare `<img>` and `<video>` tags cause flicker and black frames because nothing guarantees the asset is loaded before the frame is captured. Use `<Video>` and `<Audio>` from `@remotion/media`, `<CanvasImage>` for images, and `<AnimatedImage>` for GIFs, APNG, WebP, or AVIF. For video files where frame accuracy matters, use `<OffthreadVideo>` from `remotion` — it extracts frames via FFmpeg and is more reliable and seek-accurate than the in-thread player.
3. **Trim and place clips by frames.** Place a clip inside a `<Sequence>` to delay its start. Trim with `trimBefore` / `trimAfter` (frames of the source to cut), expressed in terms of `fps` (`trimBefore={4 * fps}`). Set `playbackRate` to change speed and `loop` to repeat. If the composition is primarily a timeline of clips, give every clip that should be edited independently its own authored JSX node.
4. **Shape audio as a function of frame.** Put music and voiceover in `<Audio src={staticFile("music.mp3")} />`. Fade volume with a frame function: `volume={(f) => interpolate(f, [0, 30], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}` — the function receives the frame relative to the audio start. Use the same pattern for fade-out and for ducking music under voiceover. For an AI-generated voiceover, generate the audio first (ElevenLabs TTS is the documented path), place the file in `public/`, and derive the scene duration from its length with `calculateMetadata` — never guess the duration.
5. **Load fonts the Remotion way.** Use `@remotion/google-fonts` (`loadFont()` from e.g. `@remotion/google-fonts/Inter`) for Google fonts, or `@remotion/fonts` `loadFont()` with `staticFile()` for local font files. Do not rely on CSS `@import` of font CDNs — the font may not be available during rendering. For Bengali text, pick a font that actually ships Bengali glyphs and verify it with a still render of the title frame before the full render.
6. **Add captions as data, not as burned-in guesses.** When the video needs subtitles, work from a real transcript or SRT file: import or transcribe it first, then render caption lines as frame-driven text (one line per Sequence window, timed from the transcript). Never invent caption wording — captions come from the transcript, and a missing transcript is flagged `[NEED: transcript]` instead of guessed.

## Return contract

Return to the coordinator:

- `assets:` each asset used (file, where it lives, which component references it).
- `audio_plan:` each audio track (file, start frame, trim, volume shape, ducking).
- `fonts:` each font loaded and how (Google Fonts package or local file).
- `needs:` any `[NEED: ...]` assets or transcripts the user must supply.
- `captions:` the caption source and timing, or `[NEED: transcript]`.

## Rules

- Bare `<img>` / `<video>` tags are never used in Remotion code — only Remotion media components.
- Every media reference goes through `staticFile()` (local) or a direct remote URL — never a relative or absolute filesystem path.
- Audio volume is always a function of frame, never a fixed value the user hoped would fade.
- Never invent a photo, clip, voiceover line, or caption. A missing asset is flagged `[NEED: ...]`.
- Do not render anything in this phase. Rendering belongs to the render phase; this phase prepares media so the render has nothing to wait on.
