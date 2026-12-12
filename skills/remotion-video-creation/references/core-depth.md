# Core depth: deterministic video as a function of frame

## The one rule and its corollaries

Every pixel must be a pure function of frame number and props. That
bans CSS transitions/animations, timers, `Date.now()`, unseeded
randomness and library-internal clocks (Three.js mixers, Lottie
autoplay, chart animations) unless they are driven explicitly by
`useCurrentFrame()`. Corollary: scrubbing, still rendering and
parallel chunk rendering all produce identical frames, which is what
makes Remotion renders trustworthy.

## Timing arithmetic

Work in frames internally, seconds at the edges: `durationInFrames =
Math.round(seconds * fps)`. Springs (`spring({frame, fps, config})`)
give physical motion; tune stiffness/damping/mass, add delay by
subtracting from frame, and stretch with `durationInFrames` when a
spring must land on a beat. `interpolate()` always with explicit
`extrapolateLeft/Right: 'clamp'` unless overshoot is the design.
Sequences compose by offset; Series overlaps subtract from total
duration — compute composition length from the same constants that
place the sequences so they cannot drift.

## Metadata from media, not guesses

Use `calculateMetadata` to set duration/dimensions from measured media
(Mediabunny `getVideoDuration`, dimensions, audio duration), transform
props, and set a default output name. Measure text with
`@remotion/layout-utils` (`measureText`, `fitText`) instead of
eyeballing; check overflow for the longest realistic string, including
translations. Fonts must be loaded and awaited (`@remotion/google-fonts`,
`@remotion/fonts`) before measuring or rendering text.

## Captions pipeline

Transcribe to timed tokens, import SRT where supplied, group tokens
into pages by duration/character budget, render pages as Sequences,
highlight the active word by frame. Keep caption timing data separate
from presentation so the same tokens can render burned-in captions,
a sidecar file, or a transcript.

## Assets and decoding

Local assets live in `public/` and are referenced with `staticFile()`.
Remote assets must survive the render environment (CORS, auth,
redirects) — prefer downloading into `public/` at build time. Check
`canDecode()` before committing to a codec/container; extract frames
with `extractFrames()` for filmstrips/thumbnails with AbortSignal
cancellation and a timeout race so a bad file cannot hang a render.

## Audio discipline

Trim with `trimBefore/trimAfter` in frames, delay via Sequence offset,
volume as a function of frame for fades/ducking, playbackRate for
speed (pitch follows unless corrected), loop only with an exact
duration plan. Mute by volume 0 in the mix rather than removing the
track when timing depends on it.

## Verification

- [ ] Render stills at first/middle/last frame of each sequence; eyeball them.
- [ ] Composition duration equals sum of sequences minus overlaps.
- [ ] No CSS animation, timers or unseeded randomness (run the audit script).
- [ ] Longest caption/text variant fits without overflow.
- [ ] Re-render produces identical frames (determinism spot-check).
