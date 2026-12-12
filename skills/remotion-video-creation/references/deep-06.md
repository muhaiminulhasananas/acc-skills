# remotion-video-creation — detailed reference 6

Expanded guidance written for this skill collection. Each entry states the contract, a procedure, a worked example, edge cases and a verification checklist; identifiers, flags and thresholds are preserved exactly.

## Getting audio duration with Mediabunny

_Source area: `rules/get-audio-duration.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Getting audio duration with Mediabunny**, write the expected behaviour down first, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Getting audio duration

_Source area: `rules/get-audio-duration.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Applied to **Getting audio duration**, the concrete surface is `ALL_FORMATS`, `UrlSource`.

## Using with local files

_Source area: `rules/get-audio-duration.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Using with local files**, write the expected behaviour down first in terms of `FileSource`, `UrlSource`, `ALL_FORMATS`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Using with staticFile in Remotion

_Source area: `rules/get-audio-duration.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers. Applied to **Using with staticFile in Remotion**, that means naming the exact inputs, outputs and failure modes before touching anything.

**Procedure**

1. Express start, duration and easing in frames or seconds explicitly.
2. Interpolate with clamped ranges so values cannot overshoot unexpectedly.
3. Compose sequences with explicit offsets and overlaps.
4. Preview at the first, middle and last frame.
5. Re-check the identifiers named in the main skill file against the requirement before moving on; most defects here are contract drift, not logic errors.

## Getting video dimensions with Mediabunny

_Source area: `rules/get-video-dimensions.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Applied to **Getting video dimensions with Mediabunny**, that means naming the exact inputs, outputs and failure modes before touching anything.

## Getting video dimensions

_Source area: `rules/get-video-dimensions.md`._

**Getting video dimensions** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `ALL_FORMATS`, `UrlSource`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Getting video duration with Mediabunny

_Source area: `rules/get-video-duration.md`._

Start **Getting video duration with Mediabunny** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Getting video duration

_Source area: `rules/get-video-duration.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Getting video duration**, write the expected behaviour down first in terms of `ALL_FORMATS`, `UrlSource`, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Using images in Remotion

_Source area: `rules/images.md`._

Media work is mostly about knowing dimensions, durations and readiness before rendering. For **Using images in Remotion**, write the expected behaviour down first, then implement to that note. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## The <Img> component

_Source area: `rules/images.md`._

**The <Img> component** is where this skill earns its keep: a component is a contract: inputs in, events out, projected content where composition beats configuration. The identifiers that pin it down are `<Img>`, `remotion`, `MyComposition`. Keep templates declarative, push logic into the class or a service, and style through the host and CSS custom properties rather than piercing encapsulation.

## Important restrictions

_Source area: `rules/images.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Important restrictions**, write the expected behaviour down first in terms of `<Img>`, `remotion`, `<img>`, `<Image>`, `background-image`, `MUST`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

## Local images with staticFile()

_Source area: `rules/images.md`._

**Local images with staticFile()** is where this skill earns its keep: media work is mostly about knowing dimensions, durations and readiness before rendering. The identifiers that pin it down are `public/`, `staticFile()`. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses.

## Remote images

_Source area: `rules/images.md`._

Start **Remote images** from the contract, not from habit. Media work is mostly about knowing dimensions, durations and readiness before rendering. Measure assets up front, wait for fonts and metadata, and size compositions from measured values rather than guesses. Concretely, `staticFile()`, `<Gif>`, `@remotion/gif`, `CORS`, `example.com/image.png` must keep their documented meaning.

## Sizing and positioning

_Source area: `rules/images.md`._

Motion must be a pure function of time/frame so renders are reproducible and scrubbable. For **Sizing and positioning**, write the expected behaviour down first in terms of `style`, then implement to that note. Drive every animated value from the clock, never from wall-time callbacks, CSS transitions, or library-internal timers.

**Key specifics to preserve**

- `style` — keep this spelling exact; renaming it breaks callers, stored data or documented commands.
