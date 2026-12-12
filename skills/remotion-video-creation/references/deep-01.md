# remotion-video-creation — detailed reference 1

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## When to use

_Source area: `SKILL.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **When to use**, write the expected behaviour down first, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## How to use

_Source area: `SKILL.md`._

**How to use** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `TikTok`, `rules/3d.md`, `rules/animations.md`, `rules/assets.md`, `rules/audio.md`, `rules/calculate-metadata.md`, `rules/can-decode.md`, `rules/charts.md`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `TikTok` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/3d.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/animations.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/assets.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/audio.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/calculate-metadata.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/can-decode.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/charts.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/compositions.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
- `rules/display-captions.md` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Using Three.js and React Three Fiber in Remotion

_Source area: `rules/3d.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Using Three.js and React Three Fiber in Remotion**, write the expected behaviour down first, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Using ThreeCanvas

_Source area: `rules/3d.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Using ThreeCanvas**, the concrete surface is `<ThreeCanvas>`, `width`, `height`, `MUST`, `ThreeCanvas`.

## No animations not driven by useCurrentFrame()

_Source area: `rules/3d.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **No animations not driven by useCurrentFrame()**, the concrete surface is `useCurrentFrame()`, `useFrame()`, `@react-three/fiber`, `MUST`.

## Animate using useCurrentFrame()

_Source area: `rules/3d.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Animate using useCurrentFrame()**, write the expected behaviour down first in terms of `useCurrentFrame()`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `useCurrentFrame()` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Using <Sequence> inside <ThreeCanvas>

_Source area: `rules/3d.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Using <Sequence> inside <ThreeCanvas>**, write the expected behaviour down first in terms of `layout`, `<Sequence>`, `<ThreeCanvas>`, `none`, `ThreeCanvas`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Prerequisites

_Source area: `rules/videos.md`._

Configuration is code: version it, validate it at boot, and fail loudly on a missing or malformed value instead of limping with a silent default. For **Prerequisites**, write the expected behaviour down first in terms of `<Video>`, `@remotion/media`, `MyComposition`, `npx remotion`, `npm
bunx`, then implement to that note. Keep secrets out of the repository and document every variable beside a safe placeholder.

## Volume

_Source area: `rules/videos.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Volume**, the concrete surface is `muted`.

**Key specifics to preserve**

- `muted` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.

## Looping

_Source area: `rules/videos.md`._

**Looping** is where this skill earns its keep: motion must be a pure function of time/frame so renders are reproducible and scrubbable. The identifiers that pin it down are `loop`, `loopVolumeCurveBehavior`, `"repeat"`, `volume`, `"extend"`. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Using videos in Remotion

_Source area: `rules/videos.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Using videos in Remotion**, write the expected behaviour down first, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Sizing and Position

_Source area: `rules/videos.md`._

Start **Sizing and Position** from the contract, not from habit. Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Concretely, `style` must keep their documented meaning.

## Importing assets in Remotion

_Source area: `rules/assets.md`._

Start **Importing assets in Remotion** from the contract, not from habit. Match the existing visual system before generating anything new: size grid, stroke weight, corner radius, colour and naming. Generate every required size from one master so the set stays coherent.

**Procedure**

1. Export the full required size set with exact filenames.
2. Verify transparency, colour space and no alpha where forbidden.
3. Inspect existing assets for grid, weight and colour.
4. Generate from a single high-resolution master.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## The public folder

_Source area: `rules/assets.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **The public folder**, write the expected behaviour down first in terms of `public/`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `public/` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
