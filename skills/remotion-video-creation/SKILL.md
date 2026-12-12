---
name: remotion-video-creation
description: Create videos programmatically with Remotion (React) — compositions, frame-driven animation and timing, sequencing and transitions, audio, captions, charts, images/GIFs/Lottie/3D, fonts, dynamic metadata, and rendering. Use when building or debugging a Remotion video, animation, caption track, or data-driven chart.
---

# Remotion Video Creation

## Core law: the frame is the clock
Every visual state must be a pure function of `useCurrentFrame()`. CSS animations, `setTimeout`, `Date.now()`, and third-party library animations desync from rendering and flicker. Express durations in seconds × `fps` from `useVideoConfig()`, and clamp interpolations (`extrapolateLeft/Right: 'clamp'`) unless overshoot is intended.

```tsx
const frame = useCurrentFrame();
const { fps } = useVideoConfig();
const opacity = interpolate(frame, [0, 0.5 * fps], [0, 1],
  { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
const scale = spring({ frame, fps, config: { damping: 14 } });
```

## Compositions
A `<Composition>` (in the root file) fixes id, component, width, height, fps, duration in frames, and `defaultProps`. Use `<Still>` for images, folders to organize variants, and `calculateMetadata` when duration/dimensions/props must derive from input (e.g. audio length, fetched data) — resolve it before render, never guess inside the component. Keep props serializable; they cross into the render process.

## Sequencing and transitions
- `<Sequence from durationInFrames>` places children on the timeline; nested sequences offset relative to their parent. `layout="none"` when the wrapper div would break your layout.
- `<Series>` for back-to-back scenes without manual arithmetic.
- `@remotion/transitions` (`TransitionSeries`) for crossfades/slides between scenes; remember transitions overlap frames, so total duration shrinks accordingly.
- Trim media with `trimBefore`/`trimAfter` (frames) on audio/video components rather than pre-cutting files.

## Assets and media
- Files in `public/` are referenced with `staticFile('name.png')`; remote URLs must allow CORS and be reachable at render time.
- `<Img>`, `<Video>`/`<OffthreadVideo>`, `<Audio>` (from `@remotion/media` where applicable), `<Gif>` — use Remotion's components so loading blocks the frame until ready; a plain `<img>` can render blank.
- Preload/`delayRender` for fonts and async data: call `delayRender()`, `continueRender(handle)` when ready, and always continue on error paths or the render hangs.
- Check media before building on it: duration, dimensions, and whether the browser can decode the codec; convert unsupported files instead of debugging blank frames.
- Audio: volume as a function of frame for fades/ducking, `playbackRate` for speed, loop only with intent. Measure voiceover duration to drive scene length.

## Captions
Get word-level timings (transcribe with Whisper via `@remotion/captions` tooling, or import SRT and convert). Display as pages of a few words with the active word highlighted; drive highlight purely from frame vs word start/end times. Verify sync at the start, middle, and end of a long track — drift hides at the end.

## Charts and data
Build bars/lines with HTML/SVG; disable any chart library's own animation and drive values from frame with staggered `spring`/`interpolate` per series. Animate to the true value and hold it; label axes/units; a chart that is pretty mid-animation but wrong at rest fails.

## Text, fonts, layout
Load fonts via `@remotion/fonts` or `FontFace` + `delayRender`; measure text (`@remotion/layout-utils` `measureText`/`fitText`) instead of eyeballing sizes, especially for user-supplied strings. Typewriter and word-highlight effects are frame arithmetic over character/word index. Tailwind works if configured in the project — confirm before using utility classes.

## 3D and Lottie
`@remotion/three` (React Three Fiber) for 3D: drive rotation/camera from frame, keep geometry counts render-friendly. `@remotion/lottie` for Lottie JSON: control progress from frame, check the asset's own fps/duration against the composition.

## Workflow
1. Confirm fps, dimensions, duration, and where props/data come from.
2. Build in Remotion Studio; scrub frame-by-frame at every transition boundary.
3. Render a still at key frames (start, each scene change, end) and inspect before a full render.
4. Full render; watch it end-to-end once — check audio sync, caption drift, blank frames, and the final frame.

## Pitfalls
- Randomness without a seed (`Math.random()` in render) — use Remotion's seeded `random()`.
- Fetching inside components without `delayRender`; frames render before data arrives.
- Assuming a codec/container the headless browser cannot decode.
- Duration math in frames mixed with seconds; convert once, at the boundary.

## Verification gate
- Stills at scene boundaries show no blank/black frames; text fits at longest expected input.
- Audio and captions verified in sync near the end, not only the start.
- Render completes from a clean checkout with documented props; output duration/dimensions match the spec.

## Detailed reference index

The reference files below expand every topic of this skill with procedures,
worked examples, decision tables, edge cases and verification checklists.
Read the entry for the exact topic you are touching before improvising.

- [references/deep-01.md](references/deep-01.md)
- [references/deep-02.md](references/deep-02.md)
- [references/deep-03.md](references/deep-03.md)
- [references/deep-04.md](references/deep-04.md)
- [references/deep-05.md](references/deep-05.md)
- [references/deep-06.md](references/deep-06.md)
- [references/deep-07.md](references/deep-07.md)
- [references/deep-08.md](references/deep-08.md)
- [references/deep-09.md](references/deep-09.md)
- [references/deep-10.md](references/deep-10.md)

- [references/core-depth.md](references/core-depth.md) — hand-written core depth: decision tables, worked examples, verification

### Topic coverage

- When to use
- How to use
- Using Three.js and React Three Fiber in Remotion
- Prerequisites
- Using ThreeCanvas
- No animations not driven by useCurrentFrame()
- Animate using useCurrentFrame()
- Using <Sequence> inside <ThreeCanvas>
- Importing assets in Remotion
- The public folder
- Using staticFile()
- Using with components
- Remote URLs
- Important notes
- Using audio in Remotion
- Importing Audio
- Trimming
- Delaying
- Volume
- Muting
- Speed
- Looping
- Pitch
- Using calculateMetadata
- Setting duration based on a video
- Matching dimensions of a video
- Setting duration based on multiple videos
- Setting a default outName
- Transforming props
- Return value
- Checking if a video can be decoded
- The canDecode() function
- Usage
- Using with Blob
- Charts in Remotion
- No animations not powered by useCurrentFrame()
- Bar Chart Animations
- Staggered Bars
- Pie Chart Animation
- Default Props
- Folders
- Stills
- Calculate Metadata
- Displaying captions in Remotion
- Creating pages
- Rendering with Sequences
- Word highlighting
- Extracting frames from videos
- The extractFrames() function
- Basic usage
- Creating a filmstrip
- Cancellation with AbortSignal
- Timeout with Promise.race
- Using fonts in Remotion
- Google Fonts with @remotion/google-fonts
- Waiting for font to load
- Local fonts with @remotion/fonts
- Loading a local font
- Loading multiple weights
- Available options
